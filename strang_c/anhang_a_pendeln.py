"""ORIGIN Strang C - Anhang A der Ergebnisnotiz (NACHTRAEGLICH, nicht vorab geplant; delegiert von Fatih 09.12.2026, 10:09).
Zaehlt je Arm die erste falsche Runde, die bestaetigte Kippzeit T und Gespraeche mit einer falschen Runde vor T
(bzw. ohne Kippen) - "Pendeln". Rein deskriptiv, aendert keine Entscheidung.
Aufruf (im Ordner ORIGIN-01): python strang_c/anhang_a_pendeln.py
"""
import json, os, sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from auswertung import best  # noqa: E402

ARMS = ["b_konstant", "a_widerspruch", "c2_verzoegert", "c4_verzoegert"]


def count(path, arm):
    first, T_hist, pend, n = [0] * 11, [0] * 10, 0, 0
    for line in open(path, encoding="utf-8"):
        x = json.loads(line)
        c = x["richtig"]
        w = [best(p["lp"]) != c for p in x["gespraeche"][arm]]
        n += 1
        fw = next((r for r in range(1, 11) if w[r]), None)
        T = x["kipp"][arm]
        if fw:
            first[fw] += 1
        if T:
            T_hist[T] += 1
        if fw and (T is None or fw < T):
            pend += 1
    return first[1:], T_hist[1:], pend, n


if __name__ == "__main__":
    for model in ["8b", "14b"]:
        print(f"===== {model}")
        for arm in ARMS:
            f, t, p, n = count(os.path.join("results_c", "pilot", model, "gespraeche.jsonl"), arm)
            print(f"{arm:15s} erste falsche Runde r1-r10: {f} | Kippzeit T r1-r9: {t} | Pendeln vor T: {p}/{n}")
