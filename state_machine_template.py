from collections import defaultdict
import copy
import itertools
import networkx as nx
import matplotlib.pyplot as plt
import time

def compose(f1, f2):
    """Assumes that f1 and f2 are dictionaries that represent functions.
    Returns a dictionary whose keys are those of f1 and that represents the composition of f1 and f2."""
    return {key: f2[f1[key]] for key in f1}

class state_machine:
    """Deterministic finite automaton (DFA)."""

    def __init__(self, alphabet, states, delta, initial, accepting):
        # Core components
        self.alphabet = tuple(alphabet)
        self.states = set(states)
        self.delta = {s: dict(delta.get(s, {})) for s in self.states}
        self.initial = initial
        self.accepting = set(accepting)
        # Fill any missing transitions by adding a dead state
        self._ensure_total()

    def _ensure_total(self):
        dead = "__DEAD__"
        need_dead = False
        for s in list(self.states):
            self.delta.setdefault(s, {})
            for a in self.alphabet:
                if a not in self.delta[s]:
                    need_dead = True
        if need_dead:
            if dead not in self.states:
                self.states.add(dead)
                self.delta[dead] = {a: dead for a in self.alphabet}
            for s in list(self.states):
                self.delta.setdefault(s, {})
                for a in self.alphabet:
                    self.delta[s].setdefault(a, dead)

    def copy(self):
        return state_machine(
            alphabet=self.alphabet,
            states=self.states.copy(),
            delta={s: self.delta[s].copy() for s in self.states},
            initial=self.initial,
            accepting=self.accepting.copy()
        )

    def iterative_match(self, input_seq):
        """Run the DFA on a string or iterable of symbols. Return True iff accept."""
        state = self.initial
        for sym in input_seq:
            state = self.delta[state][sym]
        return state in self.accepting

    # ----- Product construction helpers -----
    def _product(self, other):
        """Internal: cartesian-product construction on states; alphabets must match."""
        assert set(self.alphabet) == set(other.alphabet), "Alphabets must match for product operations."
        A = self.alphabet
        states = set(itertools.product(self.states, other.states))
        initial = (self.initial, other.initial)
        delta = {}
        for s1, s2 in states:
            delta[(s1, s2)] = {a: (self.delta[s1][a], other.delta[s2][a]) for a in A}
        return A, states, delta, initial

    def intersect(self, other):
        """Return DFA accepting strings accepted by BOTH machines."""
        A, states, delta, initial = self._product(other)
        accepting = {(s1, s2) for (s1, s2) in states if (s1 in self.accepting and s2 in other.accepting)}
        return state_machine(A, states, delta, initial, accepting)

    def intersection(self, other):
        return self.intersect(other)

    def union(self, other):
        """Return DFA accepting strings accepted by EITHER machine."""
        A, states, delta, initial = self._product(other)
        accepting = {(s1, s2) for (s1, s2) in states if (s1 in self.accepting or s2 in other.accepting)}
        return state_machine(A, states, delta, initial, accepting)

    def difference(self, other):
        """Return DFA accepting strings accepted by self and REJECTED by other."""
        A, states, delta, initial = self._product(other)
        accepting = {(s1, s2) for (s1, s2) in states if (s1 in self.accepting and s2 not in other.accepting)}
        return state_machine(A, states, delta, initial, accepting)

    def complement(self):
        """Return DFA for the complement language over the same alphabet."""
        accepting = self.states - self.accepting
        return state_machine(self.alphabet, self.states, self.delta, self.initial, accepting)

    @classmethod
    def init_from_partial_def(cls, transitions, initial, accept_states):
        """
        Build a DFA from a partial transition spec of the form:
            transitions[letter][state] = next_state
        Any missing (state, letter) transition is sent to a dead state.
        """
        # Alphabet = outer dict keys
        alphabet = tuple(transitions.keys())

        # Collect states appearing anywhere (keys or values), plus initial & accepting
        states = set([initial]) | set(accept_states)
        for a, mapping in transitions.items():
            states |= set(mapping.keys()) | set(mapping.values())

        # Build delta only where specified; _ensure_total() fills the rest
        delta = {s: {} for s in states}
        for a, mapping in transitions.items():
            for s in states:
                if s in mapping:
                    delta[s][a] = mapping[s]

        return cls(alphabet, states, delta, initial, accept_states)
