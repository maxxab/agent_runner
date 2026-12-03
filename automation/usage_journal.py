"""Bounded SQLite observations for a fixed declared set, not a runner ledger.

The caller owns a trusted dedicated connection and its private storage. No
connection, file, runtime, transport or authority is created by this module.
"""
import sqlite3

from .accounting import summarize_cumulative_usage
from .sqlite_support import canonical_json, decode_record, initialize_empty_schema, schema_matches
from .sqlite_support import transaction as _transaction

APPLICATION_ID = 0x4453554A
SCHEMA_VERSION = 1
TABLES = (
    'CREATE TABLE usage_metadata (id INTEGER PRIMARY KEY CHECK (id = 1), '
    'expected_streams TEXT NOT NULL)',
    'CREATE TABLE usage_observations (sequence INTEGER PRIMARY KEY, '
    'payload TEXT NOT NULL UNIQUE)',
)
SCHEMA = {
    ('table', 'usage_metadata', 'usage_metadata', TABLES[0]),
    ('table', 'usage_observations', 'usage_observations', TABLES[1]),
    ('index', 'sqlite_autoindex_usage_observations_1', 'usage_observations', None),
}


def _load(connection):
    if not schema_matches(connection, application_id=APPLICATION_ID,
                          schema_version=SCHEMA_VERSION, schema=SCHEMA):
        raise ValueError('unsupported journal identity, version or schema')
    metadata = connection.execute('SELECT id,expected_streams FROM main.usage_metadata').fetchmany(2)
    if len(metadata) != 1 or metadata[0][0] != 1:
        raise ValueError('journal must contain exactly one expectation record')
    expected = decode_record(metadata[0][1], 4194304, record='journal')
    rows = connection.execute(
        'SELECT sequence,payload FROM main.usage_observations ORDER BY sequence').fetchmany(10001)
    if len(rows) > 10000:
        raise ValueError('journal exceeds observation capacity')
    events, payloads = [], []
    for number, (sequence, raw) in enumerate(rows, 1):
        if sequence != number:
            raise ValueError('journal observation sequence is incomplete')
        events.append(decode_record(raw, 32768, record='journal'))
        payloads.append(raw)
    report = summarize_cumulative_usage(events, expected)
    return expected, events, payloads, report


def initialize(connection: sqlite3.Connection, expected_streams: list[dict]) -> None:
    """Atomically initialize an empty dedicated DB; never alter an existing one."""
    summarize_cumulative_usage([], expected_streams)
    # Freeze validated input before caller-owned SQLite callbacks can change it.
    raw = canonical_json(expected_streams)
    with _transaction(connection, write=True):
        initialize_empty_schema(connection, TABLES, application_id=APPLICATION_ID,
                                schema_version=SCHEMA_VERSION)
        connection.execute('INSERT INTO main.usage_metadata(id,expected_streams) VALUES (1,?)',
                           (raw,))


def append(connection: sqlite3.Connection, events: list[dict]) -> None:
    """Persist one validated batch atomically; exact complete-record replay is inert."""
    with _transaction(connection, write=True):
        expected, previous, payloads, _ = _load(connection)
        # Validate raw batch before deduplicating; invalid replays cannot disappear.
        summarize_cumulative_usage(events, expected)
        known, additions = set(payloads), []
        for record in events:
            raw = canonical_json(record)
            if raw not in known:
                known.add(raw)
                additions.append(raw)
                previous.append(record)
        # Includes capacity/overflow across old and new records before any write.
        summarize_cumulative_usage(previous, expected)
        for raw in additions:
            connection.execute('INSERT INTO main.usage_observations(payload) VALUES (?)', (raw,))


def summarize(connection: sqlite3.Connection) -> dict:
    """Read a single snapshot and return the existing non-authorizing projection."""
    with _transaction(connection, write=False):
        return _load(connection)[3]
