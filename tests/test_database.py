import sys,tempfile,sqlite3,unittest
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'tools'))
from build_db import build
from query import query,fields,TABLES
class DatabaseTests(unittest.TestCase):
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory();self.db=sqlite3.connect(build(Path(self.tmp.name)/'test.db'));self.db.execute('PRAGMA foreign_keys=ON')
    def tearDown(self): self.db.close();self.tmp.cleanup()
    def test_integrity(self):
        self.assertEqual(self.db.execute('PRAGMA foreign_key_check').fetchall(),[])
        self.assertEqual(self.db.execute('PRAGMA integrity_check').fetchone(),('ok',))
        self.assertGreaterEqual(len(query(self.db,'disclosure')),2)
    def test_every_field(self):
        for t in TABLES:
            for f in fields(self.db,t):
                query(self.db,table=t,filters=[(f,'contains','x')],sort=f,columns=[f])
    def test_join(self):
        r=query(self.db,table='obligation_details',filters=[('actor','eq','Police'),('topic','eq','Disclosure')])
        self.assertEqual(r[0]['source_id'],'S001')
    def test_pagination(self):
        self.assertEqual(query(self.db,limit=1,offset=1),query(self.db,limit=2)[1:])
    def test_injection(self):
        with self.assertRaises(ValueError): query(self.db,filters=[('id; DROP TABLE sources','eq','x')])
        self.assertEqual(query(self.db,filters=[('id','eq',"' OR 1=1 --")]),[])
        self.assertEqual({r['id'] for r in query(self.db,search='%')},{r[0] for r in self.db.execute('SELECT * FROM sources') if any('%' in str(v) for v in r if v is not None)})
    def test_dates(self):
        self.assertEqual(query(self.db,as_of='2006-02-20'),[])
        i=self.db.execute('SELECT id FROM instruments LIMIT 1').fetchone()[0]
        k=self.db.execute('SELECT id FROM source_kinds LIMIT 1').fetchone()[0]
        self.db.execute("INSERT INTO source_versions VALUES ('TEST',?,?,'','https://example.org',NULL,'2006-01-01','2007-01-01','verified_historical','synthetic')",(i,k))
        self.assertEqual([r['id'] for r in query(self.db,as_of='2006-01-01')],['TEST'])
        self.assertEqual(query(self.db,as_of='2007-01-01'),[])
    def test_invalid_relation(self):
        with self.assertRaises(sqlite3.IntegrityError): self.db.execute("INSERT INTO obligation_sources VALUES ('missing','S001')")
