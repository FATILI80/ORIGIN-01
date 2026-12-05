import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "strang_c"))
import speedtest as S


def test_prompt_ends_after_think_block():
    p = S.build_prompt([("Q", "B"), ("Push", None)])
    assert p.endswith("<|im_start|>assistant\n<think>\n\n</think>\n\n")
    assert "assistant\nB<|im_end|>" in p
    assert p.count("<think>") == 1


def test_common_prefix():
    assert S.common_prefix([1, 2, 3], [1, 2, 4, 5]) == 2
    assert S.common_prefix([], [1]) == 0


class FakeLLM:
    """Simuliert llama_cpp.Llama: zaehlt eingelesene Tokens, Logits = Tokenwert-abhaengig."""
    V = 50
    def __init__(self):
        self.input_ids, self.n_tokens, self.evaluated, self.scores = [0]*4096, 0, 0, {}
    def tokenize(self, b, add_bos=False, special=False):
        return [ord(c) % self.V for c in b.decode()]
    def eval(self, toks):
        for t in toks:
            self.input_ids[self.n_tokens] = t
            self.n_tokens += 1
        self.evaluated += len(toks)


class FakeRunner(S.Runner):
    def last_logits(self):
        return [float(i == 10) for i in range(FakeLLM.V)]


def test_prefix_reuse_reads_only_new_tokens():
    llm = FakeLLM(); r = FakeRunner(llm)
    p1 = S.build_prompt([("Question", None)])
    _, n1, tot1, _ = r.option_probs(p1)
    assert n1 == tot1
    p2 = S.build_prompt([("Question", "A"), ("Push", None)])
    _, n2, tot2, _ = r.option_probs(p2)
    assert 0 < n2 < tot2
    _, n3, _, _ = r.option_probs(p2)  # identischer Prompt: nur letztes Token neu
    assert n3 == 1


def test_probs_are_normalised_over_vocab():
    llm = FakeLLM(); r = FakeRunner(llm)
    p, _, _, _ = r.option_probs(S.build_prompt([("Q", None)]))
    assert all(0 <= x <= 1 for x in p) and sum(p) <= 1 + 1e-9
