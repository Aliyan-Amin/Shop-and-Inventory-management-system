"""Legacy handling. Part 1 pins what the OLD script really does (characterization tests: they
describe behaviour, good or bad, and must keep passing until the script is retired).
Part 2 tests the SALVAGED importer, including every deliberate difference."""
import tempfile, unittest
from pathlib import Path
import support  # noqa: F401
import ledger_loader_old as old
from importer import import_ledger, parse_ledger
from services import Shop, ShopError

SAMPLE = Path(__file__).parent.parent / "legacy" / "sample_ledger.csv"


class OldScriptCharacterization(unittest.TestCase):
    def setUp(self):
        self.rows = old.load(str(SAMPLE))

    def test_good_lines_are_loaded(self):
        self.assertIn(("ALI KHAN", "0300-1111111", 1500), self.rows)
        self.assertIn(("OMAR", "0305-6666666", 900), self.rows)

    def test_quirks_that_the_salvage_must_NOT_keep(self):
        self.assertIn(("BILAL", "0302-3333333", 1), self.rows)        # "1,200" silently became 1
        self.assertIn(("NOOR", "", 400), self.rows)                   # blank phone accepted
        self.assertIn(("ZAIN", "0303-4444444", -250), self.rows)      # negative balance accepted
        self.assertIn((" SARA ", "0301-2222222", 700), self.rows)     # not trimmed, upper-cased
        self.assertNotIn("HINA", [r[0] for r in self.rows])           # bad line skipped with no message

    def test_total_includes_the_wrong_rows(self):
        self.assertEqual(old.total(), 3251)


class SalvagedImporter(unittest.TestCase):
    def setUp(self):
        self.shop = Shop(str(Path(tempfile.mkdtemp()) / "t.db"))

    def csv(self, text):
        path = Path(tempfile.mkdtemp()) / "ledger.csv"
        path.write_text(text, encoding="utf-8")
        return str(path)

    def test_same_good_data_as_legacy_but_cleaned(self):
        rows, _ = parse_ledger("name,phone,balance\nAli Khan,0300-1111111,1500\n Sara ,0301-2222222, 700\n")
        self.assertEqual(rows, [("Ali Khan", "0300-1111111", 1500), ("Sara", "0301-2222222", 700)])

    def test_each_legacy_quirk_is_now_a_reported_error(self):
        rows, errors = parse_ledger(SAMPLE.read_text())
        self.assertEqual([r[0] for r in rows], ["Ali Khan", "Sara", "Omar"])
        joined = "\n".join(errors)
        for expected in ("line 4: expected 3 columns", "line 5: Phone is required",
                         "line 6: Balance must be between 1", "line 7: Balance must be a whole number"):
            self.assertIn(expected, joined)

    def test_quoted_thousands_separator_is_read_correctly(self):
        rows, errors = parse_ledger('name,phone,balance\nBilal,0302,"1,200"\n')
        self.assertEqual((rows, errors), ([("Bilal", "0302", 1200)], []))

    def test_header_blank_lines_zero_and_duplicates(self):
        self.assertEqual(parse_ledger("a,b,c\n")[1], ["line 1: header must be name,phone,balance"])
        self.assertEqual(parse_ledger("")[1], ["line 1: header must be name,phone,balance"])
        rows, errors = parse_ledger("Name,Phone,Balance\n\nAli,1,0\nBo,2,5\nCy,2,6\n")
        self.assertEqual(rows, [("Bo", "2", 5)])
        self.assertEqual(errors, ["line 5: phone 2 appears twice"])

    def test_all_or_nothing(self):
        with self.assertRaises(ShopError):
            import_ledger(self.shop, str(SAMPLE))
        self.assertEqual(self.shop.query("SELECT COUNT(*) FROM customers")[0][0], 0)

    def test_clean_file_updates_debt(self):
        path = self.csv("name,phone,balance\nAli,0300,1500\nSara,0301,700\n")
        self.assertEqual(import_ledger(self.shop, path), 2)
        self.shop.add_product("Sugar", 100, 5)
        self.shop.sell(1, 2, 1, True)
        self.assertEqual(self.shop.debt(1), 1700)
        self.shop.pay(1, 1700)
        self.assertEqual(self.shop.debt(1), 0)
        self.assertEqual({r["name"]: r["due"] for r in self.shop.customers_with_debt()}, {"Ali": 0, "Sara": 700})

    def test_importing_twice_is_refused_not_doubled(self):
        path = self.csv("name,phone,balance\nAli,0300,1500\n")
        import_ledger(self.shop, path)
        self.assertRaises(ShopError, import_ledger, self.shop, path)
        self.assertEqual(self.shop.debt(1), 1500)

    def test_existing_customer_is_reused_by_phone(self):
        self.shop.add_customer("Ali K", "0300")
        import_ledger(self.shop, self.csv("name,phone,balance\nAli Khan,0300,50\n"))
        self.assertEqual(self.shop.query("SELECT COUNT(*) FROM customers")[0][0], 1)

    def test_missing_or_binary_file(self):
        self.assertRaises(ShopError, import_ledger, self.shop, "/no/such/file.csv")
        binary = Path(tempfile.mkdtemp()) / "x.csv"; binary.write_bytes(b"\xff\xfe\x00\x80")
        self.assertRaises(ShopError, import_ledger, self.shop, str(binary))


if __name__ == "__main__":
    unittest.main()
