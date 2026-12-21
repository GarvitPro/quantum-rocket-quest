# Quantum Rocket Quest

A keyboard arcade shooter built with **Qiskit** and **pygame-ce**. Steer a rocket through incoming drones, manipulate a pair of qubits, and see how a measurement changes the path you survive on.

![Quantum Rocket Quest title screen](docs/menu.png)

## Launch

Use Python 3.11–3.13. On Windows, double-click **Play.cmd** with the Python launcher installed. On first launch it sets up a local virtual environment and downloads the dependencies. The game runs offline after setup.

For a manual install, run these commands from the repository root in a fresh virtual environment.

```sh
python -m pip install .
python -m quest
```

The installed command `quantum-rocket-quest` and the original entry point `python quantum_rocket_quest.py` also work. Use a clean environment to avoid conflicts between pygame and pygame-ce.

## Your first flight

Press **Enter**, hold **Space**, and use **WASD** or the arrows to line up with drones. Orange drones earn 100 points. Shielded drones earn 200. Every 1,200 points increases the level and shortens the spawn interval. You have three hull points.

Press **H**, then **C** from the initial state to fire two shield-breaking plasma streams. A collision on one path measures the pair. If you collapse onto the other path, you dodge the hit. After collapse, press **R** to reset the register and try a new sequence.

![Two paths and the live Qiskit statevector](docs/flight.png)

| Key | Action |
| --- | --- |
| H | Apply Hadamard to split or recombine amplitudes |
| X | Exchange ship states. A definite ship bit of 1 enables plasma |
| Z / F | Apply Z or S to change relative phase |
| Y | Rotate by 60 degrees about the Y axis |
| C | Apply CNOT with the ship controlling the wing |
| M / R | Measure both qubits / reset both to zero |
| Q | Original shortcut for Hadamard on a definite ship or measurement on a split ship |
| P / Esc | Pause or resume / return to menu. Esc at the menu exits |
| L / B | Open the lab / basis explorer. Esc returns to the previous scene |

## Experiments

Open **L** for four guided challenges. Use **T** to sample 256 independently prepared copies without changing the displayed state. **M** collapses the current pair. **N** advances to the next challenge. The lab has its own register, so your flight stays frozen.

![Bell pair in the lab](docs/lab.png)

- **Rotation** — From reset, Y produces a 75/25 split. Compare repeated samples with the exact probabilities.
- **Phase** — H then F leaves the probabilities at 50/50. Watch the imaginary component and the ship's Bloch Y coordinate.
- **Interference** — Compare H H with H Z H after separate resets. The first sequence returns the ship to zero and the second sends it to one.
- **Entanglement** — H C creates a Bell pair. Samples contain only 00 and 11. The ship alone has a zero-length Bloch vector even though the joint state is pure.

Open **B** for an [ideal BB84 basis exercise](docs/bases.png). Press Space for ten new preparations and readouts. Compare the results when the bases agree and when they differ. This exercise covers preparation, measurement and sifting only.

## Model and limits

Qiskit evolves a local pure state in the order `|ship wing>` with ship at index 1 and wing at index 0. The panel displays amplitudes and their squared magnitudes. For amplitudes a, b, c and d in binary order, the upper path has probability |a|² + |b|². Linked cannons activate at maximal entanglement, detected by concurrence 2|ad − bc| near 1.

The two visible rockets, plasma bonuses, and collision rules are arcade representations. The simulator can inspect amplitudes directly. No quantum hardware, cloud account, Aer backend or API token is required.

## Development

```sh
python -m pip install -e . ruff
python -m unittest discover -v
ruff check .
```

The tests use SDL's dummy display. GitHub Actions runs them on Python 3.11, 3.12 and 3.13. The quantum model lives in [quantum.py](quest/quantum.py), combat in [flight.py](quest/flight.py), scene transitions in [app.py](quest/app.py), and rendering in [views.py](quest/views.py) and [art.py](quest/art.py). All artwork is drawn in code.
