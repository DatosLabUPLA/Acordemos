"""Aggregate evidence only. Never print rows, identities, passwords or tokens."""
import hashlib
import json
import sqlite3
import sys


def fingerprint(path):
    connection = sqlite3.connect('file:' + path + '?mode=ro', uri=True)
    try:
        connection.execute('BEGIN')
        if connection.execute('PRAGMA integrity_check').fetchall() != [('ok',)]:
            raise RuntimeError('SQLite integrity check failed')
        if connection.execute('PRAGMA foreign_key_check').fetchall():
            raise RuntimeError('SQLite foreign key check failed')
        names = [row[0] for row in connection.execute(
            "SELECT name FROM sqlite_master WHERE type='table' ORDER BY name")]
        result = {}
        for name in names:
            if not name.startswith(('Acordemos_', 'auth_', 'social_auth_')):
                continue
            # Length-prefix each value and hash complete rows without exposing data.
            quoted = '"' + name.replace('"', '""') + '"'
            # SQLite table rebuilds may reorder columns without changing data.
            columns = sorted(row[1] for row in connection.execute('PRAGMA table_info(' + quoted + ')'))
            selection = ','.join('"' + column.replace('"', '""') + '"' for column in columns)
            rows = []
            for row in connection.execute('SELECT ' + selection + ' FROM ' + quoted):
                digest = hashlib.sha256()
                for value in row:
                    payload = repr(value).encode('utf-8')
                    digest.update(str(len(payload)).encode('ascii') + b':' + payload)
                rows.append(digest.digest())
            result[name] = {'count': len(rows), 'sha256': hashlib.sha256(b''.join(sorted(rows))).hexdigest()}
        return result
    finally:
        connection.close()


if __name__ == '__main__':
    print(json.dumps(fingerprint(sys.argv[1]), sort_keys=True))
