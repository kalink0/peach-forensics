use chrono::{DateTime, Utc};

use crate::model::event_id::EventId;

/// Where an entry's original, unnormalized record lives.
///
/// Every entry has one: normalization must never lose or overwrite the
/// original source data. What differs per source is whether that record is
/// a separate piece of text or the entry's own `fields` JSON.
#[derive(Debug, Clone, PartialEq)]
pub enum Raw {
    /// The literal original text, e.g. a log line or a multi-line block.
    Text(String),
    /// The original record *is* the entry's `fields` JSON: a binary source
    /// whose complete decoded record is what `fields` holds, unmodified. It
    /// is stored once, in `fields`; `log_entries.raw` stays NULL and readers
    /// get the raw text as `CAST(fields AS VARCHAR)` (see
    /// [`crate::db::timeline_schema::RAW_TEXT_SQL`]). DuckDB keeps a JSON
    /// value's text exactly as written, so that is byte-for-byte the text a
    /// separate `raw` copy would have held.
    SameAsFields,
}

impl Raw {
    /// The value for the `log_entries.raw` column: the text, or NULL when
    /// the raw record is the `fields` JSON.
    pub fn column_value(&self) -> Option<&str> {
        match self {
            Raw::Text(text) => Some(text),
            Raw::SameAsFields => None,
        }
    }
}

/// A single normalized timeline entry.
#[derive(Debug, Clone, PartialEq)]
pub struct LogEntry {
    pub event_id: EventId,
    pub timestamp_utc: DateTime<Utc>,
    pub level: Option<String>,
    pub message: Option<String>,
    pub raw: Raw,
    pub fields: serde_json::Value,
}

/// A [`LogEntry`] before its stable [`EventId`] has been assigned.
///
/// Parsers ([`crate::parsers::LogParser`]) produce these; `event_id`
/// assignment is centralized (see [`crate::parsers::parse_source`]) so that
/// `source_file_id`/`sequence_number` assignment works identically across
/// every parser implementation, rather than each parser computing its own.
#[derive(Debug, Clone, PartialEq)]
pub struct ParsedRecord {
    pub timestamp_utc: DateTime<Utc>,
    pub level: Option<String>,
    pub message: Option<String>,
    pub raw: Raw,
    pub fields: serde_json::Value,
}

#[cfg(test)]
mod tests {
    use super::*;

    #[test]
    fn text_raw_is_stored_as_its_text() {
        assert_eq!(
            Raw::Text("a line".to_string()).column_value(),
            Some("a line")
        );
    }

    #[test]
    fn same_as_fields_raw_is_stored_as_null() {
        assert_eq!(Raw::SameAsFields.column_value(), None);
    }
}
