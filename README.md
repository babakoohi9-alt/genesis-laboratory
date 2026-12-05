# Genesis Laboratory

Artificial life, genetic evolution and emergent intelligence experiments.

## Biological world (v1)

The new `genesis_life.py` engine uses **one tick = one simulated day**. Playback speed belongs to the viewer and never changes simulation state. The initial human-like profile uses a 270-day gestation baseline and 15-year maturity baseline; these are experimental parameters, not universal biology.

- Finite shared food store with explicit daily regrowth and per-creature consumption.
- Creature energy is spent on upkeep and pregnancy; newborn energy is transferred from the mother.
- Individual age, sex, parents, generation, position, genome and pregnancy state.
- Seeded deterministic daily transitions.
- Compact `world_snapshot.json` for the browser viewer.
- Run `python -m unittest discover -p 'test*.py' -v` then `python genesis_life.py`.

The older generation-based experiment remains in `genesis.py` for comparison. The biological engine is a separate, testable track until its behaviour is validated.

## Browser viewer

Open `index.html` from a local web server or GitHub Pages. It reads `world_snapshot.json` from the same directory. A snapshot is produced by running the biological engine. On a phone, use landscape orientation for the habitat view.
