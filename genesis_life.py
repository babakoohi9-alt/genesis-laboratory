"""Deterministic, resource-limited artificial-life simulation.

One tick is one simulated day. Rendering/playback speed is deliberately external
to this module so it cannot alter biological outcomes.
"""
from __future__ import annotations
import json, math, random
from pathlib import Path

STATE_FILE = Path("genesis_life_state.json")
SNAPSHOT_FILE = Path("world_snapshot.json")
DAYS_PER_YEAR = 365
INITIAL_POPULATION = 24
INITIAL_FOOD = 900.0
FOOD_CAPACITY = 1200.0
FOOD_REGEN_PER_DAY = 2.5
FOOD_ENERGY = 4.0
DAILY_UPKEEP = 0.22
FEEDING_AMOUNT = 1.0
GESTATION_DAYS = 270
MATURITY_DAYS = 15 * DAYS_PER_YEAR
LIFESPAN_DAYS = 70 * DAYS_PER_YEAR
BIRTH_ENERGY = 3.0
REPRODUCTION_RESERVE = 8.0
PREGNANCY_DAILY_COST = 0.08
MUTATION_SD = 0.06
WORLD_SIZE = 100.0

def _agent(aid, day, rng, genome=None, sex=None, age=None, x=None, y=None):
    genome = genome or {"efficiency": rng.uniform(.75, 1.25), "mobility": rng.uniform(.6, 1.4), "fertility": rng.uniform(.7, 1.3)}
    return {"id": aid, "parents": [], "generation": 0, "sex": sex or rng.choice(["female","male"]),
            "age_days": age if age is not None else 18*DAYS_PER_YEAR,
            "energy": 12.0, "x": x if x is not None else rng.random()*WORLD_SIZE,
            "y": y if y is not None else rng.random()*WORLD_SIZE,
            "genome": dict(genome), "pregnancy": None, "alive": True}

def new_world(seed=20261205):
    rng = random.Random(seed)
    agents = [_agent(i, 0, rng) for i in range(INITIAL_POPULATION)]
    return {"schema_version": 1, "seed": seed, "day": 0, "next_id": INITIAL_POPULATION,
            "food": INITIAL_FOOD, "agents": agents, "history": [], "births_total": 0, "deaths_total": 0, "frames": []}

def load_world(path=STATE_FILE):
    p=Path(path)
    if p.exists():
        w=json.loads(p.read_text())
        if w.get("schema_version") != 1: raise ValueError("Unsupported life-world schema")
        return w
    return new_world()

def _mutate(genome, rng):
    return {k:max(.1,v+rng.gauss(0,MUTATION_SD)) for k,v in genome.items()}

def step(world):
    """Advance exactly one biological day; return a compact daily record."""
    rng=random.Random((world["seed"] * 1_000_003 + world["day"] * 97_409) & ((1<<64)-1))
    world["day"] += 1
    day=world["day"]
    world["food"]=min(FOOD_CAPACITY, world["food"]+FOOD_REGEN_PER_DAY)
    alive=[a for a in world["agents"] if a["alive"]]
    rng.shuffle(alive)
    births=[]; deaths=0; starvation_deaths=0; age_deaths=0; eaten=0.0

    # Daily movement, foraging, energy costs, pregnancy and natural mortality.
    for a in alive:
        a["age_days"] += 1
        a["x"]=(a["x"]+rng.uniform(-1,1)*a["genome"]["mobility"])%WORLD_SIZE
        a["y"]=(a["y"]+rng.uniform(-1,1)*a["genome"]["mobility"])%WORLD_SIZE
        if world["food"] >= FEEDING_AMOUNT and a["energy"] < 18:
            bite=min(FEEDING_AMOUNT, world["food"])
            world["food"]-=bite; eaten+=bite
            a["energy"] += bite*FOOD_ENERGY*a["genome"]["efficiency"]
        a["energy"] -= DAILY_UPKEEP
        if a["pregnancy"]:
            a["energy"] -= PREGNANCY_DAILY_COST
            a["pregnancy"]["days_remaining"] -= 1
        if a["energy"] <= 0 or a["age_days"] >= LIFESPAN_DAYS:
            a["alive"]=False; deaths+=1
            if a["energy"] <= 0:
                starvation_deaths += 1
            else:
                age_deaths += 1
        elif a["pregnancy"] and a["pregnancy"]["days_remaining"] <= 0:
            # Maternal energy is transferred to the newborn, not created.
            if a["energy"] >= BIRTH_ENERGY + 1:
                a["energy"] -= BIRTH_ENERGY
                child=_agent(world["next_id"], day, rng, _mutate(a["genome"],rng),
                             age=0, x=a["x"], y=a["y"])
                child["parents"]=[a["id"], a["pregnancy"]["father_id"]]
                child["generation"]=a["generation"]+1
                child["energy"]=BIRTH_ENERGY
                births.append(child); world["next_id"]+=1
            a["pregnancy"]=None

    # Mate matching is one-to-one per day. Only mature, healthy, non-pregnant
    # females and mature males can conceive. Gestation is a real 270-day timer.
    females=[a for a in alive if a["alive"] and a["sex"]=="female" and
             a["age_days"]>=MATURITY_DAYS and a["pregnancy"] is None and a["energy"]>=REPRODUCTION_RESERVE]
    males=[a for a in alive if a["alive"] and a["sex"]=="male" and
           a["age_days"]>=MATURITY_DAYS and a["energy"]>=REPRODUCTION_RESERVE]
    rng.shuffle(females); rng.shuffle(males)
    for mother,father in zip(females,males):
        if rng.random() < min(.025, .003*mother["genome"]["fertility"]*father["genome"]["fertility"]):
            mother["pregnancy"]={"days_remaining":GESTATION_DAYS,"father_id":father["id"],"conceived_day":day}

    world["agents"]=[a for a in world["agents"] if a["alive"]]+births
    world["births_total"]+=len(births); world["deaths_total"]+=deaths
    living=world["agents"]
    adults=[a for a in living if a["age_days"]>=MATURITY_DAYS]
    adult_females=sum(a["sex"]=="female" for a in adults)
    adult_males=sum(a["sex"]=="male" for a in adults)
    def trait_stats(name):
        values=[a["genome"][name] for a in living]
        mean=sum(values)/len(values) if values else 0.0
        variance=sum((v-mean)**2 for v in values)/len(values) if values else 0.0
        return round(mean,5),round(variance,7)
    efficiency_mean,efficiency_variance=trait_stats("efficiency")
    mobility_mean,mobility_variance=trait_stats("mobility")
    fertility_mean,fertility_variance=trait_stats("fertility")
    energies=[a["energy"] for a in living]
    record={"day":day,"year":round(day/DAYS_PER_YEAR,3),"population":len(living),
            "births":len(births),"deaths":deaths,"starvation_deaths":starvation_deaths,
            "age_deaths":age_deaths,"food":round(world["food"],3),
            "food_eaten":round(eaten,3),"pregnancies":sum(bool(a["pregnancy"]) for a in living),
            "juveniles":sum(a["age_days"]<MATURITY_DAYS for a in living),
            "adult_females":adult_females,"adult_males":adult_males,
            "mean_energy":round(sum(energies)/len(energies),4) if energies else 0.0,
            "min_energy":round(min(energies),4) if energies else 0.0,
            "mean_age_years":round(sum(a["age_days"] for a in living)/max(1,len(living))/DAYS_PER_YEAR,2),
            "efficiency_mean":efficiency_mean,"efficiency_variance":efficiency_variance,
            "mobility_mean":mobility_mean,"mobility_variance":mobility_variance,
            "fertility_mean":fertility_mean,"fertility_variance":fertility_variance}
    world["history"].append(record)
    world.setdefault("frames", []).append({"day":day,"creatures":[
        {"id":a["id"],"x":round(a["x"],3),"y":round(a["y"],3),
         "age_days":a["age_days"],"pregnant":bool(a["pregnancy"])}
        for a in living]})
    world["frames"]=world["frames"][-3650:]
    return record

def run_days(world, days=365):
    return [step(world) for _ in range(days)]

def save_world(world, state_path=STATE_FILE, snapshot_path=SNAPSHOT_FILE):
    Path(state_path).write_text(json.dumps(world,separators=(",",":")))
    # Keep the viewer payload compact while retaining inspectable individual lives.
    snapshot={"schema_version":1,"day":world["day"],"year":round(world["day"]/DAYS_PER_YEAR,2),
      "food":round(world["food"],2),"population":len(world["agents"]),
      "births_total":world["births_total"],"deaths_total":world["deaths_total"],
      "history":world["history"][-730:],"frame_start_day":world["frames"][0]["day"] if world.get("frames") else world["day"],"frames":world.get("frames",[]),
      "creatures":[{k:a[k] for k in ("id","parents","generation","sex","age_days","energy","x","y","genome","pregnancy")} for a in world["agents"]]}
    Path(snapshot_path).write_text(json.dumps(snapshot,separators=(",",":")))

def main():
    world=load_world()
    records=run_days(world,365)
    save_world(world)
    last=records[-1]
    print("GENESIS BIOLOGICAL WORLD")
    print(f"Day {world['day']} | Year {world['day']/DAYS_PER_YEAR:.2f} | Population {last['population']} | Food {last['food']}")
    print(f"Births total {world['births_total']} | Deaths total {world['deaths_total']} | Pregnancies {last['pregnancies']}")

if __name__=="__main__": main()
