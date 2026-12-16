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
            if (not name.startswith(('Acordemos_', 'auth_', 'social_auth_'))
                    and name != 'django_content_type'):
                continue
            # Length-prefix each value and hash complete rows without exposing data.
            quoted = '"' + name.replace('"', '""') + '"'
            # SQLite table rebuilds may reorder columns without changing data.
            columns = sorted(row[1] for row in connection.execute('PRAGMA table_info(' + quoted + ')'))
            selection = ','.join('"' + column.replace('"', '""') + '"' for column in columns)
            rows = []
            permission_rows = {}
            for row in connection.execute('SELECT ' + selection + ' FROM ' + quoted):
                digest = hashlib.sha256()
                for value in row:
                    payload = repr(value).encode('utf-8')
                    digest.update(str(len(payload)).encode('ascii') + b':' + payload)
                rows.append(digest.digest())
                if name == 'auth_permission':
                    permission_rows[str(row[columns.index('id')])] = digest.hexdigest()
            result[name] = {'count': len(rows), 'sha256': hashlib.sha256(b''.join(sorted(rows))).hexdigest()}
            if name == 'auth_permission':
                result[name]['rows'] = permission_rows
                result[name]['view_models'] = {
                    str(identifier): (app + '.' + model).lower()
                    for identifier, app, model in connection.execute(
                        "SELECT p.id,c.app_label,c.model FROM auth_permission p "
                        "JOIN django_content_type c ON p.content_type_id=c.id "
                        "WHERE p.codename='view_' || c.model")
                }
        return result
    finally:
        connection.close()


def compare_fingerprints(before, after, allowed_view_models=()):
    """Require exact preservation except new framework-generated view permissions."""
    if set(before) != set(after):
        raise RuntimeError('Protected table set changed')
    for name in before:
        if before[name] == after[name]:
            continue
        if name != 'auth_permission':
            raise RuntimeError('Protected table data changed: ' + name)
        old = before[name]['rows']
        new = after[name]['rows']
        if any(new.get(key) != digest for key, digest in old.items()):
            raise RuntimeError('Existing permission IDs or values changed')
        added = set(new) - set(old)
        models = [after[name]['view_models'].get(key) for key in added]
        if (not added or any(model not in allowed_view_models for model in models)
                or len(set(models)) != len(models)
                or before[name]['count'] + len(added) != after[name]['count']):
            raise RuntimeError('Unexpected permission additions')


if __name__ == '__main__':
    print(json.dumps(fingerprint(sys.argv[1]), sort_keys=True))
