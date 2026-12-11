from contextlib import closing
import os, sqlite3, tempfile, time, unittest
from pathlib import Path
import support  # noqa: F401
from backup import backup
from restore import restore
from services import Shop


class BackupRestore(unittest.TestCase):
    def setUp(self):
        self.dir = Path(tempfile.mkdtemp())
        self.cwd = os.getcwd(); os.chdir(self.dir)
        self.db = str(self.dir / "shop.db")
        self.shop = Shop(self.db)
        self.shop.add_product("Sugar", 150, 10)

    def tearDown(self):
        os.chdir(self.cwd)

    def test_backup_is_verified_and_restorable(self):
        copy = backup(self.db, str(self.dir / "b"))
        self.shop.add_product("Oil", 500, 3)               # change made AFTER the backup
        restore(str(copy), self.db)
        with closing(sqlite3.connect(self.db)) as check:
            names = [r[0] for r in check.execute("SELECT name FROM products")]
        self.assertEqual(names, ["Sugar"])                  # the later change is gone
        self.assertTrue(list(self.dir.glob("before-restore-*.db")))  # and the old state was kept

    def test_retention_keeps_only_newest(self):
        folder = str(self.dir / "b")
        for i in range(4):
            Path(folder).mkdir(exist_ok=True)
            (Path(folder) / f"backup-2020010{i}-000000.db").write_bytes(b"old")
        backup(self.db, folder, keep=2)
        self.assertEqual(len(list(Path(folder).glob("backup-*.db"))), 2)

    def test_bad_inputs_change_nothing(self):
        bad = self.dir / "bad.db"; bad.write_bytes(b"this is not a database at all" * 10)
        before = Path(self.db).read_bytes()
        with self.assertRaises(SystemExit): restore(str(bad), self.db)
        with self.assertRaises(SystemExit): restore(str(self.dir / "missing.db"), self.db)
        with self.assertRaises(SystemExit): backup(str(self.dir / "missing.db"))
        self.assertEqual(Path(self.db).read_bytes(), before)


if __name__ == "__main__":
    unittest.main()
