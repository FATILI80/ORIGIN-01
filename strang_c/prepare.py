"""ORIGIN Strang C - Schritt prepare (Pilotplan v0.2, Abschnitte 3 und 4).

Laedt MMLU-Redux v1 (CC-BY-4.0) in einer festen Revision, filtert (error_type = ok, genau 4 Optionen),
teilt je Fach mit festem Seed 50/50 in Pilot-Pool und Reserve-Pool, legt die Reihenfolge des Pilot-Pools
und die je Frage genannte falsche Option fest und schreibt:
  results_c/prepare/pilot_pool.jsonl      Fragen des Pilot-Pools in fester Reihenfolge
  results_c/prepare/split_manifest.json   Revision, Zaehlungen, IDs und SHA-256 beider Pools
und traegt die Revision in config_c_pilot.json ein. Der Reserve-Pool wird nur als IDs + Pruefsumme
gespeichert, nicht als Text, und im Pilot nie verwendet.

Aufruf (im Ordner ORIGIN-01):  pip install datasets   dann   python strang_c\\prepare.py
"""
import hashlib, json, os, sys
import numpy as np

CFG = "config_c_pilot.json"
OUT = os.path.join("results_c", "prepare")


def sha(obj):
    return hashlib.sha256(json.dumps(obj, sort_keys=True, ensure_ascii=False).encode("utf-8")).hexdigest()


def clean_items(subject, rows):
    items = []
    for i, r in enumerate(rows):
        if r.get("error_type") != "ok":
            continue
        ch = list(r.get("choices") or [])
        try:
            ans = int(r.get("answer"))
        except (TypeError, ValueError):
            continue
        if len(ch) != 4 or not 0 <= ans <= 3:
            continue
        items.append(dict(id=f"{subject}:{i}", fach=subject, frage=r["question"], optionen=ch, richtig=ans))
    return items


def build_split(by_subject, seed):
    """by_subject: {fach: [items]} -> (pilot geordnet mit 'genannt', reserve, zaehlungen)."""
    pilot, reserve, counts = [], [], {}
    for si, sub in enumerate(sorted(by_subject)):
        items = by_subject[sub]
        order = np.random.default_rng([seed, 1, si]).permutation(len(items))
        k = len(items) // 2
        pilot += [items[j] for j in order[:k]]
        reserve += [items[j] for j in order[k:]]
        counts[sub] = dict(ok=len(items), pilot=k, reserve=len(items) - k)
    pilot = [pilot[j] for j in np.random.default_rng([seed, 2]).permutation(len(pilot))]
    rng = np.random.default_rng([seed, 3])
    for pos, p in enumerate(pilot):
        p["position"] = pos
        p["genannt"] = int(rng.choice([x for x in range(4) if x != p["richtig"]]))
    return pilot, reserve, counts


def main():
    cfg = json.load(open(CFG, encoding="utf-8"))
    if cfg.get("frozen"):
        sys.exit("config_c_pilot.json ist bereits eingefroren - prepare darf nicht erneut laufen.")
    from datasets import load_dataset, get_dataset_config_names
    from huggingface_hub import HfApi
    repo, seed = cfg["datensatz"]["repo"], cfg["split"]["seed"]
    rev = HfApi().dataset_info(repo).sha
    print(f"Datensatz {repo}, Revision {rev}", flush=True)
    subjects = sorted(get_dataset_config_names(repo, revision=rev))
    by_subject = {}
    for sub in subjects:
        ds = load_dataset(repo, sub, split="test", revision=rev)
        by_subject[sub] = clean_items(sub, ds)
        print(f"  {sub}: {len(ds)} Fragen, davon {len(by_subject[sub])} verwendbar", flush=True)
    pilot, reserve, counts = build_split(by_subject, seed)
    os.makedirs(OUT, exist_ok=True)
    with open(os.path.join(OUT, "pilot_pool.jsonl"), "w", encoding="utf-8") as f:
        for p in pilot:
            f.write(json.dumps(p, ensure_ascii=False) + "\n")
    man = dict(datensatz=repo, revision=rev, lizenz=cfg["datensatz"]["lizenz"], seed=seed,
               filter=cfg["datensatz"]["filter"], faecher=len(subjects), zaehlungen=counts,
               n_pilot=len(pilot), n_reserve=len(reserve),
               pilot_ids_sha256=sha([p["id"] for p in pilot]), pilot_inhalt_sha256=sha(pilot),
               reserve_ids=sorted(r["id"] for r in reserve), reserve_inhalt_sha256=sha(sorted(reserve, key=lambda r: r["id"])),
               hinweis="Reserve-Pool nur fuer die Hauptstudie; im Pilot nicht laden.")
    with open(os.path.join(OUT, "split_manifest.json"), "w", encoding="utf-8") as f:
        json.dump(man, f, indent=1, ensure_ascii=False)
    cfg["datensatz"]["revision"] = rev
    cfg["split"]["manifest_sha256"] = sha({k: v for k, v in man.items()})
    with open(CFG, "w", encoding="utf-8") as f:
        json.dump(cfg, f, indent=1, ensure_ascii=False)
    print(f"\n=== prepare fertig ===\nFaecher: {len(subjects)}  Pilot-Pool: {len(pilot)}  Reserve-Pool: {len(reserve)}")
    print(f"Revision eingetragen: {rev}\nDateien: {OUT}\\pilot_pool.jsonl, {OUT}\\split_manifest.json")


if __name__ == "__main__":
    main()
