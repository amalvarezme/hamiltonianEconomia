import unittest
import reach as r

class Tests(unittest.TestCase):
    def test_missing_interval_contains_all_placements(self):
        obs=[(0,104,30),(50,51,10)]
        lo,hi=r.eligible(obs,52,2)
        self.assertEqual((lo,hi),(10,40))

    def test_variational_bounds_agree_with_flow_lp(self):
        for a,b in [(0,0),(0,10),(9,9),(10,28)]:
            for e in [0.,4.4]:
                x=r.bounds(a,b,.55,.85,e)
                y=r.linear_program(a,b,.55,.85,e)
                for i,j in zip(x,y):
                    self.assertAlmostEqual(i,j,places=4)

    def test_no_carry_clocks_agree(self):
        z=r.simulated(713,False)
        self.assertAlmostEqual(z['truth']['COL_search'],z['truth']['COL_min'])
