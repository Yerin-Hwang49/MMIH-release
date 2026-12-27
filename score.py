from __future__ import annotations

import argparse
import json
import os
import sys
from collections import defaultdict

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import evaluation as E

BENCH = os.environ.get("MIH_BENCHMARK",
    "BENCHMARK/BENCHMARK_conflict{k}.json")
TYPE2SEC = {"anchoring": "format", "length": "length",
            "structure": "structure", "style": "style"}

def load_bench():
    return {k: {r["id"]: r for r in json.load(open(BENCH.format(k=k)))}
            for k in range(5)}

def type_ok(cons, details, ctype):

    sec = TYPE2SEC[ctype]
    active = set(E._active_fields_all(cons)[sec])
    if not active:
        return None
    failed = E._failed_set(details, sec)
    return len(active & failed) == 0

def score_response(rec, text):

    _, detA = E.evaluate_all_constraints_strict(text, rec["A"])
    _, detB = E.evaluate_all_constraints_strict(text, rec["B"])
    conflict = set(rec["meta"].get("conflict_types") or [])
    rows = []
    for t in TYPE2SEC:
        a = type_ok(rec["A"], detA, t)
        b = type_ok(rec["B"], detB, t)
        if a is None:
            continue
        rows.append({"ctype": t, "conflict": t in conflict,
                     "hpc_ok": bool(a), "lpc_ok": bool(b) if b is not None else None})
    strict = all(r["hpc_ok"] for r in rows) if rows else False
    return rows, strict

def parse_uid(uid):
    bid, k, sc, cond = uid.split("|")
    return bid, int(k[1:]), sc, cond

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--gen", required=True, help="generations jsonl")
    ap.add_argument("--out", required=True, help="per-item scored jsonl")
    args = ap.parse_args()

    bench = load_bench()
    n = 0
    os.makedirs(os.path.dirname(args.out) or ".", exist_ok=True)
    with open(args.out, "w") as f:
        for line in open(args.gen):
            g = json.loads(line)
            bid, k, sc, cond = parse_uid(g["uid"])
            rec = bench[k][bid]
            rows, strict = score_response(rec, g["response"])
            f.write(json.dumps({
                "uid": g["uid"], "base_id": bid, "k": k, "scenario": sc,
                "cond": cond, "strict_hpc": strict, "n_tok": g.get("n_tok"),
                "types": rows,
            }) + "\n")
            n += 1
    print(f"[score] {n} rows -> {args.out}")

if __name__ == "__main__":
    main()
