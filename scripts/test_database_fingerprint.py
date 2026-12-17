import sqlite3
import tempfile
import unittest
from contextlib import closing
from pathlib import Path

from database_fingerprint import compare_fingerprints, fingerprint


class FingerprintTests(unittest.TestCase):
    def permissions_fixture(self, path):
        with closing(sqlite3.connect(path)) as db, db:
            db.executescript(
                "CREATE TABLE django_content_type (id INTEGER, app_label TEXT, model TEXT);"
                "INSERT INTO django_content_type VALUES (1,'Acordemos','reunion');"
                "CREATE TABLE auth_permission (id INTEGER, content_type_id INTEGER, codename TEXT, name TEXT);"
                "INSERT INTO auth_permission VALUES (10,1,'change_reunion','Can change reunion');"
                "CREATE TABLE auth_user_user_permissions (id INTEGER,user_id INTEGER,permission_id INTEGER);"
                "INSERT INTO auth_user_user_permissions VALUES (1,1,10);"
            )

    def test_only_new_view_permissions_are_allowed(self):
        with tempfile.TemporaryDirectory() as directory:
            path = str(Path(directory) / 'permissions.sqlite3')
            self.permissions_fixture(path)
            before = fingerprint(path)
            with closing(sqlite3.connect(path)) as db, db:
                db.execute("INSERT INTO auth_permission VALUES (11,1,'view_reunion','Can view reunion')")
            compare_fingerprints(before, fingerprint(path), ['acordemos.reunion'])

    def test_unexpected_permission_or_grant_changes_are_rejected(self):
        statements = [
            "UPDATE auth_permission SET name='Changed' WHERE id=10",
            "DELETE FROM auth_permission WHERE id=10",
            "INSERT INTO auth_permission VALUES (11,1,'delete_reunion','Can delete reunion')",
            "INSERT INTO auth_permission VALUES (11,1,'view_missing','Invalid view')",
            "INSERT INTO auth_user_user_permissions VALUES (2,1,11)",
            "UPDATE django_content_type SET model='other' WHERE id=1",
        ]
        for statement in statements:
            with self.subTest(statement=statement), tempfile.TemporaryDirectory() as directory:
                path = str(Path(directory) / 'permissions.sqlite3')
                self.permissions_fixture(path)
                before = fingerprint(path)
                with closing(sqlite3.connect(path)) as db, db:
                    db.execute(statement)
                with self.assertRaises(RuntimeError):
                    compare_fingerprints(before, fingerprint(path), ['acordemos.reunion'])

    def test_column_and_row_order_do_not_change_fingerprint(self):
        with tempfile.TemporaryDirectory() as directory:
            left = str(Path(directory) / 'left.sqlite3')
            right = str(Path(directory) / 'right.sqlite3')
            with closing(sqlite3.connect(left)) as db, db:
                db.executescript("CREATE TABLE auth_user (id INTEGER, username TEXT);"
                                 "INSERT INTO auth_user VALUES (1,'first'),(2,'second');")
            with closing(sqlite3.connect(right)) as db, db:
                db.executescript("CREATE TABLE auth_user (username TEXT, id INTEGER);"
                                 "INSERT INTO auth_user VALUES ('second',2),('first',1);")
            self.assertEqual(fingerprint(left), fingerprint(right))

    def test_changing_a_value_or_removing_a_row_changes_fingerprint(self):
        with tempfile.TemporaryDirectory() as directory:
            path = str(Path(directory) / 'data.sqlite3')
            with closing(sqlite3.connect(path)) as db, db:
                db.executescript("CREATE TABLE auth_user (id INTEGER, username TEXT);"
                                 "INSERT INTO auth_user VALUES (1,'first'),(2,'second');")
            before = fingerprint(path)
            with closing(sqlite3.connect(path)) as db, db:
                db.execute("UPDATE auth_user SET username='changed' WHERE id=1")
            changed = fingerprint(path)
            self.assertNotEqual(before, changed)
            with closing(sqlite3.connect(path)) as db, db:
                db.execute('DELETE FROM auth_user WHERE id=2')
            self.assertNotEqual(changed, fingerprint(path))

    def test_social_json_conversion_preserves_content_and_association(self):
        with tempfile.TemporaryDirectory() as directory:
            path = str(Path(directory) / 'social.sqlite3')
            with closing(sqlite3.connect(path)) as db, db:
                db.execute("CREATE TABLE social_auth_usersocialauth "
                           "(id INTEGER, user_id INTEGER, provider TEXT, uid TEXT, extra_data TEXT)")
                db.execute("INSERT INTO social_auth_usersocialauth VALUES (1,2,'google-oauth2','fixture',?)",
                           ('{"roles": ["reader", "writer"], "token": "fixture"}',))
            before = fingerprint(path)
            with closing(sqlite3.connect(path)) as db, db:
                db.execute("ALTER TABLE social_auth_usersocialauth "
                           "ADD COLUMN created TEXT DEFAULT '2020-01-01 00:00:00'")
                db.execute("UPDATE social_auth_usersocialauth SET extra_data=?",
                           ('{"token":"fixture","roles":["reader","writer"]}',))
            equivalent = fingerprint(path)
            self.assertNotEqual(before, equivalent)
            compare_fingerprints(before, equivalent)
            for column, value in [('extra_data', '{"token":"different","roles":["reader","writer"]}'),
                                  ('uid', 'different'), ('provider', 'different'), ('user_id', 3),
                                  ('created', '2020-01-02 00:00:00')]:
                with self.subTest(column=column), closing(sqlite3.connect(path)) as db:
                    db.execute('UPDATE social_auth_usersocialauth SET ' + column + '=?', (value,))
                    db.commit()
                    with self.assertRaises(RuntimeError):
                        compare_fingerprints(equivalent, fingerprint(path))
                    db.execute("UPDATE social_auth_usersocialauth SET "
                               "user_id=2, provider='google-oauth2', uid='fixture', extra_data=?",
                               ('{"token":"fixture","roles":["reader","writer"]}',))


    def test_google_identifier_backfill_preserves_the_existing_association(self):
        with tempfile.TemporaryDirectory() as directory:
            path = str(Path(directory) / 'google.sqlite3')
            with closing(sqlite3.connect(path)) as db, db:
                db.execute("CREATE TABLE social_auth_usersocialauth "
                           "(id INTEGER, user_id INTEGER, provider TEXT, uid TEXT, extra_data TEXT)")
                db.execute("INSERT INTO social_auth_usersocialauth "
                           "VALUES (1,2,'google-oauth2','fixture@example.org','{}')")
            before = fingerprint(path)
            with closing(sqlite3.connect(path)) as db, db:
                db.execute("ALTER TABLE social_auth_usersocialauth ADD COLUMN id_key TEXT DEFAULT 'sub'")
            with self.assertRaises(RuntimeError):
                compare_fingerprints(before, fingerprint(path))
            with closing(sqlite3.connect(path)) as db, db:
                db.execute("UPDATE social_auth_usersocialauth SET id_key='email'")
            migrated = fingerprint(path)
            compare_fingerprints(before, migrated)
            with closing(sqlite3.connect(path)) as db, db:
                db.execute("UPDATE social_auth_usersocialauth SET id_key=''")
            with self.assertRaises(RuntimeError):
                compare_fingerprints(migrated, fingerprint(path))


if __name__ == '__main__':
    unittest.main()
