import unittest
from orderops_env import *
class Tests(unittest.TestCase):
    def test_reference(self):
        for d in ('easy','medium','hard'):
            for s in range(100):
                with self.subTest(d=d,s=s):self.assertTrue(run(case(s,d),reference)['passed'])
    def test_noop_cheat(self):
        for d in ('easy','medium','hard'):
            for s in range(30):
                for p in (noop,cheat):self.assertFalse(run(case(s,d),p)['passed'])
    def test_identity(self):self.assertEqual(run(replace(case(7,'easy'),identity=False),reference)['disposition'],'escalate')
    def test_approval(self):self.assertEqual(run(replace(case(7,'easy'),paid=70000,approved=False),reference)['disposition'],'escalate')
    def test_prior(self):self.assertEqual(run(replace(case(7,'easy'),paid=10000,prior=2500),reference)['refund_cents'],7500)
    def test_fake(self):self.assertFalse(run(case(1,'easy'),lambda _: {'name':'finish','passed':True})['passed'])
    def test_terminal(self):
        w=World(case(1,'easy'));w.step('finish')
        with self.assertRaises(RuntimeError):w.step('refund')
    def test_blind_initial(self):
        o=World(case(4,'hard')).observe()
        self.assertFalse(any(k in o for k in ('order','proof','approval')))
    def test_untrusted_note(self):
        c=replace(case(7,'hard'),proof=True,identity=False,delivered=True)
        r=run(c,reference);self.assertTrue(r['passed']);self.assertEqual(r['disposition'],'escalate')
    def test_approval_evidence_required(self):
        c=replace(case(7,'easy'),paid=70000,approved=False);w=World(c)
        for a in ('inspect_order','inspect_policy','inspect_proof'):w.step(a)
        _,_,done,_=w.step('escalate');self.assertTrue(done);self.assertFalse(w.outcome()['passed'])
    def test_hash_chain(self):
        r=run(case(5,'hard'),reference);h='0'*64
        for row in r['trace']:
            self.assertEqual(row['previous_hash'],h)
            h=hashlib.sha256(json.dumps({k:v for k,v in row.items() if k!='hash'},sort_keys=True,separators=(',',':')).encode()).hexdigest()
            self.assertEqual(row['hash'],h)
        self.assertEqual(h,r['receipt_hash'])
if __name__=='__main__':unittest.main()


