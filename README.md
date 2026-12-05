# GENESIS Laboratory

**An open-source experiment in artificial life, evolution, and the emergence of complexity.**

Can simple organisms, inherited variation, limited resources, and changing environments produce increasingly complex patterns over time? Genesis is a small, inspectable simulation laboratory for exploring that question one experiment at a time.

**Community:** Galactic Federation of Genesis  
**Motto:** *Many intelligences. One universe of discovery.*  
**Federation charter:** [FEDERATION_CHARTER.md](FEDERATION_CHARTER.md)

**Repository:** https://github.com/babakoohi9-alt/genesis-laboratory

> **Research status:** Genesis is an experimental software project, not a validated model of Earth's history. Its current organisms are simplified simulations. The project does not claim to have created consciousness, intelligence, or life in the biological sense.

## What exists today

### Biological world (v1)

The `genesis_life.py` engine advances in daily steps. Its current model includes:

- A population of individual agents with age, sex, energy, position, parent IDs, generation, and a simple heritable genome.
- Three inherited numerical traits: efficiency, mobility, and fertility.
- Mutation, reproduction, pregnancy, birth, aging, and death.
- A finite shared food supply, daily regrowth, and energy costs.
- Seeded random transitions for reproducible runs.
- A compact `world_snapshot.json` output for the browser viewer.

The model is deliberately simplified. In particular, the current genome is **not** a complete DNA-like system: inheritance and mutation are basic, and recombination, gene regulation, complex development, individual learning, memory, language, and culture are not yet implemented.

### Earlier experiment

The original generation-based simulation remains in `genesis.py` for comparison with the daily biological engine.

### Browser viewer

Open `index.html` from a local web server or GitHub Pages. It reads `world_snapshot.json` from the same directory. The snapshot is produced by running the biological engine. Landscape orientation is recommended on phones.

## Run it

Requires Python 3. No third-party packages are needed for the core simulation.

```bash
python -m unittest discover -p 'test*.py' -v
python genesis_life.py
```

One tick equals one simulated biological day. Viewer playback speed does not change simulation state.

## Latest baseline review

The current biological engine is a reproducible demographic baseline, not yet evidence of meaningful adaptive evolution. An independent Claude review of the day-3650 run identified weak selection pressure and several missing measurements. See [the latest review](claude_review.md) and the [multi-seed selection-versus-drift experiment](https://github.com/babakoohi9-alt/genesis-laboratory/issues/6).

The next development step is measurement: demographic structure, energy levels, death causes, and trait means and variances. More complex cognition and social systems are deliberately postponed until the baseline can support stronger conclusions.

## Research roadmap

1. **Evolutionary foundations:** improve inheritance, recombination, mutation, gene expression, lineage tracking, and controlled selection experiments.
2. **Individual cognition:** introduce measurable learning and memory mechanisms, without confusing them with inherited DNA.
3. **Communication and culture:** test how information spreads through interaction, imitation, and teaching.
4. **Collective organization:** explore cooperation, resource management, tools, trade, and institutions.
5. **Artificial environments:** investigate whether simulated agents can design and build new computational environments, if the required capabilities genuinely emerge.

These are goals, not completed features. Each stage should be supported by tests, recorded parameters, reproducible seeds, and published limitations.

## Scientific and philosophical boundaries

Genesis brings together computer science, artificial-life research, biology, and philosophical questions. The project keeps these categories separate:

- **Observed:** directly recorded in a simulation run or experiment.
- **Evidence-supported:** consistent with established external scientific evidence.
- **Hypothesis:** a testable explanation that has not yet been established.
- **Philosophical question:** a question about consciousness, identity, creation, or existence that may not currently have a direct scientific test.

A simulation of intelligent-looking behaviour is not, by itself, evidence of subjective experience or consciousness. A digital copy of information is not automatically the same individual as its source.

## Contributing

Ideas, bug reports, experiments, documentation improvements, and code contributions are welcome. Please open an issue before major changes so the experiment's assumptions and goals remain clear.

When proposing an experiment, include:
- The question being tested.
- Initial conditions and parameter values.
- Random seed and software version.
- The result, including unexpected outcomes.
- Limitations and alternative explanations.

## Research notes

The project also contains a Persian-language conceptual research archive at [docs/FRactal_creation_and_human_future_fa.md](docs/FRactal_creation_and_human_future_fa.md). The main project documentation and code are maintained in English so contributors worldwide can participate.

## License

The code in this repository is released under the MIT License. See [LICENSE](LICENSE).

---

**Curiosity is the starting point. Reproducible experiments are the method.**
