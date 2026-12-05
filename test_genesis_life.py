import unittest
import genesis_life as g
from unittest.mock import patch

class BiologicalWorldTests(unittest.TestCase):
    def test_clock_advances_one_day(self):
        w=g.new_world(10); g.step(w)
        self.assertEqual(w["day"],1)
    def test_gestation_is_not_instant(self):
        w=g.new_world(11)
        mother=w["agents"][0]; mother["sex"]="female"; mother["age_days"]=g.MATURITY_DAYS
        mother["energy"]=20; mother["pregnancy"]={"days_remaining":g.GESTATION_DAYS,"father_id":1,"conceived_day":0}
        w["agents"]= [mother]
        for _ in range(g.GESTATION_DAYS-1): g.step(w)
        self.assertEqual(len(w["agents"]),1)
        g.step(w)
        self.assertEqual(len(w["agents"]),2)
        self.assertEqual(w["agents"][1]["age_days"],0)
    def test_no_reproduction_before_maturity(self):
        w=g.new_world(12)
        for a in w["agents"]:
            a["age_days"]=g.MATURITY_DAYS-11
            a["energy"]=20
        for _ in range(10): g.step(w)
        self.assertEqual(sum(bool(a["pregnancy"]) for a in w["agents"]),0)
    def test_food_is_finite_and_accounted(self):
        w=g.new_world(13); w["food"]=0
        for a in w["agents"]: a["energy"]=1
        before=w["food"]
        with patch.object(g,"FOOD_REGEN_PER_DAY",0):
            r=g.step(w)
        self.assertEqual(w["food"],0)
        self.assertEqual(r["food_eaten"],0)
        self.assertGreaterEqual(before,0)
    def test_food_collapse_causes_starvation_without_free_energy(self):
        w=g.new_world(14)
        w["food"]=0
        for a in w["agents"]:
            a["energy"]=0.1
        with patch.object(g,"FOOD_REGEN_PER_DAY",0):
            r=g.step(w)
        self.assertEqual(r["food_eaten"],0)
        self.assertEqual(r["deaths"],g.INITIAL_POPULATION)
        self.assertEqual(r["population"],0)

    def test_seeded_runs_are_reproducible(self):
        a=g.new_world(99); b=g.new_world(99)
        self.assertEqual(g.run_days(a,40),g.run_days(b,40))
    def test_speed_independent_daily_ticks(self):
        a=g.new_world(77); b=g.new_world(77)
        g.run_days(a,30)
        for _ in range(30): g.step(b)
        self.assertEqual(a,b)

if __name__=="__main__": unittest.main()
