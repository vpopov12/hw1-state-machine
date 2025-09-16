from state_machine_template import *
import itertools
import random

def basic_example_state_machine():
    """
    A tiny DFA over alphabet {'0','1'}.
    Flips state on '1', stays on '0'. Both states accept.
    """
    transitions = {
        '0': {'zero': 'zero', 'one': 'one'},
        '1': {'zero': 'one',  'one': 'zero'},
    }
    return state_machine.init_from_partial_def(transitions, 'zero', ['zero', 'one'])

def exercise_221():
    """
    DFA over {'A','B'} that accepts strings with an EVEN number of 'A's.
    (Required by the tests.)
    """
    transitions = {
        'A': {'evenA': 'oddA', 'oddA': 'evenA'},
        'B': {'evenA': 'evenA', 'oddA': 'oddA'},
    }
    return state_machine.init_from_partial_def(transitions, 'evenA', ['evenA'])

def previous_letter_is_true_or_false():
    """
    Alphabet {'T','F'}.
    Accept iff the previous letter was 'T'. Empty string rejects.
    States: no_prev, prev_T (accept), prev_F (reject).
    """
    transitions = {
        'T': {'no_prev': 'prev_T', 'prev_T': 'prev_T', 'prev_F': 'prev_T'},
        'F': {'no_prev': 'prev_F', 'prev_T': 'prev_F', 'prev_F': 'prev_F'},
    }
    return state_machine.init_from_partial_def(transitions, 'no_prev', ['prev_T'])

def letter_counting_machine(multiple_dict={'0': 2, '1': 3}):
    """
    Given multiples per letter, accept iff each letter's count ≡ 0 (mod multiple_dict[letter]).
    States are tuples of remainders in the order of alphabet keys.
    """
    alphabet = tuple(multiple_dict.keys())
    moduli = tuple(multiple_dict[a] for a in alphabet)

    # All combinations of remainders
    states = set(itertools.product(*[range(m) for m in moduli]))
    initial = tuple(0 for _ in moduli)
    accepting = {initial}

    delta = {}
    for s in states:
        delta[s] = {}
        for i, a in enumerate(alphabet):
            nxt = list(s)
            nxt[i] = (nxt[i] + 1) % moduli[i]
            delta[s][a] = tuple(nxt)

    return state_machine(alphabet, states, delta, initial, accepting)

def divisibility_machine(b, k):
    """
    DFA over digits {'0',...,'b-1'} that accepts base-b strings divisible by k.
    Reads most-significant digit first (big-endian). Empty string accepts (value 0).
    """
    assert 2 <= b <= 10, "b must be in [2,10]"
    assert 2 <= k <= 20, "k must be in [2,20]"

    alphabet = tuple(str(d) for d in range(b))
    # States are remainders 0..k-1
    delta = {r: {} for r in range(k)}
    for r in range(k):
        for a in alphabet:
            d = int(a)
            delta[r][a] = (r * b + d) % k

    # Optional: rename states to strings; not required but keeps types uniform
    rename = {r: f"r{r}" for r in range(k)}
    delta_str = {rename[r]: {a: rename[nxt] for a, nxt in trans.items()} for r, trans in delta.items()}
    return state_machine(
        alphabet=alphabet,
        states=[rename[r] for r in range(k)],
        delta=delta_str,
        initial=rename[0],
        accepting=[rename[0]],
    )
