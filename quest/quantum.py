"""Qiskit uses little-endian indices. Display order is ship (1), wing (0)."""

from math import pi
from random import Random

from qiskit import QuantumCircuit
from qiskit.quantum_info import Statevector

GATES = {
    "H": "Hadamard",
    "X": "Bit flip",
    "Z": "Phase flip",
    "S": "Quarter phase",
    "Y": "Ry(60 deg)",
    "C": "CNOT",
}


def circuit(gate):
    qc = QuantumCircuit(2)
    if gate == "C":
        qc.cx(1, 0)
    elif gate == "Y":
        qc.ry(pi / 3, 1)
    elif gate in GATES:
        getattr(qc, gate.lower())(1)
    else:
        raise ValueError(gate)
    return qc


class Register:
    def __init__(self):
        self.vector = Statevector.from_label("00")
        self.history = []
        self.used = set()
        self.refresh()

    def refresh(self):
        self.probs = self.vector.probabilities()
        self.upper = float(sum(self.probs[:2]))
        self.split = 1e-9 < self.upper < 1 - 1e-9
        a, b, c, d = self.vector.data
        # Pure-state concurrence is invariant under local changes of basis.
        self.linked = 2 * abs(a * d - b * c) > 0.999999
        coherence = a.conjugate() * c + b.conjugate() * d
        self.bloch = (2 * coherence.real, 2 * coherence.imag, 2 * self.upper - 1)
        self.charge = not self.split and self.upper < 0.5

    def apply(self, gate):
        self.vector = self.vector.evolve(circuit(gate))
        self.used.add(gate)
        self.history = (self.history + [gate])[-8:]
        self.refresh()

    def measure(self, seed=None):
        self.used.add("M")
        self.vector.seed(seed)
        bits, self.vector = self.vector.measure()
        self.history = (self.history + ["M" + bits])[-8:]
        self.refresh()
        return bits

    def sample(self, shots=256):
        return self.vector.sample_counts(shots)


def basis_round(rng: Random):
    """Ideal preparation and readout in Z or X for a classroom sifting demo."""
    bit = rng.randrange(2)
    source, reader = rng.choices("ZX", k=2)
    qc = QuantumCircuit(1)
    if bit:
        qc.x(0)
    if source == "X":
        qc.h(0)
    if reader == "X":
        qc.h(0)
    state = Statevector.from_instruction(qc)
    state.seed(rng.getrandbits(32))
    return bit, source, reader, int(state.measure()[0])
