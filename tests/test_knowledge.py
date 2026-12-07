"""Local knowledge lifecycle tests; no real user database or network."""
import datetime as dt
import json
from pathlib import Path
from contextlib import closing
import subprocess
import sys
import tempfile
import unittest

SCRIPTS = Path(__file__).resolve().parents[1] / 'skills/skill-prompt-architect/scripts'
sys.path.insert(0,str(SCRIPTS))
import knowledge as k

TODAY = dt.date(2026,12,7)
LESSON = {'domain':'software','stack':['python','fastapi'],'problem':'Observation time is not current time.','recommendation':'Compute current time independently.'}
PROOF = {'kind':'observed_test','reference':'a'*64,'observed_on':'2026-12-07','ttl_days':30}
CTX = k.scope('software',['python','fastapi'])


class KnowledgeTests(unittest.TestCase):
    def setUp(self):
        t = tempfile.TemporaryDirectory(); self.addCleanup(t.cleanup)
        self.path = Path(t.name)/'knowledge.sqlite3'

    def enable(self):
        with k.connect(self.path,create=True,write=True) as db:
            db.execute('UPDATE settings SET enabled=1')

    def save(self, value=None, proof=None, confirm=True):
        with k.connect(self.path,write=True) as db:
            ident = k.add(db,value or LESSON,TODAY)['id']
            if confirm: k.confirm(db,ident,proof or PROOF,TODAY)
            return ident

    def context(self,ctx=CTX,current=TODAY):
        with k.connect(self.path) as db: return k.retrieve(db,ctx,current)['lessons']

    def cli(self,*args,data=None):
        return subprocess.run([sys.executable,str(SCRIPTS/'knowledge.py'),'--db',str(self.path),*args],input=json.dumps(data) if data is not None else None,text=True,capture_output=True)

    def test_read_only_fresh(self):
        self.assertEqual(self.context(),[])
        self.assertEqual(self.cli('status').returncode,0)
        self.assertFalse(self.path.exists())

    def test_opt_in(self):
        with self.assertRaises(ValueError): self.save()
        self.assertFalse(self.path.exists())

    def test_candidate_not_retrieved(self):
        self.enable(); self.save(confirm=False)
        self.assertEqual(self.context(),[])

    def test_confirm_persistence(self):
        self.enable(); ident=self.save()
        self.assertEqual(self.context()[0]['id'],ident)
        self.assertEqual(self.context()[0]['evidence']['expires_on'],'2027-01-06')

    def test_expiry(self):
        self.enable(); self.save()
        self.assertEqual(len(self.context(current=dt.date(2027,1,6))),1)
        self.assertEqual(self.context(current=dt.date(2027,1,7)),[])
        with k.connect(self.path) as db:
            self.assertEqual(k.records(db,dt.date(2027,1,7))[0]['status'],'stale')

    def test_scope_and_stack(self):
        self.enable(); self.save()
        for ctx in [k.scope('software',['python']),k.scope('research',['python','fastapi']),k.scope('software',['rust'])]:
            self.assertEqual(self.context(ctx),[])
        self.assertEqual(len(self.context(k.scope('software',['python','fastapi','httpx']))),1)

    def test_project_isolation_and_order(self):
        self.enable(); generic=self.save(); specific=self.save(dict(LESSON,project='alpha'))
        self.assertEqual([r['id'] for r in self.context(k.scope('software',['python','fastapi'],'alpha'))],[specific,generic])
        self.assertEqual([r['id'] for r in self.context(k.scope('software',['python','fastapi'],'beta'))],[generic])

    def test_disable_and_reenable(self):
        self.enable(); self.save(); self.assertEqual(self.cli('disable').returncode,0)
        self.assertEqual(self.context(),[])
        self.assertEqual(len(json.loads(self.cli('export').stdout)['lessons']),1)
        self.assertEqual(self.cli('enable').returncode,0); self.assertEqual(len(self.context()),1)

    def test_confirmation_required(self):
        self.enable(); ident=self.save(confirm=False)
        self.assertEqual(self.cli('confirm',ident,'-',data=PROOF).returncode,2)
        self.assertEqual(self.context(),[])
        self.assertEqual(self.cli('confirm',ident,'-','--confirm',data=dict(PROOF,observed_on=k.today().isoformat())).returncode,0)

    def test_revoke_and_forget(self):
        self.enable(); ident=self.save()
        self.assertEqual(self.cli('revoke',ident).returncode,0); self.assertEqual(self.context(),[])
        with k.connect(self.path,write=True) as db:
            with self.assertRaises(ValueError): k.confirm(db,ident,PROOF,TODAY)
        self.assertEqual(self.cli('forget',ident).returncode,0)
        self.assertEqual(json.loads(self.cli('export').stdout)['lessons'],[])

    def test_reset_and_forget_project(self):
        self.enable(); self.save(); self.save(dict(LESSON,project='alpha'))
        self.assertEqual(self.cli('forget-project','alpha').returncode,0)
        self.assertEqual(len(json.loads(self.cli('export').stdout)['lessons']),1)
        self.assertEqual(self.cli('reset').returncode,2)
        self.assertEqual(self.cli('reset','--confirm').returncode,0)
        self.assertFalse(json.loads(self.cli('status').stdout)['enabled'])
        self.assertEqual(json.loads(self.cli('export').stdout)['lessons'],[])

    def test_duplicate(self):
        self.enable(); self.save()
        with self.assertRaises(ValueError): self.save()

    def test_invalid_evidence(self):
        for proof in [dict(PROOF,kind='user_reported'),dict(PROOF,reference='bad'),dict(PROOF,ttl_days=0),dict(PROOF,ttl_days=366),dict(PROOF,observed_on='2027-01-01'),dict(PROOF,observed_on='2025-01-01'),dict(PROOF,kind='official_documentation',reference='https://example.com/?key=abc')]:
            with self.subTest(proof=proof), self.assertRaises(ValueError): k.evidence(proof,TODAY)

    def test_official_doc_metadata(self):
        proof=dict(PROOF,kind='official_documentation',reference='https://docs.python.org/3/library/zoneinfo.html')
        self.assertEqual(k.evidence(proof,TODAY)['reference'],proof['reference'])

    def test_secret_rejection(self):
        self.enable()
        for problem in ['password=example', 'C:\\Users\\Private\\file', 'Bearer '+ 'a'*30]:
            with self.subTest(problem=problem), self.assertRaises(ValueError): self.save(dict(LESSON,problem=problem))
        self.assertEqual(self.context(),[])

    def test_revalidation_no_stale_extension(self):
        self.enable(); ident=self.save()
        with k.connect(self.path,write=True) as db:
            with self.assertRaises(ValueError): k.confirm(db,ident,dict(PROOF,ttl_days=60),TODAY)
            k.confirm(db,ident,dict(PROOF,observed_on='2027-01-08'),dt.date(2027,1,8))
        self.assertEqual(len(self.context(current=dt.date(2027,1,8))),1)

    def test_unknown_schema(self):
        self.enable()
        import sqlite3
        with closing(sqlite3.connect(self.path)) as db, db: db.execute('PRAGMA user_version=99')
        self.assertEqual(self.cli('status').returncode,2)
