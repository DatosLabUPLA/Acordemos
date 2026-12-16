"""Aggregate evidence only. Never print rows, identities, passwords or tokens."""
import hashlib
import json
import sqlite3
import sys


SOCIAL_JSON_COLUMNS = {
    'social_auth_usersocialauth': 'extra_data',
    'social_auth_partial': 'data',
}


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
            timestamps = {}
            association_keys = None
            if name == 'social_auth_usersocialauth':
                # social_django.0009 adds these fields to existing associations.
                for column in ('created', 'modified'):
                    if column in columns:
                        values = connection.execute(
                            'SELECT id, ' + column + ', datetime(' + column + ') FROM '
                            + quoted + ' ORDER BY id'
                        ).fetchall()
                        if any(parsed is None for _, _, parsed in values):
                            raise RuntimeError('Invalid social-auth timestamp: ' + column)
                        timestamps[column] = hashlib.sha256(repr(values).encode('utf-8')).hexdigest()
                        columns.remove(column)
                if 'id_key' in columns:
                    # social_django.0020 labels existing identifiers without changing their UIDs.
                    keys = connection.execute(
                        'SELECT id, provider, id_key FROM ' + quoted + ' ORDER BY id'
                    ).fetchall()
                    association_keys = {
                        'sha256': hashlib.sha256(repr(keys).encode('utf-8')).hexdigest(),
                        'google_email_backfill': all(key == 'email' for _, provider, key in keys
                                                     if provider == 'google-oauth2'),
                    }
                    columns.remove('id_key')
            selection = ','.join('"' + column.replace('"', '""') + '"' for column in columns)
            json_column = SOCIAL_JSON_COLUMNS.get(name)
            rows = []
            stored_rows = []
            permission_rows = {}
            for row in connection.execute('SELECT ' + selection + ' FROM ' + quoted):
                digest = hashlib.sha256()
                stored_digest = hashlib.sha256() if json_column else None
                for column, value in zip(columns, row):
                    payload = repr(value).encode('utf-8')
                    if stored_digest is not None:
                        stored_digest.update(str(len(payload)).encode('ascii') + b':' + payload)
                    if column == json_column:
                        # social-auth migrates legacy JSON text to Django JSONField.
                        try:
                            payload = json.dumps(json.loads(value), sort_keys=True,
                                                 separators=(',', ':'), allow_nan=False).encode('utf-8')
                        except (TypeError, ValueError):
                            raise RuntimeError('Invalid JSON in ' + name + '.' + column) from None
                    digest.update(str(len(payload)).encode('ascii') + b':' + payload)
                rows.append(digest.digest())
                if stored_digest is not None:
                    stored_rows.append(stored_digest.digest())
                if name == 'auth_permission':
                    permission_rows[str(row[columns.index('id')])] = digest.hexdigest()
            result[name] = {'count': len(rows), 'sha256': hashlib.sha256(b''.join(sorted(rows))).hexdigest()}
            if json_column:
                result[name]['stored_sha256'] = hashlib.sha256(b''.join(sorted(stored_rows))).hexdigest()
            if name == 'social_auth_usersocialauth':
                result[name]['timestamps'] = timestamps
                if association_keys is not None:
                    result[name]['association_keys'] = association_keys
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
    """Allow framework view permissions and the social-auth schema conversion."""
    if set(before) != set(after):
        raise RuntimeError('Protected table set changed')
    for name in before:
        if before[name] == after[name]:
            continue
        if name in SOCIAL_JSON_COLUMNS and all(
                before[name][key] == after[name][key] for key in ('count', 'sha256')):
            # New timestamps may be backfilled, but existing ones must survive.
            old_timestamps = before[name].get('timestamps', {})
            new_timestamps = after[name].get('timestamps', {})
            old_keys = before[name].get('association_keys')
            new_keys = after[name].get('association_keys')
            keys_preserved = old_keys == new_keys or (
                old_keys is None and new_keys is not None and new_keys['google_email_backfill']
            )
            if keys_preserved and all(new_timestamps.get(key) == digest
                                      for key, digest in old_timestamps.items()):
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
