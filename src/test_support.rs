//! Shared test setup and teardown.
//!
//! Tests that need files on disk create them through these guards instead
//! of building paths under the OS temp directory by hand: the guard picks a
//! unique name, and dropping it removes what it stands for — at the end of
//! the test, and also when an assertion panics halfway, which a trailing
//! `remove_dir_all` call never reaches. A test run leaves nothing behind.
//!
//! Tests run in parallel in one process, so process-wide state is shared
//! between them. The one such piece is the UI language
//! ([`crate::i18n::LOADER`], read by every `fl!`): no test may switch it,
//! or another test reading an English text at the same moment fails —
//! reloading it, even to English, briefly turns Fluent's placeholder
//! isolation marks back on. Tests that need a whole app use `app::tests`'
//! `test_app`, which builds it from default settings without touching the
//! language, the user's config file or their session folders.

use std::path::{Path, PathBuf};

fn unique_temp_path(prefix: &str, name: &str) -> PathBuf {
    std::env::temp_dir().join(format!(
        "peach-test-{prefix}-{}-{name}",
        uuid::Uuid::new_v4()
    ))
}

/// A directory under the OS temp directory, created on construction and
/// removed with everything in it on drop.
#[derive(Debug)]
pub struct TempDir(PathBuf);

impl TempDir {
    /// Creates `peach-test-<prefix>-<uuid>-<name>` under the OS temp dir.
    pub fn new(prefix: &str, name: &str) -> Self {
        let path = unique_temp_path(prefix, name);
        std::fs::create_dir_all(&path).unwrap();
        Self(path)
    }
}

impl Drop for TempDir {
    fn drop(&mut self) {
        // A test may already have removed it on purpose (e.g. checking the
        // code under test deletes it); nothing left to do then.
        let _ = std::fs::remove_dir_all(&self.0);
    }
}

impl std::ops::Deref for TempDir {
    type Target = Path;
    fn deref(&self) -> &Path {
        &self.0
    }
}

impl AsRef<Path> for TempDir {
    fn as_ref(&self) -> &Path {
        &self.0
    }
}

/// A file path under the OS temp directory that does not exist yet (the
/// test creates the file, e.g. by opening a database there). On drop the
/// file is removed together with the side files a database engine writes
/// next to it: DuckDB's `<file>.wal` and SQLite's `-journal`/`-wal`/`-shm`.
#[derive(Debug)]
pub struct TempFile(PathBuf);

impl TempFile {
    /// Reserves `peach-test-<prefix>-<uuid>-<name>` under the OS temp dir;
    /// `name` should carry the extension (`"tags.duckdb"`).
    pub fn new(prefix: &str, name: &str) -> Self {
        Self(unique_temp_path(prefix, name))
    }
}

impl Drop for TempFile {
    fn drop(&mut self) {
        let _ = std::fs::remove_file(&self.0);
        for suffix in [".wal", "-journal", "-wal", "-shm"] {
            let mut side = self.0.clone().into_os_string();
            side.push(suffix);
            let _ = std::fs::remove_file(PathBuf::from(side));
        }
    }
}

impl std::ops::Deref for TempFile {
    type Target = Path;
    fn deref(&self) -> &Path {
        &self.0
    }
}

impl AsRef<Path> for TempFile {
    fn as_ref(&self) -> &Path {
        &self.0
    }
}

#[cfg(test)]
mod tests {
    use super::*;

    #[test]
    fn temp_dir_is_created_and_removed_on_drop_with_its_contents() {
        let kept;
        {
            let dir = TempDir::new("support", "dir");
            std::fs::write(dir.join("evidence.txt"), b"x").unwrap();
            assert!(dir.is_dir());
            kept = dir.to_path_buf();
        }
        assert!(!kept.exists());
    }

    #[test]
    fn temp_dir_is_removed_even_when_the_test_panics() {
        let path = std::panic::catch_unwind(|| {
            let dir = TempDir::new("support", "panic");
            let path = dir.to_path_buf();
            std::panic::panic_any(path);
        })
        .unwrap_err()
        .downcast::<PathBuf>()
        .unwrap();
        assert!(!path.exists());
    }

    #[test]
    fn temp_file_removes_the_file_and_database_side_files() {
        let kept;
        {
            let file = TempFile::new("support", "x.duckdb");
            assert!(!file.exists());
            let conn = duckdb::Connection::open(&file).unwrap();
            conn.execute_batch("CREATE TABLE t (a INTEGER); INSERT INTO t VALUES (1);")
                .unwrap();
            drop(conn);
            assert!(file.exists());
            kept = file.to_path_buf();
        }
        assert!(!kept.exists());
        let mut wal = kept.into_os_string();
        wal.push(".wal");
        assert!(!PathBuf::from(wal).exists());
    }
}
