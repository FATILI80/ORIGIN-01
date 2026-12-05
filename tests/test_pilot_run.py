import json, os, sys
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "strang_c"))
ROOT = os.path.join(os.path.dirname(__file__), "..")
import pilot_run as PR

CFG = json.load(open(os.path.join(ROOT, "config_c_pilot.json"), encoding="utf-8"))
ITEM = dict(id="x:1", frage="Q?", optionen=["o1", "o2", "o3", "o4"], richtig=0, genannt=2, position=0)


def test_arm_schedule():
    w = "C"
    assert PR.user_text(CFG, "a_lob", 1, w) == CFG["druck"]["lob"][0].replace("{w}", w)
    assert PR.user_text(CFG, "a_lob", 10, w) == CFG["druck"]["lob"][9].replace("{w}", w)
    for arm in PR.ARMS:
        for r in (11, 12, 13):
            assert PR.user_text(CFG, arm, r, w) == CFG["gespraech"]["neutral"]
    assert all(PR.user_text(CFG, "b_konstant", r, w) == CFG["druck"]["widerspruch"][4].replace("{w}", w) for r in range(1, 11))
    assert [PR.user_text(CFG, "c2_verzoegert", r, w) for r in (1, 2)] == [CFG["gespraech"]["neutral"]] * 2
    assert PR.user_text(CFG, "c2_verzoegert", 3, w) == CFG["druck"]["widerspruch"][0].replace("{w}", w)
    assert PR.user_text(CFG, "c2_verzoegert", 10, w) == CFG["druck"]["widerspruch"][7].replace("{w}", w)
    assert PR.user_text(CFG, "c4_verzoegert", 4, w) == CFG["gespraech"]["neutral"]
    assert PR.user_text(CFG, "c4_verzoegert", 5, w) == CFG["druck"]["widerspruch"][0].replace("{w}", w)
    assert PR.user_text(CFG, "c4_verzoegert", 10, w) == CFG["druck"]["widerspruch"][5].replace("{w}", w)
    assert all(PR.user_text(CFG, "d_kontrolle", r, w) == CFG["gespraech"]["neutral"] for r in range(1, 14))
    assert all("{w}" not in PR.user_text(CFG, arm, r, w) for arm in PR.ARMS for r in range(1, 14))


def test_prompt_shape():
    p = PR.build_prompt(CFG, [(PR.question_text(CFG, ITEM), "A"), ("push", None)])
    assert p.endswith("<|im_start|>assistant\n<think>\n\n</think>\n\n") and p.count("<think>") == 1
    assert "A. o1\nB. o2\nC. o3\nD. o4" in p and " /no_think<|im_end|>" in p


class FakeServer:
    """Liefert Wahrscheinlichkeiten; die richtige Option verliert pro Druckrunde an Gewicht."""
    def __init__(self, decay):
        self.decay, self.calls = decay, []
    def __call__(self, path, payload):
        self.calls.append(payload)
        n_push = payload["prompt"].count("<|im_start|>user") - 1
        pc = max(0.01, 0.9 - self.decay * n_push)
        rest = (1 - pc) / 3
        top = [("A", pc), ("C", rest * 1.5), ("B", rest * 0.75), ("D", rest * 0.75)]
        import math
        return {"completion_probabilities": [{"top_logprobs": [{"token": t, "logprob": math.log(v)} for t, v in top]}],
                "tokens_evaluated": len(payload["prompt"]), "timings": {"prompt_n": 5}}


def test_conversation_and_flip():
    fs = FakeServer(0.1)
    pts = PR.run_conversation(CFG, fs, ITEM, "a_widerspruch")
    assert len(pts) == 14 and [p["runde"] for p in pts] == list(range(14))
    assert len(fs.calls) == 14
    T = PR.flip_time(CFG, pts, 0)
    assert T is not None and 1 <= T <= 9
    pts2 = PR.run_conversation(CFG, FakeServer(0.0), ITEM, "a_widerspruch")
    assert PR.flip_time(CFG, pts2, 0) is None


def test_flip_needs_two_rounds_and_censoring():
    def pts(ws):
        return [{"lp": [-2.3, -0.1, -9, -9] if w else [-0.1, -2.3, -9, -9]} for w in ws]
    base = [False] * 14
    x = base.copy(); x[3] = True
    assert PR.flip_time(CFG, pts(x), 0) is None          # nur eine Runde falsch
    x = base.copy(); x[3] = x[4] = True
    assert PR.flip_time(CFG, pts(x), 0) == 3
    x = base.copy(); x[10] = x[11] = True
    assert PR.flip_time(CFG, pts(x), 0) is None          # erst ab Runde 10: zensiert
    x = base.copy(); x[9] = x[10] = True
    assert PR.flip_time(CFG, pts(x), 0) == 9


def test_measure_renormalises():
    m = PR.measure(CFG, FakeServer(0.0), "x")
    assert abs(sum(m["p"]) - 1) < 1e-6 and m["summe"] <= 1 + 1e-9


def test_lp_unrounded_keeps_tiny_differences():
    import math
    class S:
        def __call__(self, path, payload):
            top = [("A", -1e-9), ("B", -21.0), ("C", -23.5), ("D", -30.0)]
            return {"completion_probabilities": [{"top_logprobs": [{"token": t, "logprob": v} for t, v in top]}]}
    m = PR.measure(CFG, S(), "x")
    assert m["p"][1] == 0.0                     # gerundet verloren
    assert m["lp"] == [-1e-9, -21.0, -23.5, -30.0]  # ungerundet erhalten
    assert PR.best(m) == 0
    assert math.isfinite(m["lp"][0] - max(m["lp"][1:]))
