use duckdb::{Connection, Result};

/// SQL for an entry's raw record text, for `log_entries AS le`: the `raw`
/// column, or the `fields` JSON's text where `raw` is NULL
/// ([`crate::model::log_entry::Raw::SameAsFields`]). Every query that reads
/// or searches raw goes through this, so an entry whose raw record is its
/// `fields` reads and matches exactly as if the text were stored twice.
pub const RAW_TEXT_SQL: &str = "COALESCE(le.raw, CAST(le.fields AS VARCHAR))";

/// Creates the bulk-timeline tables if they don't already exist:
/// `log_entries`, `sources`, `import_tags`, and migrates an existing
/// session's tables to the current schema.
///
/// `event_id_source` / `source_file_id` are `VARCHAR` holding the string
/// form of the UUID from [`crate::model::event_id::SourceFileId`], not a
/// `BIGINT` as originally sketched.
///
/// `raw` is NULL exactly when the raw record is the entry's `fields` JSON
/// ([`crate::model::log_entry::Raw::SameAsFields`]); the `CHECK` makes sure
/// an entry never has neither. For AUL that halves the database: on a real
/// iOS archive of 6.4 million entries, `raw` and `fields` each took 7.7 GB
/// of a 16.8 GiB session file and were identical in every row.
pub fn setup_timeline_schema(conn: &Connection) -> Result<()> {
    setup_timeline_schema_in(conn, "")?;
    migrate_raw_nullable(conn)
}

/// Sessions created before `raw` could be NULL have `raw VARCHAR NOT
/// NULL` and no `CHECK`. Dropping the `NOT NULL` lets new entries store
/// their raw record once; existing rows are not touched, so they keep their
/// stored `raw` text. DuckDB cannot add a `CHECK` to an existing table, so
/// such a session relies on [`crate::model::log_entry::Raw`] alone, which
/// never produces an entry without `fields`.
fn migrate_raw_nullable(conn: &Connection) -> Result<()> {
    let is_nullable: bool = conn.query_row(
        "SELECT is_nullable FROM duckdb_columns()
         WHERE database_name = current_database() AND schema_name = 'main'
           AND table_name = 'log_entries' AND column_name = 'raw'",
        [],
        |row| row.get(0),
    )?;
    if !is_nullable {
        conn.execute_batch("ALTER TABLE log_entries ALTER COLUMN raw DROP NOT NULL;")?;
    }
    Ok(())
}

/// Same DDL as [`setup_timeline_schema`], with every table name prefixed by
/// `catalog_prefix` (e.g. `"export_db.main."` after an `ATTACH ... AS
/// export_db`) — a single source of truth for the schema (including its
/// `PRIMARY KEY`/`NOT NULL` constraints) so `session::portable_case` can
/// stand up a freshly attached database with the exact same guarantees as a
/// live session, instead of a second, hand-duplicated copy of this DDL that
/// could silently drift. Deliberately *not* implemented via
/// `CREATE TABLE ... AS SELECT`: DuckDB's CTAS infers a constraint-free
/// schema from the query's output types, which would let a corrupted or
/// duplicated portable-case bundle accept duplicate `event_id`s instead of
/// failing loudly — unacceptable for forensic data.
pub fn setup_timeline_schema_in(conn: &Connection, catalog_prefix: &str) -> Result<()> {
    conn.execute_batch(&format!(
        "
        CREATE TABLE IF NOT EXISTS {catalog_prefix}log_entries (
            event_id_source   VARCHAR NOT NULL,
            event_id_seq      BIGINT NOT NULL,
            timestamp_utc     TIMESTAMP NOT NULL,
            level             VARCHAR,
            message           VARCHAR,
            raw               VARCHAR,
            fields            JSON,
            PRIMARY KEY (event_id_source, event_id_seq),
            CHECK (raw IS NOT NULL OR fields IS NOT NULL)
        );

        CREATE TABLE IF NOT EXISTS {catalog_prefix}sources (
            source_file_id    VARCHAR PRIMARY KEY,
            path              VARCHAR NOT NULL,
            sourcetype        VARCHAR NOT NULL,
            original_tz       VARCHAR,
            parser_config     VARCHAR
        );

        CREATE TABLE IF NOT EXISTS {catalog_prefix}import_tags (
            event_id_source   VARCHAR NOT NULL,
            event_id_seq      BIGINT NOT NULL,
            rule_name         VARCHAR NOT NULL,
            tag_value         VARCHAR NOT NULL,
            applied_at        TIMESTAMP NOT NULL
        );
        "
    ))
}

#[cfg(test)]
mod tests {
    use super::*;
    use crate::model::event_id::{EventId, SequenceCounter, SequenceNumber, SourceFileId};
    use crate::model::log_entry::{LogEntry, Raw};
    use chrono::{TimeZone, Utc};
    use duckdb::params;

    use crate::test_support::TempFile;

    fn storage_version(conn: &Connection) -> String {
        conn.query_row(
            "SELECT tags['storage_version'] FROM duckdb_databases()
             WHERE database_name = current_database()",
            [],
            |row| row.get(0),
        )
        .unwrap()
    }

    /// New session files use DuckDB's v2 storage format, which compresses
    /// `fields`: on a real AUL session of 6.4 million entries the file was
    /// 4.18 GB instead of 9.39 GB in the v1 format, and free-text and
    /// `raw~` searches were about two to three times faster. Peach opens
    /// session files with DuckDB's defaults, so this pins that default: a
    /// compatibility setting added later would silently bring back the
    /// uncompressed format.
    #[test]
    fn a_new_session_file_uses_the_v2_storage_format() {
        let file = TempFile::new("timeline_schema", "new.duckdb");
        let conn = Connection::open(&file).unwrap();
        setup_timeline_schema(&conn).unwrap();

        assert_eq!(storage_version(&conn), "v2.0.0+");
    }

    /// A session created by an older Peach stays in its v1 format when
    /// opened and written to: DuckDB never upgrades a file's format on its
    /// own, so such a session stays readable by the Peach that made it.
    #[test]
    fn an_existing_v1_session_file_keeps_its_storage_format() {
        let file = TempFile::new("timeline_schema", "v1.duckdb");
        {
            let conn = Connection::open_in_memory().unwrap();
            conn.execute_batch(&format!(
                "ATTACH '{}' AS old_session (STORAGE_VERSION 'v1.0.0');
                 CREATE TABLE old_session.marker (a INTEGER);
                 DETACH old_session;",
                file.display()
            ))
            .unwrap();
        }

        let conn = Connection::open(&file).unwrap();
        setup_timeline_schema(&conn).unwrap();
        conn.execute_batch("CHECKPOINT;").unwrap();

        assert_eq!(storage_version(&conn), "v1.0.0+");
    }

    fn open_test_db() -> Connection {
        let conn = Connection::open_in_memory().unwrap();
        setup_timeline_schema(&conn).unwrap();
        conn
    }

    fn sample_source_file_id() -> SourceFileId {
        SourceFileId::new_random()
    }

    #[test]
    fn schema_setup_is_idempotent() {
        let conn = open_test_db();
        setup_timeline_schema(&conn).unwrap();
    }

    #[test]
    fn log_entry_round_trips_through_log_entries_table() {
        let conn = open_test_db();

        let mut counter = SequenceCounter::new();
        let event_id = EventId {
            source_file_id: sample_source_file_id(),
            sequence_number: counter.next_sequence_number(),
        };
        let entry = LogEntry {
            event_id,
            timestamp_utc: Utc.with_ymd_and_hms(2026, 7, 28, 12, 0, 0).unwrap(),
            level: Some("ERROR".to_string()),
            message: Some("something failed".to_string()),
            raw: Raw::Text("2026-07-28T12:00:00Z ERROR something failed".to_string()),
            fields: serde_json::json!({"subsystem": "com.example.peach"}),
        };

        conn.execute(
            "INSERT INTO log_entries
                (event_id_source, event_id_seq, timestamp_utc, level, message, raw, fields)
             VALUES (?, ?, ?, ?, ?, ?, ?)",
            params![
                entry.event_id.source_file_id.to_string(),
                entry.event_id.sequence_number.value() as i64,
                entry.timestamp_utc.naive_utc(),
                entry.level,
                entry.message,
                entry.raw.column_value(),
                entry.fields,
            ],
        )
        .unwrap();

        let mut stmt = conn
            .prepare(
                "SELECT event_id_source, event_id_seq, timestamp_utc, level, message, raw, fields
                 FROM log_entries",
            )
            .unwrap();
        let read_back: LogEntry = stmt
            .query_row([], |row| {
                let source_file_id: String = row.get(0)?;
                let sequence_number: i64 = row.get(1)?;
                let timestamp_utc: chrono::NaiveDateTime = row.get(2)?;
                let fields: serde_json::Value = row.get(6)?;
                Ok(LogEntry {
                    event_id: EventId {
                        source_file_id: source_file_id.parse().unwrap(),
                        sequence_number: SequenceNumber::from_raw(sequence_number as u64),
                    },
                    timestamp_utc: timestamp_utc.and_utc(),
                    level: row.get(3)?,
                    message: row.get(4)?,
                    raw: Raw::Text(row.get(5)?),
                    fields,
                })
            })
            .unwrap();

        assert_eq!(read_back, entry);
    }

    #[test]
    fn source_round_trips_through_sources_table() {
        let conn = open_test_db();
        let source_file_id = sample_source_file_id();

        conn.execute(
            "INSERT INTO sources (source_file_id, path, sourcetype, original_tz, parser_config)
             VALUES (?, ?, ?, ?, ?)",
            params![
                source_file_id.to_string(),
                "/evidence/system.log",
                "syslog",
                "Europe/Berlin",
                Option::<String>::None,
            ],
        )
        .unwrap();

        let (path, sourcetype): (String, String) = conn
            .query_row(
                "SELECT path, sourcetype FROM sources WHERE source_file_id = ?",
                params![source_file_id.to_string()],
                |row| Ok((row.get(0)?, row.get(1)?)),
            )
            .unwrap();

        assert_eq!(path, "/evidence/system.log");
        assert_eq!(sourcetype, "syslog");
    }

    #[test]
    fn import_tag_round_trips_through_import_tags_table() {
        let conn = open_test_db();
        let source_file_id = sample_source_file_id();

        conn.execute(
            "INSERT INTO import_tags
                (event_id_source, event_id_seq, rule_name, tag_value, applied_at)
             VALUES (?, ?, ?, ?, ?)",
            params![
                source_file_id.to_string(),
                0i64,
                "failed_logon",
                "auth_failure",
                Utc.with_ymd_and_hms(2026, 7, 28, 12, 0, 0)
                    .unwrap()
                    .naive_utc(),
            ],
        )
        .unwrap();

        let tag_value: String = conn
            .query_row(
                "SELECT tag_value FROM import_tags WHERE event_id_source = ? AND event_id_seq = ?",
                params![source_file_id.to_string(), 0i64],
                |row| row.get(0),
            )
            .unwrap();

        assert_eq!(tag_value, "auth_failure");
    }

    fn noon() -> chrono::NaiveDateTime {
        Utc.with_ymd_and_hms(2026, 7, 28, 12, 0, 0)
            .unwrap()
            .naive_utc()
    }

    fn raw_text(conn: &Connection, seq: i64) -> String {
        conn.query_row(
            &format!("SELECT {RAW_TEXT_SQL} FROM log_entries AS le WHERE le.event_id_seq = ?"),
            params![seq],
            |row| row.get(0),
        )
        .unwrap()
    }

    #[test]
    fn entry_without_raw_and_without_fields_is_rejected() {
        let conn = open_test_db();

        let result = conn.execute(
            "INSERT INTO log_entries
                (event_id_source, event_id_seq, timestamp_utc, raw, fields)
             VALUES (?, ?, ?, NULL, NULL)",
            params![sample_source_file_id().to_string(), 0i64, noon()],
        );

        assert!(result.is_err());
    }

    /// The text a separate `raw` copy would have held is exactly what
    /// `serde_json` writes for `fields` — the derived raw text must be
    /// those same bytes, including non-ASCII text and number formatting.
    #[test]
    fn raw_of_a_same_as_fields_entry_reads_as_the_exact_fields_text() {
        let conn = open_test_db();
        let fields = serde_json::json!({
            "message": "Größe: 1.50 MB",
            "pid": 100,
            "time": 1.7e18,
            "nested": {"empty": [], "flag": false},
        });

        conn.execute(
            "INSERT INTO log_entries
                (event_id_source, event_id_seq, timestamp_utc, raw, fields)
             VALUES (?, ?, ?, ?, ?)",
            params![
                sample_source_file_id().to_string(),
                0i64,
                noon(),
                Raw::SameAsFields.column_value(),
                fields,
            ],
        )
        .unwrap();

        assert_eq!(raw_text(&conn, 0), serde_json::to_string(&fields).unwrap());
    }

    #[test]
    fn raw_text_of_a_text_entry_is_the_stored_text_not_the_fields() {
        let conn = open_test_db();

        conn.execute(
            "INSERT INTO log_entries
                (event_id_source, event_id_seq, timestamp_utc, raw, fields)
             VALUES (?, ?, ?, 'the original line', '{\"k\":1}')",
            params![sample_source_file_id().to_string(), 0i64, noon()],
        )
        .unwrap();

        assert_eq!(raw_text(&conn, 0), "the original line");
    }

    /// A session created before `raw` could be NULL: its rows keep their
    /// stored text, and it accepts NULL-`raw` entries after setup.
    #[test]
    fn setup_migrates_a_session_with_a_not_null_raw_column() {
        let conn = Connection::open_in_memory().unwrap();
        conn.execute_batch(
            "CREATE TABLE log_entries (
                event_id_source   VARCHAR NOT NULL,
                event_id_seq      BIGINT NOT NULL,
                timestamp_utc     TIMESTAMP NOT NULL,
                level             VARCHAR,
                message           VARCHAR,
                raw               VARCHAR NOT NULL,
                fields            JSON,
                PRIMARY KEY (event_id_source, event_id_seq)
            );",
        )
        .unwrap();
        let source = sample_source_file_id().to_string();
        let insert = "INSERT INTO log_entries
                (event_id_source, event_id_seq, timestamp_utc, raw, fields)
             VALUES (?, ?, ?, ?, '{\"k\":1}')";
        conn.execute(insert, params![source, 0i64, noon(), "old raw"])
            .unwrap();
        assert!(
            conn.execute(insert, params![source, 1i64, noon(), Option::<&str>::None])
                .is_err()
        );

        setup_timeline_schema(&conn).unwrap();
        // Idempotent on an already migrated session.
        setup_timeline_schema(&conn).unwrap();

        conn.execute(insert, params![source, 1i64, noon(), Option::<&str>::None])
            .unwrap();
        assert_eq!(raw_text(&conn, 0), "old raw");
        assert_eq!(raw_text(&conn, 1), "{\"k\":1}");
        // The primary key survives the migration.
        assert!(
            conn.execute(insert, params![source, 0i64, noon(), "dup"])
                .is_err()
        );
    }

    /// Regression test for the CTAS pitfall documented on
    /// [`setup_timeline_schema_in`]: a catalog-qualified schema, stood up in
    /// an attached database via this function, must keep the same
    /// `PRIMARY KEY` constraint as the unqualified schema — a duplicate
    /// `event_id` must still be rejected, not silently accepted the way a
    /// `CREATE TABLE ... AS SELECT`-built table would.
    #[test]
    fn schema_in_attached_database_keeps_primary_key_constraint() {
        let conn = Connection::open_in_memory().unwrap();
        let mut attached_path = std::env::temp_dir();
        attached_path.push(format!(
            "peach-timeline_schema-test-attached-{}-{}.duckdb",
            std::process::id(),
            std::time::SystemTime::now()
                .duration_since(std::time::UNIX_EPOCH)
                .unwrap()
                .as_nanos()
        ));

        conn.execute_batch(&format!(
            "ATTACH '{}' AS export_db;",
            attached_path.display()
        ))
        .unwrap();
        setup_timeline_schema_in(&conn, "export_db.main.").unwrap();

        let source_file_id = sample_source_file_id();
        let insert = "INSERT INTO export_db.main.log_entries
                (event_id_source, event_id_seq, timestamp_utc, raw)
             VALUES (?, ?, ?, ?)";
        let ts = Utc
            .with_ymd_and_hms(2026, 7, 28, 12, 0, 0)
            .unwrap()
            .naive_utc();
        conn.execute(
            insert,
            params![source_file_id.to_string(), 0i64, ts, "raw line"],
        )
        .unwrap();

        let duplicate = conn.execute(
            insert,
            params![source_file_id.to_string(), 0i64, ts, "raw line"],
        );
        assert!(
            duplicate.is_err(),
            "duplicate event_id must be rejected by the PRIMARY KEY constraint"
        );

        drop(conn);
        std::fs::remove_file(&attached_path).ok();
        std::fs::remove_file(attached_path.with_extension("duckdb.wal")).ok();
    }
}
