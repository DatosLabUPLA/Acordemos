import sqlite3
import tempfile
import unittest
from contextlib import closing
from pathlib import Path

from database_fingerprint import fingerprint


class FingerprintTests(unittest.TestCase):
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


if __name__ == '__main__':
    unittest.main()
