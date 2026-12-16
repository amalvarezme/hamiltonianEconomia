import unittest
import interpret as i


class ExplainChecks(unittest.TestCase):
    def test_no_sign_credit_for_missing_or_opposed_explanations(self):
        self.assertEqual(i.sign([.01]*5),1)
        self.assertEqual(i.sign([-.01]*5),-1)
        self.assertEqual(i.sign([0.]*5),0)
        self.assertEqual(i.sign([-.01]*4+[.01]),0)

    def test_replay_outputs_and_colombia(self):
        out=i.calculate()
        col=[r for r in out if r['country']=='COL' and r['h']==1 and r['arm']=='energy']
        self.assertEqual(len(col),len(i.GROUPS))
        self.assertTrue(all(r['dates']==8 for r in col))
        self.assertTrue(all(r['agreed']<=r['active']<=8 for r in col))
        vacancies=next(r for r in col if r['feature']=='vacancy_pct')
        self.assertEqual(vacancies['active'],0)
        self.assertTrue(any(r['feature']=='advanced_pct' and r['active'] for r in col))
