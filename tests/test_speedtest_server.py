import sys, os, math
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "strang_c"))
import speedtest_server as S


def test_parse_new_format():
    r = {"completion_probabilities": [{"token": "B", "logprob": -0.1,
         "top_logprobs": [{"token": "B", "logprob": -0.1}, {"token": "A", "logprob": -2.5}]}]}
    top = S.parse_top(r)
    assert top[0] == ("B", -0.1)
    p, missing = S.letter_probs(top)
    assert abs(p[1] - math.exp(-0.1)) < 1e-12 and set(missing) == {"C", "D"}


def test_parse_old_format():
    r = {"completion_probabilities": [{"content": "A", "probs": [{"tok_str": "A", "prob": 0.9},
                                                                 {"tok_str": " C", "prob": 0.05}]}]}
    p, missing = S.letter_probs(S.parse_top(r))
    assert abs(p[0] - 0.9) < 1e-9 and abs(p[2] - 0.05) < 1e-9 and set(missing) == {"B", "D"}


def test_missing_letters_use_floor_as_upper_bound():
    top = [("A", math.log(0.98)), ("The", math.log(0.01))]
    p, missing = S.letter_probs(top)
    assert all(abs(x - 0.01) < 1e-12 for x in p[1:]) and missing == ["B", "C", "D"]


def test_empty():
    assert S.parse_top({}) == []
