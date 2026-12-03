"""Shared SQLite connection, schema and transaction handling for source-only journals."""
from contextlib import contextmanager
import json
import sqlite3

from .contracts import load_json


def canonical_json(value):
    return json.dumps(value, ensure_ascii=True, sort_keys=True, separators=(',', ':'))


def encode_record(value, *, maximum, record):
    raw = canonical_json(value)
    if len(raw.encode('utf-8')) > maximum:
        raise ValueError(f'{record} record exceeds canonical JSON byte limit')
    return raw


def decode_record(raw, maximum, *, record, encode=canonical_json):
    if type(raw) is not str:
        raise ValueError(f'{record} record must contain canonical JSON text')
    value = load_json(raw.encode('utf-8'), max_bytes=maximum)
    if encode(value) != raw:
        raise ValueError(f'{record} record is not canonical JSON')
    return value


def _connection(connection):
    if not isinstance(connection, sqlite3.Connection):
        raise ValueError('expected an existing trusted SQLite connection')
    if connection.in_transaction:
        raise ValueError('caller transaction must be completed before journal access')
    if connection.row_factory is not None or connection.text_factory is not str:
        raise ValueError('journal requires standard row and text factories')
    if connection.execute('PRAGMA main.read_uncommitted').fetchone()[0] != 0:
        raise ValueError('journal requires read_uncommitted to be disabled')
    if any(row[1] not in ('main', 'temp') for row in connection.execute('PRAGMA database_list')):
        raise ValueError('attached databases are unsupported')
    if connection.execute('SELECT count(*) FROM temp.sqlite_schema').fetchone()[0]:
        raise ValueError('temporary schema objects are unsupported')
    mode = connection.execute('PRAGMA main.journal_mode').fetchone()[0]
    sync = connection.execute('PRAGMA main.synchronous').fetchone()[0]
    if mode not in ('delete', 'truncate', 'persist', 'wal', 'memory') or sync not in (2, 3):
        raise ValueError('journal requires rollback support and FULL or EXTRA synchronization')


def _schema_objects(connection):
    return set(connection.execute('SELECT type,name,tbl_name,sql FROM main.sqlite_schema'))


def _schema_markers(connection):
    return (connection.execute('PRAGMA main.application_id').fetchone()[0],
            connection.execute('PRAGMA main.user_version').fetchone()[0])


def schema_matches(connection, *, application_id, schema_version, schema):
    """Check the markers and exact schema inside the journal transaction."""
    return (_schema_markers(connection) == (application_id, schema_version) and
            _schema_objects(connection) == schema)


def initialize_empty_schema(connection, tables, *, application_id, schema_version):
    """Create the schema and markers inside the journal's write transaction."""
    if _schema_objects(connection) or _schema_markers(connection) != (0, 0):
        raise ValueError('initialization requires an empty unmarked dedicated database')
    for statement in tables:
        connection.execute(statement.replace('CREATE TABLE ', 'CREATE TABLE main.', 1))
    connection.execute(f'PRAGMA main.application_id = {application_id}')
    connection.execute(f'PRAGMA main.user_version = {schema_version}')


@contextmanager
def transaction(connection, *, write):
    # Never take ownership of a caller transaction, even on validation failure.
    _connection(connection)
    try:
        connection.execute('BEGIN IMMEDIATE' if write else 'BEGIN')
        yield
        # Connection.commit() is a no-op under Python autocommit=True.
        connection.execute('COMMIT')
    except BaseException:
        # A failed COMMIT is not proof that its effect did not occur. Propagate
        # failures; a caller must read back before retrying an uncertain action.
        # A rollback error is chained to the original failure, never suppressed.
        if connection.in_transaction:
            connection.execute('ROLLBACK')
        raise
