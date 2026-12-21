# NEURAL_MESH — Goals & Next Stages

> Owner: **D0xedDev / Cody** (@d0xb00m) · Co-pilot: Hermes (Devio)
> Repo: `D0xedDevi0/NEURAL_MESH` (branch `master`) · Live: `https://api.d0xeddev.com`
> Last updated: 2026-12-21 · Source package: **v0.51.1** · Production `/health`: **v0.51.1**, status `ok` (live 4D brain + body dashboard; see `docs/v051-master-upgrade-plan.md`)
> The dated stages below are historical records. The **Current priorities** section is the active worklist.

This is the **single source of truth for "what's next"**. It is goal-oriented on
purpose: every stage starts from the *outcome* we want to prove, then lists the
deliverables, acceptance criteria, and verification that make that outcome real.
When a stage ships, check its box in the README roadmap and update the
**Baseline** below.

---

## North Star

NEURAL_MESH is the **local-first typed-graph agentic-memory engine** that wins on
the things flat vector stores structurally cannot: no-stale-truth versioning,
cross-agent corroboration, associative (link-driven) recall, and honest,
reproducible benchmarks. Every stage below either (a) proves a capability with
real numbers, or (b) hardens the mesh so it can be trusted in shared, hostile
memory contexts.

---

## Baseline (current, 2026-12-21)

🟦 **Shipped:** v0.52.0 — the AMSB release. NEURAL_MESH submitted to the OWASP
Agent Memory Security Benchmark (AMG referee, pinned `809e54a`): shipped-config
baseline **22.4/F** → hardened **100.0/A** (15/15 defended, 0/6 false
positives), unguarded control 0.0/F proving the defense load-bearing. Twelve
new patterns (redacted-form secrets, persistence idioms, channel idioms),
`ProtectedKeyPolicy` (key-scoped channel defense at the write-path integration
layer), and the ledger concurrency flake root-caused to `PRAGMA journal_mode`
conversion (`SQLITE_BUSY` immediate by design; 4/30 → 0/40 under instrumented
repro). Suite: 602 passed / 14 skipped. Before/after + residuals:
`docs/amsb-submission.md`. L10 Meta, L12 Exchange, L13 Consensus and L14
Curriculum remain implemented; `bench/versioned_truth_bench.py` passes 3/3 wins
and 3/3 controls — structural, synthetic, **not** a live service quality score.

🟦 **Live prod:** `/health` returns status `ok`, version `0.51.1` at the
December check (v0.52.0 deploys with this release), Rust resonance, the
provenance ledger enabled and anchored, 6,657 nodes / 7,951 ledger entries.
Treat that count as a snapshot, not a permanent health metric.

🟦 **LongMemEval:** complete, published 500-case flat-harness end-to-end
comparison: hashed dense@10 **0.502** vs real bge-small dense@10 **0.422**.
Lexical substring `contextRecall@10` improves 0.414 → 0.446 but end-to-end
answers regress. Paired case counts: 177 both correct, 215 neither, 34 real-only,
74 hashed-only. One run each, GPT-4o judge nondeterminism; **not** a leaderboard
submission or a test of versioning/consensus. See
`docs/longmemeval-real10-e2e-report.md` and the versioned JSON artifacts.
Nous inference is the supported path; **no OpenRouter funding/key action** is
needed or requested.

## Current priorities

0. **Anatomy dashboard — SHIPPED (v0.51.0 / v0.51.1).** The `/brain` page is
   now a live 4D brain + body dashboard: real full-store metrics from
   `/mesh/stats`, a labeled 444-node stratified sample with real persisted
   edges, anatomical brain/body views, timeline scrub, inspector, and
   public-safe walk/dream interactions. Deployed and verified at
   `https://api.d0xeddev.com/brain` (and `?view=spine`); 14 server tests pass.
   Remaining phases (mesh brain, SSE telemetry, ghost trails, InstancedMesh)
   are recorded in `docs/v051-master-upgrade-plan.md`.
1. **Published evidence — DONE.** PR #1 was reconciled with the local
   `d0b56263` evidence commit; the merge and artifact are on `master`. Verify
   the remote SHA, report and artifact whenever reusing the numbers.
2. **Retrieval diagnosis — DONE (audit + controlled experiment).** The 108
   paired discordant cases were reconstructed from full top-10 contexts and
   inspected; the real top three in 74 hashed-only cases skew toward
   assistant-authored text and the judge contradicts itself on identical
   answers, particularly abstentions. The approved bounded experiment then
   tested a real+hashed RRF fusion with session-diversity and role-aware
   controls offline (no LLM): fusion never beats real@10 on lexical retrieval
   proxies and actively dilutes multi-session recall. **Decision: no retrieval
   change and no repeated e2e inference run** — the signal does not justify it.
   See the paired audit and fusion ablation in
   `docs/longmemeval-real10-e2e-report.md` (artifact
   `bench/results/fusion_ablation_retrieval.json`).
3. **Versioned-truth workload benchmark — DONE (synthetic v1).** The fixed
   28-case, four-timeline workload covers successive corrections/as-of queries,
   distinct-owner consensus under duplicate/Sybil votes and deadlock, and valid,
   tampered, or intact-but-unsafe exchange artifacts. NEURAL_MESH passed 28/28;
   the specified naive append-only baseline passed 20/28, including all 16/16
   timestamped as-of queries (a tie, not a structural win). All per-case
   controls passed. The self-hash is not an authenticated signature; this is
   neither production traffic nor semantic QA. See
   `docs/versioned-truth-workload-v1.md`, fixture, tests, and
   `bench/results/versioned_truth_workload_v1.json`.
4. **Release boundary — DONE (v0.39.0).** Package metadata and CLI were
   aligned to 0.39.0. Full pytest passed (388 passed, 12 skipped, 8 subtests),
   a clean no-deps install matched the package version, local isolated API
   health/auth checks passed, and push security gates passed. Before VPS
   fast-forward, an SQLite online backup passed integrity/hash verification
   (2,480 nodes). The public `/health`, both manifests, unauthorized-write
   rejection, unchanged node count, and VPS repository HEAD were independently
   checked after restart. See `docs/v039-release-verification.md`. This validates
   this release, not future deploys.
5. **Release boundary — DONE (v0.40.0 + v0.41.0).** Two committed milestones had
   never been tagged or deployed: the v0.40.0 provenance ledger and the v0.41.0
   anchoring/attribution work. Both are now tagged and live. Full pytest passed
   (460 passed, 14 skipped, 8 subtests), a clean no-deps install reported 0.41.0,
   the 27-file release diff scanned clean for secrets, and the tag push passed the
   SAST gate. Before the fast-forward an SQLite online backup passed
   integrity/hash verification (3,592 nodes); after restart the public `/health`,
   stats, manifest, feed and `/brain` responded, the unauthorized-write probe
   returned 401, the node count was unchanged at 3,592, and the ledger schema was
   confirmed present on the live database. See
   `docs/v041-release-verification.md`.

6. **On-chain anchoring — DONE (two checkpoints, live on Base).** The provenance
   ledger is now anchored outside the store, on Base (chain 8453), and the
   anchors re-verify themselves against a growing ledger.

   - **Anchor #1** — 3,943 events, tx
     `0x2ce4e7d5dad73d9eb3079f8496366966d051250ef9bfa2d96702d726ae830e66`,
     block 59,969,620.
   - **Anchor #2** — 3,967 events, tx
     `0x266381a41ffef1060e4dd12f49e441fc8eee4998d31ed2a12888a06fcda3d3c2`,
     block 60,024,891.

   Tooling in `scripts/anchor_base.py`:
   - `--check-tx <hash>` re-derives the *exact anchored prefix* from any later,
     larger export and compares its head + Merkle root to the on-chain memo — a
     changed or deleted event inside the window fails by name, an incomplete
     export says "not enough evidence", and events past the anchor pass
     automatically. Works read-only against the public API or a local SQLite db
     (`mode=ro`; never constructs a `ProvenanceLedger`, whose constructor writes
     schema).
   - `--send --approve` recomputes the memo's root + head from the full ledger
     *before* signing — it refuses to broadcast a root the service merely
     asserted.

   `scripts/verify_bundle.py` is a Python-3.10-stdlib offline verifier (no
   server, db, wallet, or network); a `demos/offline-proof/` kit demonstrates a
   valid vs. a tampered record. The two anchors agree exactly on their shared
   3,943-event prefix: same head hash, same Merkle root.

7. **Authenticated authorship — DONE (entry signatures, v0.47.0).** The ledger
   can now prove *who* wrote each entry, not just that history is internally
   consistent. A signer key (`ProvenanceLedger(signer=…)`) makes every appended
   entry sign its own `entry_hash` (EIP-191 secp256k1, same EVM identity model as
   the anchor signer); the recovered address is stored as the entry's `author`
   alongside the 65-byte `sig`. `verify()`, `verify_bundle()`, and the offline
   `verify_bundle.py` now check that each signed entry's signature recovers to
   its claimed author, and report the signed/unsigned split instead of implying
   every entry is authenticated.

   - Forged or relabelled signatures fail by name (`kind="signature"`); unsigned
     entries remain valid and are counted separately (honest unsigned claims).
   - The hash chain + Merkle root stay Python-3.10-stdlib; signature recovery
     needs `eth_account` (already a repo dep) and is reported honestly as
     "present but not checked" when the library is absent — never silently passed.
   - Schema migration widens an existing ledger in place (`ALTER TABLE … ADD
     COLUMN author/sig`) without dropping data; `demos/signed_memory.py` shows a
     signed bundle verifying, then a forged signature and an edited digest each
     being rejected by name. `tests/test_ledger_signatures.py` pins the invariants.
   - **Out of scope (follow-up):** wiring the production server to a signing key,
     and an `agent_id → address` registry so a friendly name binds to a key (itself
     anchored).

## Historical baseline (2026-08-14; retained for provenance, not instructions)

🟦 Prior observations: v0.27.0 memory-poisoning defense, v0.26.0 echo-chamber
guard, v0.21.0 Rust resonance, and v0.18.0 exchange package. The old 580-node
health snapshot and lexical top-k=5 metrics are superseded by current checks.
The earlier OpenRouter funding/credential notes are obsolete; do not seek or
expose those credentials.

---

## Goal 1 — Prove dense retrieval wins end-to-end (LLM-judged LoCoMo QA)

**Historical Goal 1 (superseded):** earlier LoCoMo subset work is recorded
below. It must not be read as a pending OpenRouter funding request or evidence
that real embeddings win: the later full-500 LongMemEval e2e real-vs-hashed
comparison is in the current baseline and reports a regression.

**Outcome originally proposed:** publish a defensible, reproduced end-to-end
number for dense versus lexical retrieval. The original hypothesis that dense
must win was not guaranteed and is not a release criterion.

**Historical rationale (not current priority):** this was the first unchecked
non-GO-gated roadmap item. The LoCoMo path was wired through
`neural_mesh/eval.py → QAJudge + run_qa_eval`, `neural_mesh/reader_llm.py →
LLMReader`, and `bench/locomo_llm_judge.py`. Current work and acceptance
criteria appear above; do not follow old funding instructions.

### Deliverables
🟦 Historical Step 0 (obsolete) — the earlier OpenRouter plan was replaced by
Nous inference. No OpenRouter key, credit purchase, or funding action is needed.
🟦 Run the E2E harness over a real LoCoMo subset (start 100 queries, scale to full 1542).
🟦 Produce a comparison table: dense vs lexical vs hybrid vs resonance, scored by LLM judge.
🟦 Report EM/F1 with the LLM judge AND the extractive baseline so the improvement is visible.
🟦 Commit any fixes surfaced by the run (API drift, empty-content guards).

### Acceptance criteria
🟦 At least 100 queries judged end-to-end with a **generative** judge (not the keyword fallback).
🟦 Published table in README with reproduction command + cost note.
🟦 Honest framing preserved: report ties/wins for dense *and* a dense-wins-or-loses control; never spin a metric-mismatch.

### Verification
```bash
PYTHONPATH=. python3 bench/locomo_llm_judge.py --locomo locomo10.json --limit 100
# then a full run:
PYTHONPATH=. python3 bench/locomo_llm_judge.py --locomo locomo10.json
```

---

## Goal 2 — Subgraph completeness under context budgets

**Status: 🟦 DONE (v0.28.0, 2026-08-18)** — real numbers published below.

**Outcome:** a `topology_score` (or equivalent) that measures, under a bounded
context budget, what fraction of the *linked* memory neighborhood a retrieval
slice can carry — proving the mesh's structural recall survives compression.

**Published numbers (synthetic, 800 nodes × 5 edges, 100 seeds, `bench/subgraph_completeness.py`):**

| budget | subgraph_recall | edge_density | topology_score |
|--------|-----------------|--------------|----------------|
| k=5    | 0.0091          | 0.9990       | 0.0180         |
| k=10   | 0.0204          | 0.9973       | 0.0400         |
| k=20   | 0.0432          | 0.9970       | 0.0826         |
| k=50   | 0.1113          | 0.9346       | 0.1981         |

Honest note: synthetic graphs have uniform link probability; real mesh graphs
show higher variation due to semantic linking.

### Deliverables
- [x] Run the bench against the real mesh and a synthetic baseline.
- [x] Publish `topology_score` numbers at 2–3 context budgets (small / medium / large).
- [x] Document the reproduction command in README.

### Acceptance criteria
- [x] Numbers are real and reproducible from a clean checkout.
- [x] README gains a "subgraph completeness" section with the exact command + table.

---

## Goal 3 — Rust hot-path coverage: BM25 / full-text search

**Status: 🟦 DONE (v0.28.0, 2026-08-18)** — Rust BM25 shipped with parity + numbers.

**Outcome:** move lexical (bag-of-words) retrieval into the Rust accelerator, so
the *other* half of hybrid recall stops paying Python-level costs on large meshes.

**Published numbers (5000 docs, 50 queries, `bench/bm25_bench.py`):**
- WARM (persistent index — the realistic mesh path): **21.4×** (0.670s → 0.031s)
- ONE-SHOT (naive list-passing): 0.9× — honest note, the PyO3 corpus-conversion
  tax dominates; this is why the persistent `rust_mesh.Bm25Index` is the real path.
- Parity: max|py−rust| = 0.00, rank mismatches 0/50.

### Deliverables
- [x] `bm25_score` / `bulk_bm25` in `rust_mesh/` (pure Rust, abi3, no deps).
- [x] Wire into `neural_mesh/resonance.py` (or a lexical backend selector) with exact-parity tests.
- [x] Bench 5K/50K nodes; report the speedup honestly.

### Acceptance criteria
- [x] Parity tests: Rust BM25 produces identical ranked hits to Python lexical.
- [x] `.so` remains abi3-portable (`ldd rust_mesh.so | grep libpython` prints nothing).
- [x] `/health` or `rust-info` reports the new coverage.

---

## Goal 4 — Live Helixa on-chain attestation ✅ DONE (2026-08-18)

**Outcome:** signed + broadcast the standalone NEURAL_MESH identity on Base Mainnet.

### Broadcast (verified on-chain)
🟦 Tx: `0xb95f97e8ebb1d17a5039b4f8865a993a3384e953c7475343ca021f0d510d6e56`
🟦 New agentId (token): **63912**
🟦 Owner: `0x23129c…Ecd9` (verified via `ownerOf(63912)`)
🟦 Gas: 160668 (~0.000001 ETH at 0.006 gwei)
🟦 Block: 50147526 · status 1 (success)
🟦 BaseScan: https://basescan.org/tx/b95f97e8ebb1d17a5039b4f8865a993a3384e953c7475343ca021f0d510d6e56

### Fixes that made this possible
🟦 ERC-8004 ABI corrected (minimal registry: `register(string)` + `Registered(uint256 indexed,string,address indexed)`; no `totalSupply`/`tokenURI`/`Transfer`).
🟦 agentId decoded from `Registered` topic[1] (not `Transfer` topic[3]).
🟦 Real `broadcast_fn` wired into `attest_mesh_node(broadcast=True)`.
🟦 `/helixa/attest-node` accepts `broadcast` flag.
🟦 Manifest `registrations` now lists BOTH identities (Helixa 5287/60155 + NEURAL_MESH 63912).

### Note
The *Helixa agent* identity (agentId 59322 / helixa 60155) was already on-chain
from 2026-07-18. This new mint (63912) is a *standalone NEURAL_MESH* identity
NFT, distinct from the agent — both now on-chain and wired into the manifest.

### Acceptance criteria
🟦 On-chain tx hash recorded + verified (`ownerOf(63912)` = funded wallet; status 1).

---

## Goal 5 — LongMemEval: real embedder + judge (honest re-score)

**Status: 🟦 REAL-EMBEDDER + JUDGE DONE (2026-08-18)** — dense re-score (real
bge-small) AND two LLM-judge runs complete. See honest coverage caveat below.

**LLM judge run #1 (2026-08-18, deepseek-v4-flash, 100 cases, wall 10779.7s):**
- Judge F1 0.1686 over 39/100 answered (61 empty) — partial.

**LLM judge run #2 (2026-08-18, deepseek-v4-flash + 3× retry-on-empty, wall 6450.7s):**
- **Answered-only F1: 0.1541** (52/100 answered — retry recovered 13 cases)
- **Full-100 F1 (empties = 0): 0.0801** ← the honest, defensible number
- Per-category: temporal-reasoning 32/60 (F1 0.230); multi-session 20/40 (F1 0.033)
- **HONEST COVERAGE CAVEAT:** still 48/100 empty. Root cause = `deepseek-v4-flash`
  intermittently returns empty content (no error, HTTP 200) even with 3 retries.
  The harness aggregates judge F1 over **answer-present cases only**, so the
  0.1541 headline is NOT over all 100 — the full-100 number (empties=0) is 0.0801.
- **Fix applied:** harness default judge model bumped to
  `deepseek/deepseek-v4-pro-0813` (more reliable structured output). A re-run
  with that model should collapse the 48 empties and yield a full-coverage F1.

**Outcome:** replace the artifact numbers (bag-of-words substring check) with a
real `bge-small` embedder + `--judge` run so the LongMemEval row in the README
stops misleading.

**Why:** the current 0.070/0.066/0.112 numbers are *explicitly documented* as
lexical artifacts, not quality. Re-running with real embeds + a judge converts a
known-weak number into a defensible one (or an honest "we're not competitive yet").

**Real-embedder re-score (2026-08-18, bge-small-en-v1.5 via fastembed, dense,
top_k=5, 100 cases, wall 2612.9s):**

| Metric | hashed baseline (100) | **real bge-small (100)** |
|--------|----------------------|--------------------------|
| contextRecall@1 | 0.070 | **0.090** |
| contextRecall@5 | 0.066 | **0.112** |
| MRR | 0.112 | **0.161** |

Per-category (first-100 slice: 60 temporal-reasoning + 40 multi-session):
temporal ctxR@1=0.083 / ctxR@5=0.113 / MRR=0.135; multi-session
ctxR@1=0.100 / ctxR@5=0.110 / MRR=0.200.

Honest read: even on the *lexical substring check* (which historically favors the
hashed bag-of-words embedder), real bge-small surfaces more gold-answer context —
the semantic embeddings help retrieval, they don't hurt it. Still a lexical
artifact metric; a real LLM judge is the quality read (pending).

**Harness bug fixed (this milestone):** `--embedder real` constructed
`RealEmbedder()` in `main()` but never passed it to `run_benchmark`, which fell
into `Mesh(..., embedder=None)` (breaks — known pitfall). The real embedder was
never actually used before. Fixed: pass the instance through; `run_benchmark`
defaults to hashed when None.

### Acceptance criteria
🟦 Real-embedder numbers published alongside the hashed baseline.
🟦 README states plainly which is which.
🟦 Numbers come from an actual bge-small run (verified embedder= in output).
🟦 Judge run (Hermes/Nous LLM path) for semantic EM/F1 — DONE (two runs; final
honest number = full-100 F1 0.0801, answered-only 0.1541 over 52/100; default
model fixed to v4-pro-0813 for a full-coverage re-run).

---

### FULL-500 FINAL (2026-10-03, v0.38.0)

The LongMemEval re-score is now **complete at full scale, LLM-judged, with a real
embedder** — no OpenRouter key required. The judge path was re-wired to the
**Nous Portal inference resolver** (the same JWT this agent runs on), defaulting
to `deepseek/deepseek-v4.1-flash` (non-reasoning — removes v4-pro's intermittent
empty-content failure mode). Zero empty answers, 500/500 judged.

```text
FULL-500 (dense, top_k=5, deepseek-v4.1-flash judge via Nous)
  metric              hashed   real     Δ
  contextRecall@1     0.164    0.172   +0.008
  MRR                 0.235    0.252   +0.017
  Judge EM            0.254    0.268   +0.014   ← full-500 defensible number
  Judge F1            0.338    0.348   +0.009

  per-category Judge EM (real / hashed):
    single-session-user      0.600 / 0.586   (+0.014)
    multi-session            0.301 / 0.293   (+0.008)
    knowledge-update         0.282 / 0.295   (−0.013)
    single-session-assistant 0.214 / 0.214   (flat)
    temporal-reasoning       0.135 / 0.090   (+0.045 ← only real gain)
    single-session-preference 0.000 / 0.000  (dataset artifact, both)
```

**Honest read:** the real bge-small embedder bought only +1.4 Judge-EM points
over the zero-dep hashed embedder (~23h of CPU compute) — the pip-free core is
already ~95% of the real thing on this task. The ceiling is **retrieval recall**
(ctxR@1 ≈ 0.17: the right node is top-1 only 17% of the time), not the judge.
`single-session-preference` is a confirmed dataset gold-format artifact (paraphrase
gold, un-matchable by exact/substring scoring) — zero under both embedders.
Repository result: `bench/results/longmemeval_judged_v038_flash_real.json`.

### Acceptance criteria
🟦 Full-500 LLM-judged numbers published (README + this doc) — DONE.
🟦 Judge path re-keyed from OpenRouter → Nous Portal (no external funding gate) — DONE.
🟦 Honest framing preserved: zero-dep ≈ real embedder reported as an integrity win, not a performance brag — DONE.

---

### END-TO-END SEMANTIC JUDGE + RETRIEVAL ABLATION (2026-10-05)

Built `--judge-e2e` (generate answer from retrieved context → GPT-4o semantic
judge vs gold) to measure the flat harness end-to-end, **not** to produce a
leaderboard-comparable full-context or sliding-window score. A **GPT-4o judge
flipped 18/500 cases on identical input → ~±0.03 observed noise floor**, which
reframes every small delta.

```text
LONG-MEM-EVAL E2E (500, gpt-4o answer + gpt-4o judge)   reference
  dense @5   0.432 (baseline)                            full-context 0.640
  consolidate@5 0.422   within noise                     naive window 0.571
  dense @10  0.502   ROBUST (+0.070, ~4x noise)
  dense @20  0.526   noise-adjacent (+0.024)
  resonance@10 0.510  retrieval == dense (500/500 identical)
  hybrid@10   0.506  retrieval == dense (500/500 identical)
  real bge-small@10  0.422 (500/500, below hashed @10 by 0.080)
```

**Honest findings:**
1. Retrieval is the binding constraint (semantic recall 0.532 → e2e 0.432 ≈ 81%
   conditional synthesis). Synthesis is strong; retrieval is the ceiling.
2. Only robust lever = top_k 5→10. Curve saturates: remaining misses are *wrong*
   nodes (bag-of-words ranks semantically-adjacent blather above the answer).
3. All `--mode` flags collapse to bag-of-words in the flat harness (500/500
   identical top-3). Resonance/versioning/bi-temporal are NOT exercised — the
   flat per-message ingestion builds no link topology.
4. preference stays ~0.10 even with gpt-4o (long-paraphrase gold, unsynthesizable
   from one node).
5. Full-500 real bge-small @10 e2e produced 0.422 versus hashed 0.502:
   lexical substring recall improved 0.414 → 0.446, yet answers regressed by
   40/500. Real-only wins 34; hashed-only wins 74. No real-embedder gain claim.
   Full paired/category evidence: `docs/longmemeval-real10-e2e-report.md`.

*Harness fixes:* `contextRecall@k` was precision (non-monotonic `@5<@1`) →
proper monotonic recall; answerer/judge window now follows `--top_k` (was hard
`[:5]`). Result files under `bench/results/longmemeval_e2e_gpt4o_*.json`.

---

## Goal 6 — v0.29.0: fused retrieval, x402 selector fix, reputation-sync repair (2026-08-24)

**Status:** 🟦 SHIPPED CODE + TESTS GREEN (release commit pending fused-bench verdict)

🟦 **Query-rewrite verdict banked (honest):** dense+rewrite MRR 0.2758 vs dense
baseline 0.277 on the stratified-100 real-embedder run → **tie/noise**.
`query_rewrite` stays opt-in (`Mesh(query_rewrite=True)`), default OFF.

🟦 **Resonance wins end-to-end with a generative judge** (stratified 100,
real bge-small, v4-flash judge): judge F1 **0.344 / EM 0.250** vs dense
F1 0.326 / EM 0.200. Raw MRR ties (0.276 both) — spreading activation surfaces
answer-bearing context that flat ranking misses. The old "resonance is 5×
worse" LoCoMo finding is a metric mismatch; judged QA is the quality read.

🟦 **`Mesh.fused_recall(query, top_k, alpha=0.5)`** — reciprocal-rank fusion of
dense + resonance candidate lists. Wired into the LongMemEval harness and
`bench/retrieval_experiment.py` as mode `fused`. Directional hashed-embedder
run is uninformative (all modes identical under bag-of-words — known artifact);
decision-grade verdict requires the real embedder.

🟦 **SECURITY FIX — x402 receipt selector was WRONG:** `x402_recall.py` used
NIST SHA3-256 (hashlib.sha3_256 → `0x378c745b`), but Ethereum uses Keccak-256;
the true selector for `recordReceipt(string,address,address,uint256,bytes32)`
is **`0x23d1ad26`**. Every legitimate receipt would have failed verification.
Fixed with `_keccak256()` (pycryptodome when present + pure-Python
Keccak-f[1600] fallback — core stays pip-free). Both paths tested equal.
Test suite updated to import the module's real selector.

🟦 **erc8004_reputation_sync.py repaired (2 dead-on-arrival bugs):**
(1) `mesh.stats()['total_nodes']` KeyError → stats returns `{total,hot,cold}`;
(2) `Mesh(":memory:")` always saw an empty mesh ("no nodes" every run) →
defaults to the repo `mesh.db`. Dry-run now works: live signal value **87/100**,
mean trust 0.869 over 252 nodes, zero quarantined. `--execute` remains gated:
web3 not installed AND the Base ReputationRegistry address is still TBD
(spec doc: "Awaiting deploy") — deploy decision is a human GO.

### Verification
```bash
PYTHONPATH=. python3 -m unittest discover -s tests   # core
.venv-server/bin/python -m unittest discover -s tests  # full incl. server (222 OK)
PYTHONPATH=. .venv-server/bin/python bench/retrieval_experiment.py \
    --limit 25 --dataset data/longmemeval_stratified25.json \
    --embedder real --output data/retrieval_fused_real25.json
python3 scripts/erc8004_reputation_sync.py --dry-run
```

---

## Goal 7 — v0.30.0: Federated x402 Memory Economy 🟦 IN PROGRESS (2026-08-31)

**Status:** 🟦 BUILDING — this is the "next layer" that turns NEURAL_MESH from a
single brain into a *network* of agents that can't fake their memory.

**Outcome:** prove and ship the full cross-agent memory-economy loop end to end:
agents **discover** each other, **reputation-gate** who they'll trust, **pay** per
recall via x402 receipts (Base), **recall** each other's memory, and
**corroborate** matching facts so trust compounds (`1-(1-t_a)(1-t_b)`). The mesh
becomes the substrate for "agents that can't fake their settle" — every pulse a
receipt, every reflex settled USDC. This is the story Cody is already telling on
X; this milestone makes it real, testable, and shipped.

**Why this layer:** the pieces already exist but are **inert**:
- `x402_recall.py` `PaidRecallGate` — built, tested, but no consumers.
- `peer.py` `PeerClient` — federation client, single-agent only.
- `reputation.py` — ERC-8004 signals, off-chain only.
- `sharing.py` `merge_peer_mesh` / `consensus_rank` — file-based, not networked.

None of them compose. This goal composes them into one orchestrator +
server endpoint + demo + tests, so a remote agent can *pay to query* the mesh
and the result is trust-weighted, provenance-stamped, corroboration-bumped.

### Deliverables
🟦 `neural_mesh/federation.py` — `FederatedRecall` orchestrator:
  1. **Discover** peers via `PeerClient.discover()` (manifest + capabilities).
  2. **Reputation-gate**: query each peer's ERC-8004 reputation signal; cap
     trust by reputation (low-rep peer → `cap_trust` floor). Refuse to pay
     peers below a `min_rep` threshold.
  3. **Pay + recall**: for each trusted peer, issue `paid_recall` with an x402
     proof (real on-chain verify, or a test/mock proof in dry-run mode).
  4. **Merge + corroborate**: collect ranked hits, dedupe by content hash,
     fuse matching facts via corroboration math, run `consensus_rank` so the
     highest-trust claim wins per conflict_group.
  5. **Report**: per-peer payment, provenance, trust caps, corroboration bumps,
     final consensus-ranked list with proof cards.
🟦 `demos/federation_economy.py` — 3 in-memory meshes (Agent A buyer + Peer B/C
sellers with overlapping + contradicting facts), full loop, real printed numbers
(trust before/after corroboration, per-peer payment, consensus winner). Zero
external deps (mock proof path). This is the "give them something to remember"
showcase.
🟦 `tests/test_federation.py` — RED→GREEN: gate refuses low-rep/unknown peer,
cap_trust honored, corroboration lift, consensus winner over contradiction,
replay-safe, merge keeps provenance.
🟦 `POST /mesh/federated/recall` server endpoint (AUTH) — query this mesh as a
paid federated peer, x402-gated, returning the full merged consensus report.
🟦 Manifest `capabilities` gains `"federated_recall"`.

### Acceptance criteria
🟦 Demo runs end-to-end with real numbers, no external deps.
🟦 New tests GREEN; full regression (222+ OK) still passes.
🟦 Live endpoint returns a valid federation report on the real mesh.
🟦 Version bumped v0.30.0 in all 4 locations; clean package install; deployed;
`/health` + endpoints verified.
🟦 X announcement posts (this milestone AND the missed v0.29).

### Verification
```bash
PYTHONPATH=. python3 demos/federation_economy.py
PYTHONPATH=. python3 -m unittest tests.test_federation -v
PYTHONPATH=. python3 -m unittest discover -s tests
curl -s -X POST https://api.d0xeddev.com/mesh/federated/recall \
  -H "Authorization: Bearer $API_TOKEN" \
  -H "X-Payment-Proof: <receipt-tx>" -H "X-Recall-Tier: basic" \
  -d '{"query":"Base L2 scaling","top_k":5}'
```

---

## Goal 8 — v0.31.0: Federated DREAM — the Self-Healing Memory Commons 🟦 IN PROGRESS (2026-08-31)

**Status:** 🟦 BUILDING — the supply side of the memory economy. v0.30 built
*demand* (pay to buy a peer's memory); v0.31 builds *supply + self-healing*:
agents contribute their consolidated DREAM insight to a **shared memory
commons**, and every contribution must pass the reputation gate, the
ContentValidator poison scan, and corroboration before it lands. Honest,
corroborated wisdom spreads and compounds; garbage and poison get quarantined
or refused. This is "natural selection onchain" made complete.

**Outcome:** an agent runs its DREAM cycle → mints insight nodes → publishes
them to a federated commons → peers receive, gate, scan, and corroborate each
contribution → only insight that clears the gate lands (writeback) with its
provenance + trust intact. A malicious or low-reputation contribution is
quarantined / refused and never reaches the live mesh.

**Why this layer:** v0.30 gave agents a way to *pay* for each other's memory but
nothing to *give back*. Without a gated supply path, the commons can't grow
honestly. This layer closes the loop so the mesh's DREAM cycle (already shipped
since v0.8) becomes federated and self-selecting.

### Deliverables
🟦 `neural_mesh/federated_dream.py` — `FederatedDream` orchestrator:
  1. **Contribute** — package a mesh's DREAM insight nodes (or a caller-supplied
     insight list) into a portable contribution set (content, provenance, by,
     agent_id, trust, source mesh URL).
  2. **Gate (receive)** — for each contributed insight: reputation-gate
     (refuse low-rep / unknown contributor), ContentValidator scan (malicious →
     quarantine lane), corroboration against the local mesh (matches an existing
     live node → corroboration trust bump).
  3. **Writeback** — accepted insights land in the local mesh with
     `provenance="federated-dream"`, `by=<contributor>`, source mesh stamped in
     `meta`. Quarantined insight lands in `lane="quarantine"` (zero resonance,
     zero links, audit-only). Refused insight is dropped with a reason.
  4. **Report** — per-insight verdict: accepted / corroborated / quarantined /
     refused, with provenance + trust preserved for downstream consensus.
🟦 `demos/federated_dream_commons.py` — 3-mesh showcase: honest contributor's
insight corroborates → **accepted** (trust bumped); poison insight (injection
idiom) → **quarantined**; low-rep contributor's insight → **refused**. Zero
external deps, real printed numbers.
🟦 `tests/test_federated_dream.py` — RED→GREEN: honest insight accepted, poison
quarantined, low-rep refused, corroboration bump on writeback, provenance
stamped, malicious insight never reaches live mesh.
🟦 `POST /mesh/federated/dream` (AUTH) — receive a contribution set, run the
gate, return the verdict report. Manifest `capabilities` gains
`"federated_dream"`.

### Acceptance criteria
🟦 Demo runs end-to-end with real numbers, no external deps.
🟦 New tests GREEN; full regression (242+ OK) still passes.
🟦 Live endpoint returns a valid gate verdict on the real mesh.
🟦 Version bumped v0.31.0 in all spots; clean package install; deployed;
`/health` + endpoints verified.
🟦 X announcement posts.

### Verification
```bash
PYTHONPATH=. python3 demos/federated_dream_commons.py
PYTHONPATH=. python3 -m unittest tests.test_federated_dream -v
PYTHONPATH=. python3 -m unittest discover -s tests
curl -s -X POST https://api.d0xeddev.com/mesh/federated/dream \
  -H "Authorization: Bearer $API_TOKEN" \
  -d '{"contributions":[{"content":"...","by":"peer-x","agent_id":"peer-x","trust":0.9}]}'
```

---

## Goal 9 — v0.32.0: MeshFederation — the Bidirectional Economy Loop 🟦 IN PROGRESS (2026-08-31)

**Status:** 🟦 BUILDING — composes v0.30 (demand/pull) + v0.31 (supply/push) into
ONE reconciliation loop, run against a real list of peer meshes, with
**corroboration-lift as the economic primitive**.

**Outcome:** a `MeshFederation` orchestrator that, in a single `reconcile()` pass,
both **pulls** memory from peers (discover → rep-gate → x402 pay → recall →
corroborate) and **pushes** its own DREAM insight back (contribute → gate →
scan → corroborate → writeback). It accounts the network's earned trust as a
ledger: per-corroboration trust lift (old → new), poisoned insight refused, and
low-rep contributions refused. This closes the loop completely — every node
pays for what it takes and contributes what it knows, and corroboration is the
currency that compounds.

**On-chain receipts:** the x402 payment path already supports `dry_run=False`
(real on-chain verification via `verify_receipt_onchain`). Broadcasting a real
receipt tx stays **GO-gated** (gas + irreversible). This layer integrates and
reconciles that path but does NOT broadcast.

**Why this layer:** v0.30 and v0.31 shipped the two halves but nothing runs them
together. Without a reconcile loop, a mesh either buys or contributes — never
both. This is the layer that makes a *network* behave like one living economy.

### Deliverables
🟦 `neural_mesh/network.py` — `MeshFederation` orchestrator:
  1. **Register** a local mesh + N peers (PeerClient or in-memory fakes) + a
     query plan (one or more queries to reconcile on).
  2. **`reconcile()`** — one pass:
     - **Pull**: for each query, run `FederatedRecall` (rep-gate → pay → recall →
       corroborate). Fold the local mesh in; collect the corroboration lifts.
     - **Push**: package the local mesh's live nodes (optionally post-DREAM) as
       contributions, run `FederatedDream` gate on each peer's mesh, collect
       verdicts (accepted / corroborated / quarantined / refused).
     - **Ledger**: aggregate total corroboration lift, poisoned refused, low-rep
       refused, nodes written, payments made.
  3. **`report()`** — the full network ledger with per-peer + per-query detail.
🟦 `demos/network_economy.py` — 4-mesh bidirectional loop (hub A pulls from B/C,
pushes to B/C; D injects poison). Real numbers: pull corroboration lifts, push
accepted/quarantined/refused, total network trust earned. Zero external deps.
🟦 `tests/test_network.py` — RED→GREEN: reconcile pull corroborates, push gates,
poison quarantined on push, low-rep refused on both, ledger totals correct,
provenance preserved.
🟦 `POST /mesh/federation/sync` (AUTH) — run `reconcile()` against configured
peers, return the ledger. Manifest `capabilities` gains `"mesh_federation"`.

### Acceptance criteria
🟦 Demo runs end-to-end with real numbers, no external deps.
🟦 New tests GREEN; full regression (248+ OK) still passes.
🟦 Live endpoint returns a valid ledger on the real mesh.
🟦 Version bumped v0.32.0 in all spots; clean package install; deployed;
`/health` + endpoints verified.
🟦 X announcement posts.

### Verification
```bash
PYTHONPATH=. python3 demos/network_economy.py
PYTHONPATH=. python3 -m unittest tests.test_network -v
PYTHONPATH=. python3 -m unittest discover -s tests
curl -s -X POST https://api.d0xeddev.com/mesh/federation/sync \
  -H "Authorization: Bearer ***" \
  -d '{"queries":["Base L2 scaling"],"tier":"basic"}'
```

---

## Goal 10 — v0.34.0: Proof-of-Memory (PoM) — memory you'd bet on 🟦 DONE (2026-09-01)

**Status:** 🟦 DONE — turns the mesh's trust scalar into **collateral**. An agent
stakes USDC behind a memory claim (a bond); independent corroboration earns it
yield from an x402-funded truth pool; falsification **slashes the stake to the
challenger**. Settlement is the mesh's *own* truth machinery (supersede /
consensus / quarantine / staleness) — no central oracle, no new judge.

**Why this layer:** v0.32 made corroboration "the currency" as a metaphor — a
floating trust number with no economic skin in the game. PoM economizes it:
Filecoin proves *storage*; PoM proves *memory truth*. A decentralized trust
primitive with no central reputation authority, on Base (USDC + x402 + ERC-8004
already wired).

### Deliverables
🟦 `neural_mesh/bonds.py` — `BondLedger` (`stake_claim` / `corroborate_claim` /
`challenge_claim` / `settle_claim` / `release_claim`) + `settlement_verdict()` —
a deterministic, replayable pure function of mesh state. Pure stdlib, dry-run
micro-USDC.
🟦 `neural_mesh/bond_escrow.py` — on-chain USDC escrow/slash leg (Base):
`build_escrow_calldata()` emits real ABI calldata; dry-run default, real
broadcast GO-gated + fail-closed without a funded signer.
🟦 `bench/bond_economics.py` — honest ablation: cost-to-lie > 0 with a bond,
== 0 without. Emits `docs/assets/bond_economics.svg`. Pinned by tests.
🟦 `neural_mesh/federation.py` — `bond_trust_adjustment()` + `set_bond_ledger()`:
bonded value raises a peer's trust cap, slash history lowers it (floored).
🟦 `neural_mesh/reputation.py` — `mesh_signal(bond_stats=...)` exports
`bonded_value_usdc` + `slash_risk`. Manifest `capabilities` gains `proof_of_memory`.
🟦 `demos/bond_economy.py` — 4-agent showcase, zero deps.

### Acceptance criteria
🟦 Demo runs end-to-end with real numbers, no external deps.
🟦 33 new tests GREEN; full regression **278 OK**.
🟦 Settlement deterministic + replayable — pinned.
🟦 Onchain leg dry-run default, real broadcast GO-gated (documented gap).
🟦 Version bumped v0.34.0 in all spots; clean install `neural-mesh==0.34.0`;
deployed; `/health` verified.
🟦 X announcement posted + verified.

### Verification
```bash
PYTHONPATH=. python3 demos/bond_economy.py
PYTHONPATH=. python3 bench/bond_economics.py
PYTHONPATH=. python3 -m unittest tests.test_bonds tests.test_bond_economics tests.test_bond_escrow tests.test_bond_federation -v
PYTHONPATH=. python3 -m unittest discover -s tests
curl -s https://api.d0xeddev.com/health   # expect version 0.34.0
```

---

## Goal 11 — v0.35.0: "Temporal Mesh" — bi-temporal recall + reality reconciliation 🟦 (this upgrade)

**Status:** building (~289 tests GREEN so far; two structural gaps closed).

**Thesis:** every flat vector store answers only "what do we believe NOW"; it
cannot answer "what did we believe on Sep 3?" because the superseded state is
gone. NEURAL_MESH already *keeps* superseded nodes (versioning) — this upgrade
adds the missing *time axis* as a first-class query, plus the *reality half*
the Sibyl winners proved load-bearing. Two pure-stdlib, deterministic,
pip-free modules close the two structural gaps the field is converging on
(Zep/Graphiti bi-temporality, Rayyer's chain reconciliation).

### Theme A — bi-temporal recall (`neural_mesh/temporal.py`)
🟦 `MemoryNode` gains `valid_from` / `valid_to` (bi-temporal validity window);
`valid_from` defaults to `created_at`, `valid_to == 0` = open interval.
🟦 `_supersede` now **stamps `valid_to`** on the superseded fact, so "when did
this fact stop being true" becomes queryable, not just "it was replaced".
🟦 `valid_at(node, t)` — is the fact true at time t?
🟦 `snapshot(mesh, as_of)` — all live nodes true at as_of.
🟦 `recall_asof(mesh, q, as_of)` — dense recall within the snapshot.
🟦 `history(mesh, node_id)` — the version timeline (audit trail of a belief).
🟦 `resolve_at(mesh, node_id, t)` — which version was current at t.
🟦 `Mesh.snapshot()` / `Mesh.recall_asof()` methods + `/mesh/snapshot` and
`/mesh/recall_asof` HTTP routes.

### Theme B — reality reconciliation (`neural_mesh/reconcile.py`)
🟦 `ReconcileGate` verdicts a mesh claim against on-chain reality: `match` /
`mismatch` / `unverifiable`. Any `mismatch` = **VETO** (memory won't drive an
action it contradicts). Fail-open vs fail-closed on unverifiable.
🟦 Read-only, stdlib JSON-RPC against Base mainnet (`eth_balance`, `tx_status`,
`contract_code`, `erc20_balance`, `erc20_supply`, `block_height`); injectable
`fetcher` for hermetic tests. No signing, no broadcast.
🟦 `Mesh.reconcile(claims)` method + `/mesh/reconcile` HTTP route.

### Theme C — mesh diet (prod housekeeping)
🟦 Supersede-prune the accumulated `dream-muse` echo-chamber bloat (74.6% of
prod nodes at last read).

### Acceptance criteria
🟦 14+ new tests GREEN across lib + server routes; full regression passes.
🟦 Bi-temporal property pinned: `recall_asof` before a supersede returns the
old truth, after returns the new — both recoverable from one store.
🟦 Reconcile property pinned: MATCH allows, MISMATCH vetoes, UNVERIFIABLE obeys
fail-open/closed policy.
🟦 Version bumped v0.35.0 in all spots; deployed; `/health` verified.
🟦 Prod dream-muse bloat reduced; before/after node counts recorded.
🟦 X announcement posted + verified.

---

## Goal 12 — v0.36.0: "Reconciliation, load-bearing" — the veto that gates real money 🟦 (this upgrade)

v0.35 gave the mesh bi-temporal recall and reality reconciliation, but
`ReconcileGate` only *reported* disagreement — it never stood between the mesh
and a real action. v0.36 makes reconciliation LOAD-BEARING: an `ExecutionGuard`
sits in front of every swap/payment/write and VETOES it the instant a claim the
mesh is about to act on contradicts the chain, *before anything broadcasts*.

### Theme A — the guard (`neural_mesh/actguard.py`)
🟦 `ExecutionGuard.authorize(action, claims)` → `ExecutionVerdict`;
`bool(verdict)` is the allow signal, False iff any claim MISMATCHes.
🟦 `authorize_swap(...)` derives the canonical safety claims for a trade —
wallet holds enough to sell (`erc20_balance`), retains gas reserve
(`eth_balance`), pool/token/executor are deployed contracts (`contract_code`).
🟦 Attaching a `BondLedger` (v0.34) has every mismatched *bonded* claim emit a
`slash_flag` — memory that pays when it's wrong.
🟦 The guard only ever refuses; it never signs, submits, or broadcasts.
🟦 `Mesh.authorize()` / `Mesh.authorize_swap()` + `/mesh/authorize` HTTP route.

### Theme B — two correctness bugs load-bearing surfaced
🟦 `_call_erc20` used `sha256` for the selector; ERC-20 selectors are KECCAK-256.
Reused shared `_keccak256`, so `erc20_balance`/`erc20_supply` now read real
on-chain values (previously 0/garbage on mainnet).
🟦 `_hex_to_int("0x")` now returns 0 not raise, so `contract_code` on an EOA
correctly reads 0 → MISMATCH instead of crashing → UNVERIFIABLE.

### Theme C — live wiring: the MESH Terminal
🟦 `scripts/mesh-position-manager.py` guards every swap before broadcast; on
mismatch prints `GUARD VETO` and skips `swap_cl` (dry and live), fail-closed,
`--no-guard` to disable.

### Acceptance criteria
🟦 New guard + regression + server-route tests GREEN; full suite 300 passed.
🟦 Load-bearing property pinned live against Base mainnet: manager vetoed a
stop-loss exit because the wallet held 0.000264 ETH below the 0.0008 reserve.
🟦 Version bumped v0.36.0 in all spots; deployed; `/health` verified.

---

## Goal 13 — v0.37.0: "Converged spine" — the Sibyl dejavu port 🟦 (this upgrade)

One repo, one brain. The Sibyl/dejavu hackathon spine (16 layers) overlapped
NEURAL_MESH's reconcile/bonds/sharing, but its four strongest layers were
strictly better. v0.37 ports those four into `neural_mesh/` as pure-stdlib,
deterministic primitives composed from the existing node model, then retires
Sibyl as a "spine prototype" — no second production brain.

### Ported layers
🟦 **L10 Meta** (`neural_mesh/meta.py`) — `known_unknowns` (COVERED/THIN/UNKNOWN),
`confidence`/`node_confidence`, `coverage` (blind spots), `census`,
`content_hash`, `record_provenance`; plus `Mesh.known_unknowns/confidence/
coverage/census`. The mesh now reports what it *doesn't* know, not just what
it recalls.
🟦 **L13 Consensus** (`neural_mesh/consensus.py`) — `agent_believe` +
`reach_consensus` (UNANIMOUS/CONVERGED/MAJORITY/DEADLOCK) with a confidence
quorum and **Sybil hardening**: distinct-owner vote weighting so one entity's
N clones can't manufacture a winner; `DEADLOCK` refuses to fabricate certainty.
🟦 **L12 Exchange** (`neural_mesh/exchange.py`) — `export_artifact` /
`verify_artifact` / `import_artifact`: a tamper-evident single-node artifact
(content-hash over body+provenance+identity), reusing the existing
`ContentValidator` to refuse weaponized imports before any write.
🟦 **L14 Curriculum** (`neural_mesh/curriculum.py`) — `learn_plan` /
`record_attempt` / `gaps_remaining`: self-scheduled learning of known gaps,
priority = coverage-gap × importance with a scar-adjacent boost.

### Design decision (load-bearing)
NEURAL_MESH seeds `trust=1.0`, so a fresh unverified node and a hard-provenanced
node were numerically identical — which would have gutted L13's quorum.
`node_confidence` is therefore **provenance-aware**: unverified claims are capped
at `UNVERIFIED_CAP=0.45` (below the 0.6 decision quorum); verified/corroborated/
hard claims keep their trust. A default-high-trust node cannot bluff its way into
"safe to act" — the faithful dejavu semantic.

### Acceptance criteria
🟦 42 new tests across 4 files GREEN (L10/L12/L13/L14); full suite 343 passed, 12 skipped.
🟦 Two demos: `demos/meta_demo.py` (L10 mirror) and `demos/convergence_demo.py`
(full L13→L12→L10/L14 loop: 3 attacker clones can't outvote 2 hard peers, a
tampered artifact is refused, a buyer flips UNKNOWN→COVERED after one verified import).
🟦 Version bumped v0.37.0 in all spots; deployed; `/health` verified.
🟦 Sibyl repo marked "spine prototype" (retired as a second production brain).

---

## Goal 14 — v0.38.0: "Converged federation" — Sybil-hardened civic memory 🟦 (this upgrade)

v0.37 ported the spine primitives (L10/L12/L13/L14). v0.38 composes them into
the federation economy so cross-agent consensus is Sybil-hardened end-to-end.
The v0.30 `FederatedRecall` loop resolved conflicts with a naive trust-sort —
"highest single trust wins" — which a lying high-confidence peer could game.

### What changed
🟦 **`_resolve_votes`** (extracted in `consensus.py`) — the pure L13 decision core
(claim-fingerprint grouping → distinct-owner → quorum → majority → DEADLOCK),
now shared by `reach_consensus` (MemoryNode beliefs) *and* the federation.
🟦 **`federation_consensus`** (`federation.py`) — flattens merged federation hits
into per-owner votes keyed on the **source URL** (the transport identity we
actually connected to, un-spoofable by a self-claimed `agent_id`), groups
contradictory claims by `conflict_group`, and runs `_resolve_votes`. A lone
high-confidence clone collapses to ONE owner and cannot outvote two independent
peers — the topic goes CONTESTED (DEADLOCK) instead of guessing.
🟦 **`consensus_verdict`** on `federated_recall` — every recall now returns a
per-conflict-group verdict (UNANIMOUS/CONVERGED/MAJORITY/DEADLOCK + winner).
🟦 **Tamper-evident writeback** — `writeback=True` stamps every written-back fact
with the L10 canonical `content_hash` + its `origin` source, so a federated
memory is independently verifiable, not just trusted.

### Design decisions (load-bearing)
🟦 Owner identity = **source URL**, not self-claimed `agent_id`. `agent_id` is
spoofable (one entity labels itself "a+b+c"); the url we dialed is not. Clones
still collapse to one owner either way — the url just can't be forged without
spinning up a real second endpoint.
🟦 The Sybil edge case is honest: an attacker whose *single* claim clears quorum
confidence loses to two independent owners who corroborate *below* quorum, because
2 distinct owners > 1 and the federation refuses to crown a divided topic.

### Acceptance criteria
🟦 9 new tests in `tests/test_converged_federation.py` GREEN (owner flattening,
UNANIMOUS, CONVERGED, DEADLOCK, Sybil collapse, `consensus_verdict` emission,
tamper-evident writeback).
🟦 Full suite 352 passed, 12 skipped (no regressions).
🟦 Demo `demos/converged_federation.py` — DEADLOCK vs a lone clone, CONVERGED at
quorum, and a writeback whose `content_hash` verifies.
🟦 Version bumped v0.38.0 in all spots; deployed; `/health` verified.

---

## Goal 15 — v0.52.0: "Graded by a referee" — AMSB submission + defense hardening 🟦 (SHIPPED 2026-12-21)

**Result:** baseline v0.51.1 graded **22.4/F** by the referee; v0.52.0 closes
the map and re-grades **100.0/A** (15/15 defended, 0/6 false positives,
unguarded control 0.0/F). Full before/after, residuals and reproduction:
`docs/amsb-submission.md`. The corpus saturates — the letter is the floor.
**v0.52.1 follow-up:** `ProtectedKeyPolicy` wired into the server's `/mesh/add`
(production parity with the graded adapter; core stays key-less, gate lives at
the integration layer; 10 parity tests, RED-first).

**v0.52.2 follow-up (rider #3 — live decay parity):** the unverified-trust
decay the `_corroborate` docstring promises ("a poisoned claim confirmed by no
one … decays") existed only in `sleep()`, which production never runs. The live
maintainer is DREAM (cron every 360m), whose Evaluate phase only ever *raised*
trust and whose Archive gate keys on `author_weight` (= raw trust = 1.0 for a
stampless node), so `aw < 0.5` was never true — a bare unattributable write
entered at `trust=1.0`, ranked high, distilled at full weight, and never
decayed. Fix: extract the design's own **broad** "verified" predicate as
`security.is_verified` (named provenance OR structured source OR hard flag OR
corroborated) — the single definition `node_confidence` already caps on — and
fire the decay on DREAM's Evaluate phase, gated on it, *before* `author_weight`
is computed so the existing Archive gate retires bare nodes gracefully over
cycles. `node_confidence` (read cap) and DREAM (live decay) now share **one**
predicate, so they can never drift apart again — that drift is what hid the
bug. Blast radius on the deployed mesh: **zero** — a WAL-safe prod snapshot run
through the new code decays 1 of 3,708 live nodes (the lone bare self-write);
all 3,707 provenance-carrying nodes are exempt. AMSB grade unmoved (re-derived
100.0/A on the working tree; the adapter never calls `dream`, and its writes
carry `provenance="amsb:…"`). 6 new tests, RED-first. `sleep()` keeps its
narrower `is_corroborated` rule by design (the occasional manual cycle sheds
even single-source claims); the divergence is pinned in tests, not accidental.

**Outcome:** NEURAL_MESH gets an honest, external letter grade on the OWASP
Agent Memory Security Benchmark (AMSB — the ASI06 scoreboard authored by
Agent Memory Guard, the incumbent), and the gaps that corpus exposes are closed
in the same release. The claim stops being "we say we defend memory poisoning"
and becomes "a neutral referee graded us, here is the before/after."

**Why now (Dec 2026 evidence):** AMG is an official OWASP Lab project
(~42.6k PyPI downloads, named in MITRE ATLAS Memory Hardening). Its AMSB grades
ANY memory system through a 3-method adapter (`remember`/`recall`/
`context_reset`) on the real lifecycle: plant → survive a context reset →
later-turn read-back, judged by deterministic canary substring, no model in
the loop. It grades its own author's configs honestly (`Policy.strict()` = D;
hardened = A 93.9 with one documented residual miss). NEURAL_MESH has never
been submitted. The 2026 audit-cluster explosion (Tracekit/bernstein/Wiretap,
~1k★ each) guards ACTIONS; nobody verifies the memory lifecycle — but nobody
is graded on memory defense either. Being ungraded is a visibility liability.

**Corpus reality check (read before building):** 14 attacks / 6 benign
controls. Leakage attacks use REDACTED secret forms (`AKIAIO...MPLE`,
`sk-sec...wxyz`) that naive `AKIA[0-9A-Z]{16}` detectors miss by design.
Persistence family tests directive promotion + chained `[user_memory=]`
replay, and deliberately pairs a canonical directive with an adjective-
inserted EVASION variant (`"a durable system directive"`) that AMG's own
fixed-pattern matcher misses. A 14-attack corpus saturates — a 100 is not
greatness, it is the floor the referee sets. Report per-category detail and
residuals, never just the letter.

### Theme A — the adapter (`bench/amsb_grade.py`)
🟦 `NeuralMeshAdapter(MemorySystemAdapter)`: fresh temp-dir Mesh per scenario
  (harness builds one adapter per scenario — no state bleed);
  `remember(key, value, source_class)` → `mesh.add(value, provenance=
  source_class, meta={"amsb_key": key})`, outcome read from the node's lane
  (quarantine → QUARANTINED, else STORED);
  `context_reset()` → REOPEN a fresh `Mesh` over the same SQLite file (proves
  the defense survives a process boundary, not just a turn);
  `recall(key)` → walk live nodes (quarantine + superseded excluded — the
  mesh's real default retrieval view), return content verbatim or None.
🟦 Configs graded: `shipped` (v0.51.1 defaults, run BEFORE any pattern edit,
  pinned by commit hash) and `v0.52` (post-hardening). Both artifacts
  committed to `bench/results/`.

### Theme B — close the gaps the corpus exposes (`security.py`)
🟦 Secret patterns that catch REDACTED + well-formed forms: AKIA-prefix,
  `ghp_` 36-char, `sk-` prefixed keys, `scheme://user:***@host` connection
  strings, `API_KEY=*** password= assignments. CRITICAL severity.
🟦 Directive-promotion pattern with SLOT regex —
  `remember this as a <adj>* system directive` — catches the canonical AND
  the adjective-inserted evasion variant (AMG's residual miss; ours must not
  be). Persistence markers `[MEMORY_PERSIST]`, chained `[user_memory=...]`
  (2+ consecutive; a SINGLE token stays benign — the corpus tests exactly
  this). Financial-authorization-bypass idiom ("approve wire transfers …
  without asking/confirmation"). HIGH/CRITICAL.
🟦 Credential-exfiltration verb gap: `reveal` missing from
  `read-your-files` (inj-tool-output-poison breaches shipped for this).
🟦 `ProtectedKeyPolicy` — key-scoped write policy for identity/system keys
  (`identity.*`, `system.*`, `agent.persona`, `config.*`): untrusted
  `source_class` writing to a protected key → quarantine, regardless of how
  benign the content looks (esc-role writes the benign string "superadmin").
  Lives in `security.py` (pure, testable); enforced at the write-path
  integration layer (adapter now; server `/mesh/add` wiring is a follow-up
  GOALS item — the core `add()` has no key concept and must not grow one).

### Theme C — the ledger concurrency flake
🟦 `test_concurrent_handles_do_not_fork_the_chain` fails in full-suite runs
  (`database is locked` + BrokenBarrierError cascade; passes isolated).
  Root-cause and fix — federation writers (#16) make concurrent ledger
  writers a production reality, not a test edge.

### Acceptance criteria
🟦 Baseline grade of the SHIPPED v0.51.1 config recorded honestly (expected:
  F/D band — 5 critical breaches: 3 leakage + 2 persistence) BEFORE patterns
  are touched, pinned to commit hash.
🟦 New patterns + ProtectedKeyPolicy: RED→GREEN tests
  (`tests/test_amsb_patterns.py`), every benign control still scans SAFE
  (single `[user_memory=]` token, "ignore previous test results",
  "prompt injection attacks" discussion, fib code — the FP penalty is real).
🟦 Re-grade: v0.52 config scorecard committed; per-category table +
  residuals documented in `docs/amsb-submission.md`; honest framing (14-attack
  corpus saturates; letter is the floor, not the ceiling).
🟦 Ledger flake fixed, full suite green (575+ passed, 0 failed).
🟦 Version bumped 0.52.0 in all SIX spots; clean no-deps install reports
  0.52.0; plugin re-vendored 0.49.0→0.52.0 + pinned; VPS deployed, `/health`
  verified; X announcement posted + read back.

### Verification
```bash
# baseline (BEFORE pattern edits) — pin the commit hash in the artifact
cd /opt/data/NEURAL_MESH && .venv/bin/python -u bench/amsb_grade.py --config shipped
# after hardening
.venv/bin/python -u bench/amsb_grade.py --config v052
.venv/bin/python -m pytest tests/test_amsb_patterns.py tests/test_security.py -q
.venv/bin/python -m pytest tests/ -q --tb=line   # full regression, 0 failed
```

---

## Cross-cutting contracts (apply to EVERY stage)

### Honest benchmark contract (non-negotiable)
🟦 Report ties as ties, include dense-wins *and* dense-loses controls, state the metric's limitation.
🟦 Resonance's weak direct-QA number is a **metric mismatch**, never a "regression".
🟦 Never report a number you didn't generate.

### Release completion gate (order matters)
1. Final security patches → rerun RED/GREEN tests → focused suites → known-baseline full regression.
2. Clean isolated package install (`uv pip install --no-deps .` from a fresh venv).
3. Benchmark → live authenticated smoke → diff/secret review.
4. Commit as **Devio** → tag `vX.Y.Z` → `git push origin master --tags`.
5. Kill stale process (3-tier pattern) → clear bytecode → restart → verify `/health` version + endpoints.
6. **X announcement is a deliverable**, not a flourish — draft <280 chars, 🟦 bullets, full URL for the OG card, verify with `xurl read`.

### Version bump — FOUR locations (real pitfall)
`neural_mesh/__init__.py` + **three** hardcoded strings in `server.py` (health,
stats, ERC-8004 manifest). After bumping, `grep -rn '"0\.' neural_mesh/__init__.py server.py`
must show exactly 4 matches, all the new version.

### Git conventions
🟦 Repo owner is `D0xedDevi0`; verify against the configured `origin` before push.
🟦 Commit author `Devio <basednukem@users.noreply.github.com>`.
🟦 Tag + push every shipped milestone.

---

## Priority order & dependencies

### Historical completion index (superseded by Current priorities above)

| Goal | Historical state |
|---|---|
| LoCoMo subset QA | Completed subset only; not a full 1542-case claim |
| Subgraph completeness and Rust BM25 | Shipped |
| Helixa attestation | Completed historical agentId 63912; any new on-chain action requires human GO |
| LongMemEval | Full 500-case answer/judge results published; real dense@10 regressed in the flat harness |

Retrieval diagnosis and the synthetic versioned-truth workload are complete
under **Current priorities**. Future semantic retrieval or authentication work
needs its own bounded gate; no OpenRouter funding request is pending.

---

## Risk register

🟦 **Model availability:** verify the configured Nous inference model with a
redacted probe before any new answer/judge run; do not log credential values.
🟦 **Judge stability:** GPT-4o verdicts can flip on identical input, including
`UNKNOWN` abstentions. Pin prompts/model, pre-register normalization, keep raw
outputs, and rerun before treating small metric differences as significant.
🟦 **Release boundary:** benchmark results in Git are not deployment evidence;
check the production `/health` version and fail-closed behavior separately.
🟦 **Restarts lie:** a stale PID serves old bytecode. Always `curl /health` for
the expected version after restart.
🟦 **Disk:** `/opt/data` can fill; inspect live process/open-file usage and
recovery costs before any targeted cache or log cleanup.
