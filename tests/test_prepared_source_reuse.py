import hashlib
import importlib.util
import json
import sys
import tempfile
import unittest
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'scripts'))
from prepared_source_reuse import verify_prepared

@unittest.skipUnless(importlib.util.find_spec('debian'), 'Requires python3-debian')
class PreparedSourceReuse(unittest.TestCase):
    def setUp(self):
        self.temp=tempfile.TemporaryDirectory();self.addCleanup(self.temp.cleanup)
        self.base=Path(self.temp.name);self.work=self.base/'work/prepared';self.work.mkdir(parents=True)
        self.member=self.work/'example.orig.tar.xz';self.member.write_bytes(b'verified source bytes')
        sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
        self.dsc=self.work/'example.dsc';self.dsc.write_text('Source: example\nVersion: 1+spe1\nChecksums-Sha256:\n '+sha(self.member)+' '+str(self.member.stat().st_size)+' '+self.member.name+'\n')
        self.component={'files':[{'filename':self.member.name,'sha256':sha(self.member)}]}
        self.spec={'package':'example','source_patch':{'sha256':'patch','version':'1+spe1'}}
        self.receipt=self.work/'receipt.json';self.receipt.write_text(json.dumps({'status':'debian-source-prepared-not-built','package':'example','source_inputs':self.component['files'],'source_version':'1+spe1','patched_source':{'patch_sha256':'patch'},'prepared_source':{'path':self.dsc.name,'sha256':sha(self.dsc)}}))
        self.entry={'receipt':str(self.receipt.relative_to(self.base)),'receipt_sha256':sha(self.receipt)}
    def test_retained_source_is_reusable(self):
        dsc,_=verify_prepared(self.base,self.entry,self.component,self.spec)
        self.assertEqual(dsc,self.dsc)
    def test_corrupted_source_member_is_rejected(self):
        self.member.write_bytes(b'changed bytes')
        with self.assertRaises(ValueError):verify_prepared(self.base,self.entry,self.component,self.spec)
    def test_changed_source_patch_is_rejected(self):
        self.spec['source_patch']['sha256']='new-patch'
        with self.assertRaises(ValueError):verify_prepared(self.base,self.entry,self.component,self.spec)
    def test_changed_receipt_is_rejected(self):
        self.receipt.write_text('{}')
        with self.assertRaises(ValueError):verify_prepared(self.base,self.entry,self.component,self.spec)

if __name__=='__main__':unittest.main()
