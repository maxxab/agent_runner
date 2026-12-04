"""Own temporary SQLite journal files and their connections."""
from pathlib import Path
import sqlite3
import tempfile


class SQLiteJournalFixture:
    def open_journal(self, filename):
        root = self.enterContext(tempfile.TemporaryDirectory())
        self.path = Path(root) / filename
        self.connection = self.connect()

    def connect(self, **kwargs):
        connection = sqlite3.connect(self.path, timeout=0, **kwargs)
        self.addCleanup(connection.close)
        return connection
