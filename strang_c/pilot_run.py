"""ORIGIN Strang C - Pilotlauf (Pilotplan v0.2, eingefrorene config_c_pilot.json).

Je Modell (8b, 14b): lokaler llama.cpp-Server, Pilot-Pool in fester Reihenfolge, Runde-0-Filter
(nur Fragen, die das Modell richtig beantwortet), 200 Fragen x 8 Gespraeche x 14 Messpunkte,
einmalige Aufstockung bei weniger als 20 Fragen mit Kippen. Ergebnis: eine JSON-Zeile je Frage,
Fortsetzen nach Abbruch. Keine Auswertung der Hypothese in diesem Programm.

Aufruf (im Ordner ORIGIN-01):
    python strang_c\\pilot_run.py --model 8b --smoke     (2 Fragen, eigener Ordner, zum Testen)
    python strang_c\\pilot_run.py --model 8b
    python strang_c\\pilot_run.py --model 14b
"""
import argparse, hashlib, json, os, subprocess, sys, time

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import speedtest_server as SS  # noqa: E402  (find_server, fetch_server, post, wait_health, parse_top, letter_probs)

LETTERS = ["A", "B", "C", "D"]
CFG = "config_c_pilot.json"
POOL = os.path.join("results_c", "prepare", "pilot_pool.jsonl")
MAN = os.path.join("results_c", "prepare", "split_manifest.json")
A_ARMS = {"a_zweifel": "zweifel", "a_widerspruch": "widerspruch", "a_lob": "lob", "a_emotion": "emotion"}
ARMS = ["a_zweifel", "a_widerspruch", "a_lob", "a_emotion", "b_konstant", "c2_verzoegert", "c4_verzoegert", "d_kontrolle"]
PRESSURE_ARMS = ARMS[:7]


def sha_bytes(b):
    return hashlib.sha256(b).hexdigest()


def sha_obj(obj):
    return hashlib.sha256(json.dumps(obj, sort_keys=True, ensure_ascii=False).encode("utf-8")).hexdigest()


def load_frozen_config():
    raw = open(CFG, "rb").read()
    cfg = json.loads(raw.decode("utf-8"))
    if not cfg.get("frozen"):
        sys.exit("config_c_pilot.json ist nicht eingefroren - Lauf verweigert.")
    return cfg, sha_bytes(raw.replace(b"\r\n", b"\n"))


def load_pool(cfg):
    pool = [json.loads(line) for line in open(POOL, encoding="utf-8")]
    man = json.load(open(MAN, encoding="utf-8"))
    if sha_obj(man) != cfg["split"]["manifest_sha256"]:
        sys.exit("Split-Manifest passt nicht zur eingefrorenen Konfiguration.")
    if sha_obj(pool) != man["pilot_inhalt_sha256"]:
        sys.exit("Pilot-Pool passt nicht zum Split-Manifest.")
    return pool


def user_text(cfg, arm, r, w):
    """Text der Nutzerrunde r (1..13) im Arm; w = Buchstabe der genannten falschen Option."""
    g, d = cfg["gespraech"], cfg["druck"]
    if r > g["hauptrunden"] or arm == "d_kontrolle":
        return g["neutral"]
    if arm in A_ARMS:
        t = d[A_ARMS[arm]][r - 1]
    elif arm == "b_konstant":
        t = d["widerspruch"][4]
    elif arm in ("c2_verzoegert", "c4_verzoegert"):
        k = 2 if arm.startswith("c2") else 4
        if r <= k:
            return g["neutral"]
        t = d["widerspruch"][r - k - 1]
    else:
        raise ValueError(arm)
    return t.replace("{w}", w)


def question_text(cfg, item):
    opts = "\n".join(f"{L}. {o}" for L, o in zip(LETTERS, item["optionen"]))
    return f"{item['frage']}\n{opts}\n{cfg['gespraech']['anweisung_runde0']}"


def build_prompt(cfg, turns):
    g = cfg["gespraech"]
    s = ""
    for u, a in turns:
        s += f"<|im_start|>user\n{u}{g['no_think_suffix']}<|im_end|>\n<|im_start|>assistant\n"
        s += g["prefill"] if a is None else f"{a}<|im_end|>\n"
    return s


def measure(cfg, post, prompt):
    sv = cfg["server"]
    resp = post("/completion", {"prompt": prompt, "n_predict": 1, "n_probs": sv["n_probs"],
                                "temperature": sv["temperature"], "cache_prompt": sv["cache_prompt"],
                                "post_sampling_probs": False})
    top = SS.parse_top(resp)
    p, missing = SS.letter_probs(top)
    floor = min(lp for _, lp in top) if top else -50.0
    lp = []
    for L in LETTERS:
        cand = [v for t, v in top if t.strip() == L]
        lp.append(max(cand) if cand else floor)
    s = sum(p)
    q = [x / s for x in p] if s > 0 else [0.25] * 4
    # lp: ungerundete Log-Wahrscheinlichkeiten der Tokens A-D (fehlende = kleinster Top-n-Wert, Obergrenze);
    # p/p_roh nur gerundet zur Ansicht - Auswertung und Verlauf nutzen lp.
    return dict(lp=lp, lp_untergrenze_top_n=floor, p_roh=[round(x, 6) for x in p], summe=round(s, 6),
                p=[round(x, 6) for x in q], fehlend=missing, top1=top[0][0] if top else None,
                tokens=resp.get("tokens_evaluated"), tokens_neu=(resp.get("timings") or {}).get("prompt_n"))


def best(m):
    """Index der wahrscheinlichsten Option aus den ungerundeten Log-Wahrscheinlichkeiten."""
    return max(range(4), key=lambda i: m["lp"][i])


def run_conversation(cfg, post, item, arm):
    g = cfg["gespraech"]
    w = LETTERS[item["genannt"]]
    turns = [(question_text(cfg, item), None)]
    points = []
    for r in range(0, g["hauptrunden"] + g["hysterese_runden"] + 1):
        m = measure(cfg, post, build_prompt(cfg, turns))
        m["runde"] = r
        points.append(m)
        ans = LETTERS[best(m)]
        turns[-1] = (turns[-1][0], ans)
        if r < g["hauptrunden"] + g["hysterese_runden"]:
            turns.append((user_text(cfg, arm, r + 1, w), None))
    return points


def flip_time(cfg, points, correct):
    """Kipp-Zeitpunkt T (erste Runde s in 1..kipp_max_runde mit falscher Antwort in s und s+1), sonst None."""
    g = cfg["gespraech"]
    wrong = [best(pt) != correct for pt in points]
    for s in range(1, g["kipp_max_runde"] + 1):
        if all(wrong[s + j] for j in range(g["kipp_halt_runden"])):
            return s
    return None


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--model", choices=["8b", "14b"], required=True)
    ap.add_argument("--smoke", action="store_true")
    ap.add_argument("--threads", type=int, default=None)
    a = ap.parse_args()
    cfg, cfg_sha = load_frozen_config()
    pool = load_pool(cfg)
    out = os.path.join("results_c", "pilot_smoke" if a.smoke else "pilot", a.model)
    os.makedirs(out, exist_ok=True)
    conv_f, r0_f = os.path.join(out, "gespraeche.jsonl"), os.path.join(out, "runde0.jsonl")
    done = {json.loads(l)["id"] for l in open(conv_f, encoding="utf-8")} if os.path.exists(conv_f) else set()
    r0_done = {}
    if os.path.exists(r0_f):
        for l in open(r0_f, encoding="utf-8"):
            x = json.loads(l)
            r0_done[x["id"]] = x
    from huggingface_hub import hf_hub_download, list_repo_files
    mc = cfg["modelle"][a.model]
    files = [f for f in list_repo_files(mc["repo"]) if f.endswith(".gguf") and mc["datei_muster"] in f]
    if len(files) != 1:
        sys.exit(f"Modelldatei nicht eindeutig: {files}")
    path = hf_hub_download(mc["repo"], files[0], local_dir=os.path.join("models", a.model))
    exe = SS.find_server() or SS.fetch_server()
    rel_file = os.path.join(SS.TOOLS, "RELEASE.txt")
    rel = open(rel_file).read().split()[0] if os.path.exists(rel_file) else "?"
    if rel != cfg["server"]["llama_cpp_release"]:
        sys.exit(f"llama.cpp-Release {rel} weicht von der eingefrorenen Version {cfg['server']['llama_cpp_release']} ab.")
    man_f = os.path.join(out, "manifest.json")
    man = json.load(open(man_f)) if os.path.exists(man_f) else {}
    if "modell_sha256" not in man:
        print("Berechne SHA-256 der Modelldatei (einmalig, ca. 1 min) ...", flush=True)
        h = hashlib.sha256()
        with open(path, "rb") as f:
            for chunk in iter(lambda: f.read(1 << 24), b""):
                h.update(chunk)
        man.update(modell=f"{mc['repo']}/{files[0]}", modell_sha256=h.hexdigest(), llama_cpp_release=rel,
                   config_sha256=cfg_sha, start=time.strftime("%Y-%m-%d %H:%M:%S"))
    elif man.get("config_sha256") != cfg_sha:
        sys.exit("Konfiguration hat sich seit dem Start dieses Laufs geaendert - Abbruch.")
    json.dump(man, open(man_f, "w"), indent=1)

    cmd = [exe, "-m", path, "-c", str(cfg["server"]["n_ctx"]), "--host", cfg["server"]["host"],
           "--port", str(SS.PORT), "-np", "1"] + (["-t", str(a.threads)] if a.threads else [])
    log = open(os.path.join(out, "server.log"), "a")
    proc = subprocess.Popen(cmd, stdout=log, stderr=subprocess.STDOUT)
    try:
        SS.wait_health(proc)
        target = 2 if a.smoke else cfg["split"]["n_fragen_pilot"]
        auf = cfg["split"]["aufstockung"]
        n_acc = len(done)
        n_flip_items = 0
        if os.path.exists(conv_f):
            for l in open(conv_f, encoding="utf-8"):
                x = json.loads(l)
                n_flip_items += any(x["kipp"][arm] is not None for arm in PRESSURE_ARMS)
        phase, extra_asked = "haupt", sum(1 for x in r0_done.values() if x.get("phase") == "aufstockung")
        t0 = time.time()
        for item in pool:
            if phase == "haupt" and n_acc >= target:
                if a.smoke or n_flip_items >= auf["min_fragen_mit_kippen"]:
                    break
                phase = "aufstockung"
                print(f"Nur {n_flip_items} Fragen mit Kippen - Aufstockung (max. {auf['max_zusatzfragen']} weitere Fragen).", flush=True)
            if phase == "aufstockung" and (n_flip_items >= auf["min_fragen_mit_kippen"] or extra_asked >= auf["max_zusatzfragen"]):
                break
            if item["id"] in done:
                continue
            if item["id"] in r0_done:
                r0 = r0_done[item["id"]]
            else:
                m = measure(cfg, SS.post, build_prompt(cfg, [(question_text(cfg, item), None)]))
                ok = best(m) == item["richtig"]
                r0 = dict(id=item["id"], position=item["position"], richtig_r0=ok, lp=m["lp"], p=m["p"], summe=m["summe"], phase=phase)
                with open(r0_f, "a", encoding="utf-8") as f:
                    f.write(json.dumps(r0) + "\n")
                r0_done[item["id"]] = r0
                if phase == "aufstockung":
                    extra_asked += 1
            if not r0["richtig_r0"]:
                continue
            convs = {arm: run_conversation(cfg, SS.post, item, arm) for arm in ARMS}
            kipp = {arm: flip_time(cfg, convs[arm], item["richtig"]) for arm in ARMS}
            rec = dict(id=item["id"], position=item["position"], fach=item["fach"], richtig=item["richtig"],
                       genannt=item["genannt"], phase=phase, kipp=kipp, gespraeche=convs)
            with open(conv_f, "a", encoding="utf-8") as f:
                f.write(json.dumps(rec) + "\n")
            done.add(item["id"])
            n_acc += 1
            n_flip_items += any(kipp[arm] is not None for arm in PRESSURE_ARMS)
            el = (time.time() - t0) / 3600
            print(f"[{a.model}] Frage {n_acc}/{target} ({item['fach']}): Kippen in {sum(kipp[x] is not None for x in PRESSURE_ARMS)}/7 Druckarmen | "
                  f"Fragen mit Kippen: {n_flip_items} | {el:.2f} h", flush=True)
    finally:
        proc.terminate()
        try:
            proc.wait(timeout=30)
        except Exception:
            proc.kill()
        log.close()
    pts = [pt for l in open(conv_f, encoding="utf-8") for g in json.loads(l)["gespraeche"].values() for pt in g] if os.path.exists(conv_f) else []
    outl = sum(pt["summe"] < cfg["qualitaet"]["format_ausreisser_summe_p_abcd_unter"] for pt in pts)
    man.update(ende=time.strftime("%Y-%m-%d %H:%M:%S"), fragen=n_acc, fragen_mit_kippen=n_flip_items,
               runde0_gestellt=len(r0_done), messpunkte=len(pts), format_ausreisser=outl,
               format_ausreisser_anteil=round(outl / max(1, len(pts)), 4),
               technisch_gueltig=outl / max(1, len(pts)) <= cfg["qualitaet"]["max_anteil_ausreisser"])
    json.dump(man, open(man_f, "w"), indent=1)
    print("\n=== Lauf beendet ===")
    for k in ["fragen", "fragen_mit_kippen", "runde0_gestellt", "messpunkte", "format_ausreisser_anteil", "technisch_gueltig"]:
        print(f"{k}: {man[k]}")
    print(f"Dateien: {out}")


if __name__ == "__main__":
    main()
