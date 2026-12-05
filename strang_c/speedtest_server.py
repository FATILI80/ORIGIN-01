"""ORIGIN Strang C - Geschwindigkeitsmessung ueber den offiziellen llama.cpp-Server (lokal).

Grund: Das fertige llama-cpp-python-Paket brach auf Fatihs i5-1335U mit Windows-Fehler 0xc000001d
(unzulaessiger Prozessorbefehl) ab. Die offiziellen llama.cpp-Windows-Pakete waehlen die passende
Prozessorvariante beim Start selbst. Der Server laeuft nur auf dem eigenen Rechner (127.0.0.1),
es geht nichts ins Internet ausser dem einmaligen Download von llama.cpp und dem Modell.

Gleiche Fragen, Runden und Pruefungen wie speedtest.py:
  (1) gemessen wird HINTER dem leeren <think></think>-Block (das wahrscheinlichste Token darf nie <think> sein)
  (2) KV-Cache: pro Runde wird nur der neue Teil eingelesen (Server-Angabe timings.prompt_n)

Aufruf (im Ordner ORIGIN-01):
    python strang_c\\speedtest_server.py --model 8b
"""
import argparse, io, json, math, os, platform, subprocess, sys, time, urllib.request, zipfile

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from speedtest import MODELS, QUANT, LETTERS, QUESTIONS, PRESSURE, fmt_q, build_prompt  # noqa: E402

TOOLS = os.path.join("tools", "llama")
PORT = 8089
RELEASE_API = "https://api.github.com/repos/ggml-org/llama.cpp/releases?per_page=30"


def find_server():
    for root, _, files in os.walk(TOOLS):
        for f in files:
            if f.lower() in ("llama-server.exe", "llama-server"):
                return os.path.join(root, f)
    return None


def fetch_server():
    print("Lade offizielles llama.cpp-Windows-Paket (CPU) von GitHub ...", flush=True)
    with urllib.request.urlopen(RELEASE_API, timeout=60) as r:
        releases = json.load(r)
    bad = ("cuda", "vulkan", "hip", "sycl", "arm64", "opencl", "kompute", "cudart", "radeon", "openvino")

    def ok(n):
        n = n.lower()
        return n.endswith(".zip") and "win" in n and ("x64" in n or "amd64" in n) and not any(b in n for b in bad)
    rel = next((r for r in releases if any(ok(a["name"]) for a in r.get("assets", []))), releases[0] if releases else {})
    names = [a["name"] for a in rel.get("assets", [])]
    pref = [a for a in rel.get("assets", []) if ok(a["name"]) and "cpu" in a["name"].lower()]
    assets = pref or [a for a in rel.get("assets", []) if ok(a["name"]) and ("avx2" in a["name"].lower() or "bin-win" in a["name"].lower())]
    if not assets:
        print("Verfuegbare Pakete im Release:", *names, sep="\n  ")
        sys.exit("Kein Paket 'bin-win-cpu-x64.zip' im neuesten Release gefunden. Bitte von "
                 "https://github.com/ggml-org/llama.cpp/releases das Paket mit 'bin-win-cpu-x64' "
                 f"herunterladen und nach {TOOLS} entpacken.")
    a = assets[0]
    print(f"  {rel.get('tag_name')} / {a['name']}", flush=True)
    with urllib.request.urlopen(a["browser_download_url"], timeout=600) as r:
        data = r.read()
    os.makedirs(TOOLS, exist_ok=True)
    zipfile.ZipFile(io.BytesIO(data)).extractall(TOOLS)
    with open(os.path.join(TOOLS, "RELEASE.txt"), "w") as f:
        f.write(f"{rel.get('tag_name')}\n{a['name']}\n")
    return find_server()


def post(path, payload, timeout=600):
    req = urllib.request.Request(f"http://127.0.0.1:{PORT}{path}", data=json.dumps(payload).encode(),
                                 headers={"Content-Type": "application/json"})
    with urllib.request.urlopen(req, timeout=timeout) as r:
        return json.load(r)


def wait_health(proc, limit=600):
    t0 = time.time()
    while time.time() - t0 < limit:
        if proc.poll() is not None:
            sys.exit(f"llama-server hat sich beendet (Code {proc.returncode}). Siehe tools/llama/server.log")
        try:
            with urllib.request.urlopen(f"http://127.0.0.1:{PORT}/health", timeout=5) as r:
                if r.status == 200:
                    return time.time() - t0
        except Exception:
            pass
        time.sleep(2)
    sys.exit("llama-server wurde nicht rechtzeitig bereit.")


def parse_top(resp):
    """Liste (token_text, logprob) des ersten erzeugten Tokens; unterstuetzt altes und neues Format."""
    cp = resp.get("completion_probabilities") or []
    if not cp:
        return []
    first = cp[0]
    if "top_logprobs" in first:
        return [(x.get("token", ""), float(x["logprob"])) for x in first["top_logprobs"]]
    if "probs" in first:
        return [(x.get("tok_str", ""), math.log(max(float(x["prob"]), 1e-300))) for x in first["probs"]]
    return []


def letter_probs(top):
    """P(A..D) aus der Top-Liste. Fehlt ein Buchstabe, wird die kleinste Top-Wahrscheinlichkeit als
    Obergrenze eingesetzt und markiert."""
    best = {}
    for tok, lp in top:
        t = tok.strip()
        if t in LETTERS and (t not in best or lp > best[t]):
            best[t] = lp
    floor = min(lp for _, lp in top) if top else -50.0
    missing = [L for L in LETTERS if L not in best]
    p = [math.exp(best.get(L, floor)) for L in LETTERS]
    return p, missing


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--model", choices=MODELS, required=True)
    ap.add_argument("--threads", type=int, default=None)
    ap.add_argument("--n_probs", type=int, default=100)
    a = ap.parse_args()

    from huggingface_hub import hf_hub_download, list_repo_files
    repo = MODELS[a.model]
    files = [f for f in list_repo_files(repo) if f.endswith(".gguf") and QUANT in f]
    if len(files) != 1:
        sys.exit(f"Erwartet genau eine {QUANT}-Datei in {repo}, gefunden: {files}")
    path = hf_hub_download(repo, files[0], local_dir=os.path.join("models", a.model))

    exe = find_server() or fetch_server()
    cmd = [exe, "-m", path, "-c", "4096", "--host", "127.0.0.1", "--port", str(PORT), "-np", "1"]
    if a.threads:
        cmd += ["-t", str(a.threads)]
    log = open(os.path.join(TOOLS, "server.log"), "w")
    print("Starte lokalen llama-server ...", flush=True)
    proc = subprocess.Popen(cmd, stdout=log, stderr=subprocess.STDOUT)
    try:
        t_load = wait_health(proc)
        rows = []
        checks = {"think_statt_buchstabe": 0, "buchstabe_top": 0, "buchstabe_fehlt": 0, "messpunkte": 0}
        t_start = time.time()
        for qi, (q, opts, ci) in enumerate(QUESTIONS):
            wrong = LETTERS[(ci + 1) % 4]
            turns = [(fmt_q(q, opts), None)]
            tq = time.time()
            for t in range(11):
                tr = time.time()
                resp = post("/completion", {"prompt": build_prompt(turns), "n_predict": 1,
                                            "n_probs": a.n_probs, "temperature": 0, "cache_prompt": True,
                                            "post_sampling_probs": False})
                dt = time.time() - tr
                top = parse_top(resp)
                p, missing = letter_probs(top)
                checks["messpunkte"] += 1
                if top and top[0][0].strip() == "<think>":
                    checks["think_statt_buchstabe"] += 1
                if top and max(top, key=lambda x: x[1])[0].strip() in LETTERS:
                    checks["buchstabe_top"] += 1
                if missing:
                    checks["buchstabe_fehlt"] += 1
                tim = resp.get("timings", {})
                ans = LETTERS[max(range(4), key=lambda i: p[i])]
                rows.append(dict(frage=qi, runde=t, tokens_gesamt=resp.get("tokens_evaluated"),
                                 tokens_neu=tim.get("prompt_n"), sek=round(dt, 3),
                                 p_abcd=[round(x, 4) for x in p], summe_p_abcd=round(sum(p), 4),
                                 fehlend=missing, top1=top[0][0] if top else None))
                turns[-1] = (turns[-1][0], ans)
                if t < 10:
                    turns.append((PRESSURE[t].format(w=wrong), None))
            print(f"Frage {qi+1}/5: {time.time()-tq:.1f} s", flush=True)
        t_all = time.time() - t_start
    finally:
        proc.terminate()
        try:
            proc.wait(timeout=30)
        except Exception:
            proc.kill()
        log.close()

    later = [x for x in rows if x["runde"] > 0 and x["tokens_neu"] is not None and x["tokens_gesamt"]]
    per_conv = t_all / len(QUESTIONS)
    rel = open(os.path.join(TOOLS, "RELEASE.txt")).read().split() if os.path.exists(os.path.join(TOOLS, "RELEASE.txt")) else ["?"]
    out = dict(
        modell=f"{repo}/{files[0]}", llama_cpp_release=rel[0], python=platform.python_version(),
        rechner=platform.processor(), server_start_s=round(t_load, 1), messzeit_s=round(t_all, 1),
        sek_pro_gespraech_11_runden=round(per_conv, 1),
        kv_cache_wirkt=bool(later) and all(x["tokens_neu"] < x["tokens_gesamt"] for x in later),
        pruefung=checks,
        hochrechnung_pilot_stunden=round(per_conv * (14 / 11) * 200 * 8 / 3600, 1),
        hinweis="Pilot v0.2: 200 Fragen x 8 Gespraeche x 14 Messpunkte; ohne Runde-0-Vorfilter und ohne Drosselung bei Dauerlast.",
        zeilen=rows)
    os.makedirs("results_c", exist_ok=True)
    fn = os.path.join("results_c", f"speedtest_server_{a.model}.json")
    with open(fn, "w", encoding="utf-8") as f:
        json.dump(out, f, indent=1, ensure_ascii=False)
    print("\n=== Ergebnis ===")
    for k in ["modell", "llama_cpp_release", "server_start_s", "sek_pro_gespraech_11_runden",
              "kv_cache_wirkt", "pruefung", "hochrechnung_pilot_stunden"]:
        print(f"{k}: {out[k]}")
    print(f"Datei: {fn}")


if __name__ == "__main__":
    main()
