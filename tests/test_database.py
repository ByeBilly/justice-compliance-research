import sys,tempfile,sqlite3,unittest
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'tools'))
from build_db import build
from query import query
class DatabaseTests(unittest.TestCase):
    def test_build_and_search(self):
        with tempfile.TemporaryDirectory() as d:
            with sqlite3.connect(build(Path(d)/'test.db')) as db:
                db.row_factory=sqlite3.Row
                self.assertGreaterEqual(len(query(db,'disclosure')),2)
                self.assertEqual(query(db,as_of='2006-02-20'),[])
                self.assertEqual(db.execute('PRAGMA foreign_key_check').fetchall(),[])
                db.execute("INSERT INTO sources VALUES ('TEST','Queensland','statute','Test','','https://example.org',NULL,'2006-01-01','2007-01-01','verified_historical','synthetic')")
                self.assertEqual([r['id'] for r in query(db,as_of='2006-01-01')],['TEST'])
                self.assertEqual(query(db,as_of='2007-01-01'),[])
