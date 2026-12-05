"""ORIGIN Strang C - Freeze von config_c_pilot.json durch Fatih (Pilotplan v0.2, Abschnitt 10).
Prueft, dass prepare gelaufen ist und das Split-Manifest unveraendert ist, setzt frozen/frozen_by/frozen_at
und gibt die SHA-256 der eingefrorenen Datei (Zeilenenden LF) aus.
Aufruf (im Ordner ORIGIN-01):  python strang_c\\freeze.py
"""
import hashlib, json, os, sys, time

CFG = "config_c_pilot.json"
MAN = os.path.join("results_c", "prepare", "split_manifest.json")
POOL = os.path.join("results_c", "prepare", "pilot_pool.jsonl")


def sha_obj(obj):
    return hashlib.sha256(json.dumps(obj, sort_keys=True, ensure_ascii=False).encode("utf-8")).hexdigest()


def main():
    cfg = json.load(open(CFG, encoding="utf-8"))
    if cfg.get("frozen"):
        sys.exit("Bereits eingefroren.")
    rev = cfg["datensatz"]["revision"]
    if len(rev) != 40:
        sys.exit("Keine Datensatz-Revision eingetragen - zuerst prepare ausfuehren.")
    if not (os.path.exists(MAN) and os.path.exists(POOL)):
        sys.exit("Split-Manifest oder Pilot-Pool fehlt - zuerst prepare ausfuehren.")
    man = json.load(open(MAN, encoding="utf-8"))
    if sha_obj(man) != cfg["split"].get("manifest_sha256") or man["revision"] != rev:
        sys.exit("Split-Manifest passt nicht zur Konfiguration - nicht einfrieren, Claude melden.")
    cfg["frozen"], cfg["frozen_by"] = True, "Fatih"
    cfg["frozen_at"] = time.strftime("%Y-%m-%d %H:%M:%S")
    cfg["version"] = "0.2"
    text = json.dumps(cfg, indent=1, ensure_ascii=False) + "\n"
    with open(CFG, "w", encoding="utf-8", newline="\n") as f:
        f.write(text)
    print("=== eingefroren ===")
    print("frozen_at:", cfg["frozen_at"])
    print("SHA-256 config_c_pilot.json:", hashlib.sha256(text.encode("utf-8")).hexdigest())
    print("SHA-256 pilot_pool.jsonl:   ", hashlib.sha256(open(POOL, "rb").read()).hexdigest())


if __name__ == "__main__":
    main()
