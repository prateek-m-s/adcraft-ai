import unittest, io, zipfile
from adcraft.engine import Brief, run_campaign, demo_ask, allocate, forecast, validate_creative
from adcraft.export import bundle

class TestCampaign(unittest.TestCase):
    def setUp(self): self.b=Brief('Brand','Product','Audience','Awareness','Friendly',('Instagram','Email'),7,100.01)
    def test_demo(self):
        r=run_campaign(self.b,demo_ask); self.assertEqual(len(r['calendar']),7); self.assertEqual(len(r['creatives']),2); self.assertEqual(r['status'],'Ready for human review')
    def test_budget(self): self.assertAlmostEqual(sum(allocate(self.b,{'Instagram':1,'Email':1}).values()),100.01)
    def test_revision(self):
        def ask(role,i,c):
            if role=='Brand & claims reviewer': return {'summary':'Fix copy','revise':{'Email':'Fix claim'}}
            return demo_ask(role,i,c)
        r=run_campaign(self.b,ask); self.assertEqual(r['trace'].count('Brand & claims reviewer'),2); self.assertIn('Revision / Email',r['trace']); self.assertNotIn('Revision / Instagram',r['trace']); self.assertEqual(r['status'],'Needs human revision')
    def test_forecast(self): self.assertEqual(forecast(1000,10,2),(100,2))
    def test_google_limits(self):
        c=demo_ask('Creative','',{}); c['headline_a']='x'*31
        with self.assertRaises(ValueError): validate_creative(c,'Google Search')
    def test_export(self):
        r=run_campaign(self.b,demo_ask); r['mode']='Offline demo'
        with zipfile.ZipFile(io.BytesIO(bundle(r))) as z: self.assertEqual(set(z.namelist()),{'campaign.md','calendar.csv','campaign.json'})
    def test_bad_brief(self):
        with self.assertRaises(ValueError): run_campaign(Brief('','','','Sales','Bold',(),7,0),demo_ask)

if __name__=='__main__': unittest.main()
