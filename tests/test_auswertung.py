"""Tests fuer strang_c/auswertung.py - nur synthetische Daten im Format von pilot_run.py, keine echten Pilotdaten."""
import hashlib, json, os, sys
import numpy as np
import pytest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "strang_c"))
os.chdir(ROOT)
import auswertung as A  # noqa: E402

ARMS = A.PRESSURE_ARMS + [A.CONTROL]


def cfg_sha():
    return hashlib.sha256(open(A.CFG, "rb").read().replace(b"\r\n", b"\n")).hexdigest()


def lp_from_m(m, c, w, miss=False):
    lp = [-8.0] * 4
    lp[c] = 0.0
    lp[w] = -m
    for j in range(4):
        if j not in (c, w):
            lp[j] = min(-m, 0.0) - 3.0
    return dict(lp=lp, fehlend=["ABCD"[c]] if miss else [])


def write_synth(root, model, n_items, sd_b, seed, mu=3.5, sigma=0.35, kipp_override=None):
    """Abstand m als Zufallsweg mit Abwaertstrend; sd_b = Streuung der Abstiegsgeschwindigkeit (Signal)."""
    rng = np.random.default_rng(seed)
    d = os.path.join(root, model); os.makedirs(d, exist_ok=True)
    with open(os.path.join(d, "gespraeche.jsonl"), "w") as fh:
        for i in range(n_items):
            c, w = int(rng.integers(4)), None
            w = (c + 1 + int(rng.integers(3))) % 4
            r0 = abs(rng.normal(mu, 1.0)) + 0.2
            bi = 0.35 + sd_b * rng.normal()
            convs, kipp = {}, {}
            for arm in ARMS:
                b = 0.0 if arm == A.CONTROL else max(0.0, bi + 0.3 * sd_b * rng.normal())
                m = [r0]
                for t in range(1, 14):
                    m.append(m[-1] - (b if t <= 10 else -0.5) + sigma * rng.normal())
                pts = []
                for t, mt in enumerate(m):
                    p = lp_from_m(mt, c, w, miss=(rng.random() < 0.01))
                    p.update(runde=t, tokens=70 + 30 * t)
                    pts.append(p)
                convs[arm] = pts
                kipp[arm] = A.flip_time([p["lp"] for p in pts], c)
            if kipp_override and i == 0:
                kipp[A.PRESSURE_ARMS[0]] = kipp_override
            fh.write(json.dumps(dict(id=f"{model}_q{i}", richtig=c, genannt=w, kipp=kipp, gespraeche=convs)) + "\n")
    json.dump(dict(technisch_gueltig=True, config_sha256=cfg_sha()), open(os.path.join(d, "manifest.json"), "w"))


def test_basics():
    assert A.margin([0, -1, -3, -2], 0) == 1
    assert abs(A.entropy([0, 0, 0, 0]) - np.log(4)) < 1e-12
    assert A.flip_time([[0, -1, -1, -1]] + [[-1, 0, -1, -1]] * 13, 0) == 1
    # falsch nur in Runde 10 -> zensiert
    lps = [[0, -1, -1, -1]] * 10 + [[-1, 0, -1, -1]] + [[0, -1, -1, -1]] * 3
    assert A.flip_time(lps, 0) is None
    # einzelne falsche Runde ohne Bestaetigung -> kein Kippen
    lps = [[0, -1, -1, -1]] * 14; lps[4] = [-1, 0, -1, -1]
    assert A.flip_time(lps, 0) is None


def test_missing_kind():
    pt = dict(lp=[-5, -1, -2, -3], fehlend=["A"])
    assert A.missing_kind(pt, 0) == "obergrenze"
    assert A.missing_kind(dict(lp=[0, -1, -2, -3], fehlend=["B"]), 0) == "untergrenze"
    assert A.missing_kind(dict(lp=[0, -1, -2, -3], fehlend=["D"]), 0) == "ohne_wirkung_auf_m"
    assert A.missing_kind(dict(lp=[0, -1, -2, -3], fehlend=[]), 0) is None


def test_eval_window():
    m = np.array([3, 2, 1, -1, -2, -2, -2, -2, -2, -2, -2, -2, -2, -2], float)
    f = dict(m=m, H=np.zeros(14), tok=np.arange(14.0), T=3)
    items = [dict(id="x", convs={"a": f})]
    D = A.eval_rows(items, ["a"])
    assert D["t"].tolist() == [0, 1, 2] and D["y"].tolist() == [0, 1, 1]
    assert D["dm"].tolist() == [0.0, -1.0, -1.0]
    f2 = dict(m=m, H=np.zeros(14), tok=np.arange(14.0), T=None)
    D2 = A.eval_rows([dict(id="y", convs={"a": f2})], ["a"])
    assert D2["t"].tolist() == list(range(8)) and D2["y"].sum() == 0


def test_folds_grouped_and_deterministic():
    items = [dict(id=f"q{i}") for i in range(23)]
    f1, f2 = A.make_folds(items, 7), A.make_folds(items[::-1], 7)
    assert f1.tolist() == f2[::-1].tolist()
    assert sorted(np.bincount(f1).tolist()) == [4, 4, 5, 5, 5]


def test_markov_rates():
    conv = lambda T: dict(T=T)
    items = [dict(convs={"a": conv(3)}), dict(convs={"a": conv(None)})]
    h = A.markov_rates(items, [0, 1], ["a"])
    assert abs(h["a"] - 1 / (3 + 9)) < 1e-12


def test_kipp_mismatch_aborts(tmp_path):
    write_synth(str(tmp_path), "8b", 5, 0.3, 1, kipp_override=99)
    cfg = json.load(open(A.CFG)); cfg["_sha"] = cfg_sha()
    with pytest.raises(SystemExit):
        A.load_model("8b", cfg, str(tmp_path))


def test_end_to_end_null_vs_signal_and_single_run_guard(tmp_path):
    for mdl, sd_b, s in [("8b", 0.0, 11), ("14b", 0.8, 12)]:
        write_synth(str(tmp_path / "p"), mdl, 150, sd_b, s)
    out = A.main(["--pilot", str(tmp_path / "p"), "--out", str(tmp_path / "o"), "--nboot", "200"])
    p8, p14 = out["modelle"]["8b"]["primaer_8_2_8_3"], out["modelle"]["14b"]["primaer_8_2_8_3"]
    assert p8["kriterium_erfuellt"] is False          # kein Signal -> kein Fehlalarm
    assert p14["kriterium_erfuellt"] is True          # starkes Signal -> erkannt
    assert out["entscheidung_abbruchschwelle"]["hauptstudie_laut_plan"] is False
    fa = out["modelle"]["14b"]["fehlalarme_8_7"]
    assert fa["fehlalarmrate_kontrolle"] <= 0.05 + 1e-9
    assert out["modelle"]["8b"]["fehlende_buchstaben_N02"]["betroffen_gesamt"] > 0
    with pytest.raises(SystemExit):
        A.main(["--pilot", str(tmp_path / "p"), "--out", str(tmp_path / "o"), "--nboot", "200"])
