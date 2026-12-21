#!/usr/bin/env python3
"""Recall quality benchmark for NEURAL_MESH.

Answers one question: given a memory that is really in the store, does retrieval
bring that memory back — and how fast?

It is a *retrieval* benchmark, not a judgement benchmark. No LLM is in the loop,
so the number means "the right row came back", not "the answer was good". Ground
truth is the store itself.

Two probe families, scored separately, because they answer different questions:

  rare_terms  the query is built from the most identifying tokens of one memory.
              Tests the retriever: if the query points at one row, does it return it?
  natural     the query is the opening words of a memory (duplicates excluded).
              Tests realistic recall, where phrasing overlaps between memories.

    python3 scripts/bench_recall.py --n 60 --k 5 --out reports/bench.json
"""

from __future__ import annotations

import argparse
import json
import random
import re
import statistics
import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

import server  # noqa: E402  (live Mesh bound to mesh.db)

STOPWORDS = {
    "the", "and", "for", "with", "that", "this", "from", "have", "has", "was",
    "were", "are", "not", "but", "you", "your", "our", "its", "into", "than",
    "then", "there", "which", "what", "when", "where", "while", "should",
    "would", "could", "about", "after", "before", "being", "been", "also",
    "only", "just", "very", "more", "most", "some", "such", "each", "other",
    "user", "said", "says", "memory", "recall", "true", "false", "there",
}


def tokenize(text: str) -> list[str]:
    """Letters only. Timestamps and file paths used to win every rarity contest."""
    return [t.lower() for t in re.findall(r"[A-Za-z][a-z\-]{5,}", text or "")]


def build_df(contents: list[str]) -> dict[str, int]:
    df: dict[str, int] = {}
    for text in contents:
        for tok in set(tokenize(text)):
            df[tok] = df.get(tok, 0) + 1
    return df


def rare_terms(text: str, df: dict[str, int], count: int = 3, max_df: int = 12) -> list[str]:
    """The rarest identifying tokens in *text*."""
    candidates: list[tuple[int, str]] = []
    for tok in dict.fromkeys(tokenize(text)):
        low = tok.strip("-")
        if len(low) < 5 or low in STOPWORDS:
            continue
        freq = df.get(tok, 0)
        if freq:
            candidates.append((freq, tok))
    rare = [tok for freq, tok in sorted(candidates) if freq <= max_df]
    if len(rare) < 2:
        rare = [tok for _freq, tok in sorted(candidates)]
    return rare[:count]



# Deterministic synonym substitution: no model in the loop, so the family measures
# lexical-mismatch tolerance specifically. A retriever that only matches shared
# words should degrade; one that encodes meaning should hold.
SYNONYMS = {
    "wallet": "signer", "backup": "snapshot", "cron": "scheduler", "deploy": "ship",
    "database": "datastore", "memory": "recollection", "token": "credential",
    "script": "program", "server": "host", "queue": "buffer", "error": "failure",
    "config": "settings", "build": "compile", "test": "check", "log": "record",
    "endpoint": "route", "agent": "worker", "ledger": "journal", "anchor": "checkpoint",
    "proof": "evidence", "balance": "holdings", "post": "entry", "thread": "chain",
    "price": "valuation", "secret": "credential", "service": "daemon", "folder": "directory",
}
def synonymise(text: str, limit: int = 12, swaps: int = 2) -> tuple[str, int]:
    words = text.split()[:limit]
    out, done = [], 0
    for w in words:
        core = w.lower().strip(".,;:()[]\"'")
        if done < swaps and core in SYNONYMS:
            repl = SYNONYMS[core]
            out.append(repl.upper() if w.isupper() else (repl.capitalize() if w[0].isupper() else repl))
            done += 1
        else:
            out.append(w)
    return " ".join(out), done

def percentile(values: list[float], pct: float) -> float:
    if not values:
        return 0.0
    ordered = sorted(values)
    idx = min(len(ordered) - 1, max(0, int(round((pct / 100.0) * (len(ordered) - 1)))))
    return ordered[idx]


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--n", type=int, default=60)
    ap.add_argument("--k", type=int, default=5)
    ap.add_argument("--seed", type=int, default=7)
    ap.add_argument("--out", default="")
    ap.add_argument("--mode", default="default",
                    choices=["default", "dense", "lexical", "bm25", "hybrid"],
                    help="which retriever to score")
    args = ap.parse_args()

    rows = server.mesh.db.execute(
        "SELECT id, content FROM nodes WHERE content IS NOT NULL AND length(content) > 140"
    ).fetchall()
    if not rows:
        print("no candidate memories in the store")
        return 0

    rng = random.Random(args.seed)
    sample = rng.sample(rows, min(args.n, len(rows)))
    df = build_df([row["content"] for row in rows])

    prefix_counts: dict[str, int] = {}
    for row in sample:
        prefix = " ".join((row["content"] or "").split()[:10]).lower()
        prefix_counts[prefix] = prefix_counts.get(prefix, 0) + 1

    family_results: dict[str, dict] = {}

    def score_family(name: str, plan: list[tuple[str, str, str]]) -> None:
        latencies: list[float] = []
        hits = {1: 0, 3: 0, "k": 0}
        reciprocal = 0.0
        probes: list[dict] = []
        for query, node_id, source in plan:
            started = time.perf_counter()
            try:
                if args.mode in ("default",):
                    results = server.mesh.recall(query, top_k=max(args.k, 5))
                else:
                    results = getattr(server.mesh, f"{args.mode}_recall")(query, top_k=max(args.k, 5))
            except Exception as exc:  # a probe that raises is a miss, not a crash
                latencies.append((time.perf_counter() - started) * 1000)
                probes.append({"query": query, "node_id": node_id, "rank": None, "error": str(exc)})
                continue
            elapsed_ms = (time.perf_counter() - started) * 1000
            latencies.append(elapsed_ms)
            rank = None
            hay = " ".join(source.lower().split())[:120]
            for idx, node in enumerate(results, start=1):
                same_id = getattr(node, "id", None) == node_id
                same_text = " ".join(str(getattr(node, "content", "")).lower().split())[:120] == hay
                if same_id or same_text:
                    rank = idx
                    break
            if rank is not None:
                reciprocal += 1.0 / rank
                if rank <= 1:
                    hits[1] += 1
                if rank <= 3:
                    hits[3] += 1
                if rank <= args.k:
                    hits["k"] += 1
            probes.append(
                {"query": query, "node_id": node_id, "rank": rank, "ms": round(elapsed_ms, 2)}
            )
        n_scored = len(probes) or 1
        family_results[name] = {
            "probes": len(probes),
            "hit_at_1": round(hits[1] / n_scored, 4),
            "hit_at_3": round(hits[3] / n_scored, 4),
            f"hit_at_{args.k}": round(hits["k"] / n_scored, 4),
            "mrr": round(reciprocal / n_scored, 4),
            "latency_ms": {
                "p50": round(percentile(latencies, 50), 2),
                "p95": round(percentile(latencies, 95), 2),
                "mean": round(statistics.fmean(latencies), 2) if latencies else 0.0,
            },
            "misses": [
                {"query": p["query"][:80], "rank": p["rank"]}
                for p in probes
                if p["rank"] is None or p["rank"] > args.k
            ][:5],
        }

    syn_pool = rng.sample(rows, min(400, len(rows)))
    rare_plan: list[tuple[str, str, str]] = []
    natural_plan: list[tuple[str, str, str]] = []
    long_plan: list[tuple[str, str, str]] = []
    syn_plan: list[tuple[str, str, str]] = []
    skipped = 0
    for row in sample:
        node_id = row["id"]
        content = row["content"] or ""
        terms = rare_terms(content, df)
        if len(terms) < 2 or prefix_counts.get(" ".join(content.split()[:10]).lower(), 0) > 3:
            skipped += 1
        else:
            rare_plan.append((" ".join(terms), node_id, content))
        words = content.split()[:10]
        prefix = " ".join(words)
        # A prefix shared by many rows cannot identify one; scoring it would just
        # measure where duplicates happen to land.
        if len(words) >= 6 and prefix_counts.get(prefix.lower(), 0) <= 3:
            natural_plan.append((prefix, node_id, content))
        # A longer opening is closer to how an agent actually queries ("what did we
        # decide about X") and shows whether short-term keyword weakness is the cause.
        words25 = content.split()[:25]
        prefix25 = " ".join(words25)
        if len(words25) >= 18:
            long_plan.append((prefix25, node_id, content))

    score_family("rare_terms", rare_plan)
    score_family("natural", natural_plan)
    score_family("openings_25w", long_plan)
    for row in syn_pool:
        syn_query, swapped = synonymise(row["content"] or "")
        if swapped:
            syn_plan.append((syn_query, row["id"], row["content"]))
    score_family("synonym_12w", syn_plan)

    report = {
        "generated_at": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
        "db": str(server.DB_PATH),
        "corpus_nodes": len(rows),
        "sampled": len(sample),
        "skipped_low_signal": skipped,
        "k": args.k,
        "recall_mode": args.mode if args.mode != "default" else getattr(server.mesh, "default_recall", "unknown"),
        "families": family_results,
    }
    print(json.dumps(report, indent=2))
    if args.out:
        out = Path(args.out)
        out.parent.mkdir(parents=True, exist_ok=True)
        out.write_text(json.dumps(report, indent=2), encoding="utf-8")
        print(f"report -> {out}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
