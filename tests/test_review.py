import unittest,sys,pathlib,copy,tempfile
sys.path.insert(0,str(pathlib.Path(__file__).resolve().parents[1]/'scripts'))
from review import run,load,output
ROOT=pathlib.Path(__file__).resolve().parents[1]
class TestReview(unittest.TestCase):
 def setUp(self):self.d=load(ROOT/'examples/design.json');self.a=load(ROOT/'examples/actual.json');self.r=load(ROOT/'rules/pc-tokens.json')
 def test_diff(self):self.assertEqual(run(self.d,self.a,self.r)['issues'][0]['category'],'IMPLEMENTATION_MISMATCH')
 def test_retest(self):
  old=run(self.d,self.a,self.r);self.a['nodes'][0]['styles']['font-size']='16px';self.assertEqual(run(self.d,self.a,self.r,old)['issues'][0]['status'],'已通过')
 def test_missing(self):
  old=run(self.d,self.a,self.r);self.a['nodes']=[];self.assertIn('无法验证',[i['status'] for i in run(self.d,self.a,self.r,old)['issues']])
 def test_platform(self):
  self.r['platform']='mobile';self.assertRaises(ValueError,run,self.d,self.a,self.r)
 def test_invalid_platform(self):
  for value in ('multi',['pc','mobile'],None):
   for obj in (self.d,self.a,self.r):obj['platform']=value
   self.assertRaises(ValueError,run,self.d,self.a,self.r)
 def test_cross_platform_retest(self):
  old=run(self.d,self.a,self.r);old['platform']='mobile';self.assertRaises(ValueError,run,self.d,self.a,self.r,old)
 def test_mobile(self):
  for obj in (self.d,self.a,self.r):obj['platform']='mobile'
  self.assertEqual(run(self.d,self.a,self.r)['platform'],'mobile')
 def test_rule(self):
  self.r['rules']=[dict(status='verified',source='示例',selector='#button',property='font-size',value='18px')];self.assertEqual(len(run(self.d,self.a,self.r)['issues']),3)
 def test_output(self):
  with tempfile.TemporaryDirectory() as t:
   p=pathlib.Path(t);output(run(self.d,self.a,self.r),p,ROOT/'examples/page.png');self.assertTrue((p/'annotated.png').exists());self.assertTrue((p/'report.html').exists())
