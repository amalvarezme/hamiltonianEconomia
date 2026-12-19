import unittest
import numpy as np
import flow_gate as g


class FlowGateTests(unittest.TestCase):
    def test_aligns_previous_forecast_to_release_not_future_or_other_episode(self):
        rows=[dict(episode=e,view=v,origin=t,x=[0,0,0,.08,0,int(v=='flows'),0])
              for e,v,t in [('a','flows',4),('b','flows',2),('a','flows',2),
                            ('a','rates',2),('a','rates',4),('b','flows',8)]]
        forecasts=np.array([[.32,.30,.28],[.20,.17,.18],[.10,.09,.06],
                            [.5,.4,.3],[.1,.1,.1],[.8,.6,.4]])
        features=g.history(rows,forecasts)
        np.testing.assert_allclose(features[0],[.02,.01,.02])
        self.assertTrue(np.isnan(features[1:]).all())
        for r in rows:
            r.update(y=-1.,regime='arbitrary',future_flows=[888,999])
        np.testing.assert_equal(g.history(rows,forecasts),features)

    def test_mask_fails_closed(self):
        f=np.array([[.1,.2,.3],[np.nan,np.nan,np.nan],[.3,.1,.5]])
        self.assertEqual(g.active(f,dict(feature=0,below=True,cut=.2,step=.75)).tolist(),[True,False,False])
        self.assertFalse(g.active(f,g.OFF).any())

    def test_unseen_regime_and_blinded_families(self):
        train=g.episodes('train',1)
        test=g.episodes('challenge_fixture',1)
        self.assertNotIn('reversal',{r['regime'] for r in train})
        self.assertIn('reversal',{r['regime'] for r in test})
        self.assertFalse({r['episode'] for r in train}&{r['episode'] for r in test})
        self.assertTrue(all(len(r['x'])==7 for r in test))
