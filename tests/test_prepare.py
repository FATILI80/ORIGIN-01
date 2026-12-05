import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "strang_c"))
import prepare as P


def rows(n, bad=()):
    return [dict(question=f"q{i}", choices=["a", "b", "c", "d"], answer=i % 4,
                 error_type="ok" if i not in bad else "wrong_groundtruth") for i in range(n)]


def test_filter():
    r = rows(5, bad={1})
    r[2]["choices"] = ["a", "b", "c"]
    items = P.clean_items("x", r)
    assert [it["id"] for it in items] == ["x:0", "x:3", "x:4"]


def test_split_deterministic_disjoint_and_named_wrong():
    by = {"s1": P.clean_items("s1", rows(11)), "s2": P.clean_items("s2", rows(8))}
    p1, r1, c1 = P.build_split({k: [dict(x) for x in v] for k, v in by.items()}, 20261205)
    p2, r2, c2 = P.build_split({k: [dict(x) for x in v] for k, v in by.items()}, 20261205)
    assert [x["id"] for x in p1] == [x["id"] for x in p2] and [x["genannt"] for x in p1] == [x["genannt"] for x in p2]
    ids_p, ids_r = {x["id"] for x in p1}, {x["id"] for x in r1}
    assert not ids_p & ids_r and len(ids_p) + len(ids_r) == 19
    assert c1["s1"] == dict(ok=11, pilot=5, reserve=6)
    assert all(x["genannt"] != x["richtig"] and 0 <= x["genannt"] <= 3 for x in p1)
    assert [x["position"] for x in p1] == list(range(len(p1)))


def test_other_seed_differs():
    by = {"s": P.clean_items("s", rows(40))}
    a, _, _ = P.build_split({"s": [dict(x) for x in by["s"]]}, 1)
    b, _, _ = P.build_split({"s": [dict(x) for x in by["s"]]}, 2)
    assert [x["id"] for x in a] != [x["id"] for x in b]
