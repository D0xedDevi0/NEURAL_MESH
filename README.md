<p align="center">
  <img src="docs/assets/neural-mesh-banner.svg" alt="NEURAL_MESH — self-organizing, self-forgetting agentic memory mesh" width="100%">
</p>

<p align="center">
  <img src="docs/assets/pixel-brain.png" alt="NEURAL_MESH pixel brain" width="220">
</p>

```text
 _   _  _____ _   _______  ___   _      ___  ___ _____ _____ _   _
| \ | ||  ___| | | | ___ \/ _ \ | |     |  \/  ||  ___/  ___| | | |
|  \| || |__ | | | | |_/ / /_\ \| |     | .  . || |__ \ `--.| |_| |
| . ` ||  __|| | | |    /|  _  || |     | |\/| ||  __| `--. \  _  |
| |\  || |___| |_| | |\ \| | | || |____ | |  | || |___/\__/ / | | |
\_| \_/\____/ \___/\_| \_\_| |_/\_____/ \_|  |_/\____/\____/\_| |_/
```

> **Stop dumping memory into a flat file that grows until it breaks.**
> NEURAL_MESH is the neural-mesh brain for agents: typed memory, a self-linking
> topology, resonance retrieval, hot/cold lanes, a sleep cycle that forgets on
> purpose, and versioned truth. Light enough for a tiny container, deep enough
> to share across agents. 🟦

**Repo:** `github.com/BasedNUKEM/NEURAL_MESH` · **Status:** LIVE · **Latest:** [v0.39.0 — Rust-accelerated resonance](https://github.com/BasedNUKEM/NEURAL_MESH/releases) · **License:** MIT

---

## ⚡ TL;DR — why you're here

| Pain | Flat memory (Mem0 / vector DB) | NEURAL_MESH |
|---|---|---|
| Fact updates | old + new both retrieved → agent acts on **stale** truth | `supersedes` link → old fact skipped → **current only** |
| Memory types | one pile, one cosine | 5 typed lanes, filterable |
| Related memories | lonely singleton hit | resonance → the **cluster** |
| Big tool output | 200 KB eats context | `mesh://` pointer, **36 bytes** |
| Old/weak memories | accumulate forever | sleep → **prune on purpose** |
| **Trust a memory** | no way to tell whether a stored fact was rewritten after it was written | append-only **provenance ledger** → `verify` proves who asserted it and what changed since |
| Query speed | — | Rust hot path: **1.192–1.395× faster**, exact parity (4 runs on a contended shared 8-core AMD EPYC container, `--repeats 7`; [audit](docs/reproduction-report-2026-10-07.md)). The earlier 1.63× may reflect a quieter host. |

---

## 🧠 Why this exists

We kept hitting the same wall in production agents (Hermes, Sibyl, Tony-Simons
setups, Base agent infra):

- 🟦 **Memory always full** — a flat `MEMORY.md` grows unbounded; context compression silently degrades what the agent "remembers."
- 🟦 **No memory *types*** — an episode (a deploy failed) and a fact (user is in KL) get dumped in the same pile and retrieved by the same cosine search.
- 🟦 **Stale truth** — when a fact updates (Maya's editor was Vim → is now Neovim), flat vector search keeps *both* embeddings and returns both. The agent acts on the old one.
- 🟦 **Big output in context** — a 200 KB log dump eats the whole window.

`NousResearch/hermes-agent` opened the door. NEURAL_MESH is the fork-shaped
answer: a memory substrate that organizes itself, forgets on purpose, and serves
only what's *current and relevant*.

---

## 🕸️ The thesis (what makes it different)

```
                 ┌──────────────────────────────────────────┐
   agent  ─────► │   INGEST  (typed write)                  │
                 │   semantic | episodic | procedural |     │
                 │   sensory | prospective                   │
                 └───────────────┬──────────────────────────┘
                                 │ auto-link by meaning
                                 ▼
        ┌────────────────────────────────────────────────────────┐
        │  MESH  (memory nodes self-link into a graph)            │
        │                                                          │
        │   ◉ semantic      ◉ episodic        ◉ procedural        │
        │      │  ╲           │  ╲              │                 │
        │      │   ╲──link─────┘   ╲──link───────┘                 │
        │      ▼                ▼                ▼                 │
        │   ◉ prospective   ◉ sensory        (supersedes ▸)       │
        │                      │                                  │
        │            HOT lane  │  consolidation bus   COLD lane   │
        └──────────────────────┼──────────────────────────────────┘
                               │  SLEEP: replay → strengthen → prune
                               ▼
                 RESONANCE retrieval (query seeds nodes,
                 activation spreads to linked neighbours w/ decay)
                               │
                               ▼
                 only CURRENT + RELEVANT memories → context
```

1. 🟦 **Five memory types, handled separately.** `semantic`, `episodic`, `procedural`, `sensory`, `prospective` (intentions/futures, not just the past). Retrieval can filter by type so a deploy log never dilutes a user fact.
2. 🟦 **Mesh topology, not a list.** Each node auto-links to its nearest neighbours (HippoRAG-style hippocampal indexing). Meaning lives in the *edges*.
3. 🟦 **Resonance retrieval (the differentiator).** A query seeds nodes; activation spreads across links with decay and re-ranks by relevance + recency + trust. You get the cluster, not a lonely singleton.
4. 🟦 **Hot / Cold lanes + sleep.** Short-term traces live `hot`; a consolidation bus moves durable knowledge `cold`. The **sleep cycle** replays, strengthens, and **prunes** weak/aged/low-trust traces — memory that forgets on purpose.
5. 🟦 **Versioning / no stale truth.** `supersedes` links soft-archive old facts. Retrieval skips them. The agent only ever sees *current* truth.
6. 🟦 **Pointer protocol.** Big tool output is stored externally; context receives a `mesh://…` pointer (36 bytes instead of 200 KB).
7. 🟦 **Cross-agent ready.** Provenance, trust, and a portable `.mesh` interchange let meshes be shared and merged.

---

## 🟦 v0.49.0 — curation in, context out (2026-11-25)

Two gaps, both measured, neither about retrieval speed:

- **Facts were never written down.** Stock mesh: 0–5% hit@5 on 20 real ops
  questions. Same mesh with curated facts: 90%. Ingest was the bottleneck.
- **Injected context had one shape.** Every hit was "first 400 chars", so an
  answer past char 400 was silently gone.

New in this release:

- `neural_mesh/curate.py` — deterministic **ADD / UPDATE (supersedes) / NOOP /
  QUARANTINE** with a trust guard and a restatement check that will not let a
  harmless rephrase overwrite the stored wording.
- `neural_mesh/tiers.py` — **L0 gist / L1 brief / L2 full**, allocated by rank
  under a hard budget; depth degrades, the memory does not disappear.
- `neural_mesh/fence.py` — **DATA_ONLY fencing** with per-item provenance, so a
  poisoned memory reads as data instead of instruction.
- Hermes plugin: `mesh_curate` tool, `mesh_recall detail=`, fenced prefetch, and
  compression/session-end hooks now curate facts instead of storing blobs.

Measured (`bench/curation_bench.py`, no LLM): curation 17/17 labelled cases;
short facts flat-400 **281** vs tiered **641** chars (flat wins, and we say so);
long notes 880 chars with the answer at offset 726 — flat-400 **0/8**, tiered
**8/8**, 26% fewer chars. Evidence and honest limits:
[`docs/v049-curation-and-context.md`](docs/v049-curation-and-context.md).

## ⚡ v0.21.0 — Rust-accelerated resonance (the newest hotness)

Resonance query scoring now runs an optional **Rust/PyO3 hot path** in production
while keeping the pure-stdlib Python backend as an automatic fallback.

```python
from neural_mesh import Mesh

m = Mesh("mesh.db")                    # auto: rust when available, else python
m2 = Mesh("mesh.db", resonance_backend="rust")    # pin it
m3 = Mesh("mesh.db", resonance_backend="python")  # deterministic fallback
```

- 🟦 **Exact parity, not "close enough"** — parity tests prove identical ranked hits across backends
- 🟦 One **abi3** `.so` runs on any Python ≥ 3.9 — dev and prod, no rebuilds
- 🟦 `/health` reports the active backend; pin with `NEURAL_MESH_RESONANCE_BACKEND` for transparent ops + rollback
- 🟦 Reproduce: `PYTHONPATH=. python3 bench/rust_resonance_bench.py --nodes 5000 --repeats 7`

<p align="center">
  <img src="docs/assets/bench-headline.svg" alt="Headline benchmarks: current-truth versioning 100% vs 16.7%, Rust 1.63x faster with exact parity" width="100%">
</p>

---

## 🛠️ Install

Zero dependencies to run the core + demo:

```bash
git clone https://github.com/BasedNUKEM/NEURAL_MESH
cd NEURAL_MESH
python -m neural_mesh.demo          # pure stdlib, no pip needed
```

Optional: real embeddings (dense vectors, no torch — uses `fastembed`/ONNX):

```bash
python -m venv .venv && .venv/bin/pip install fastembed
PYTHONPATH=. .venv/bin/python -c "from neural_mesh.core import Mesh, MemoryType
from neural_mesh.embed_real import RealEmbedder
m = Mesh(embedder=RealEmbedder())"
```

Or install it as a package:

```bash
pip install neural-mesh             # pure-stdlib core; extras optional
```

---

## 🚀 Quickstart

```python
from neural_mesh.core import Mesh, MemoryType

m = Mesh()  # sqlite, local, in-memory by default

# 1. write by TYPE
m.add("User Cody is in Kuala Lumpur.", MemoryType.SEMANTIC, provenance="chat")
m.add("Deploy failed: Vercel blocked unknown git author.", MemoryType.EPISODIC, provenance="log")
m.add("Run validate, then gh workflow to ship.", MemoryType.PROCEDURAL, provenance="skill")
m.add("Refactor memory module before launch.", MemoryType.PROSPECTIVE, provenance="user")

# 2. resonance recall — surfaces the cluster, not one match
for n in m.recall("how do I ship the deploy?"):
    print(n.type.value, n.content)

# 3. versioning — update a fact, old one auto-archives
old = m.add("Maya's editor is Vim.", MemoryType.SEMANTIC)
m.add("Maya's editor is Neovim.", MemoryType.SEMANTIC, supersedes=old.id)
# recall("what editor does Maya use?") -> Neovim only. Vim is gone from results.

# 4. sleep — prune + reflect
m.sleep(reflect_fn=lambda nodes: ["insight: deploys need a known git author"])

# 5. bulk ingest — batched embedding for large corpora (e.g. LoCoMo)
m.add_many(sentence_list, type=MemoryType.SEMANTIC, autolink=False)
```

---

## 🔄 Integrated lifecycle (v0.19)

The four core primitives run as one inspectable production cycle:

```python
from neural_mesh import MemoryLifecycle, MemoryType, Mesh

brain = MemoryLifecycle(
    Mesh("mesh.db"),
    pointer_root="runtime/pointers",
    pointer_threshold=8_192,
)

report = brain.cycle(
    huge_tool_output,
    query="what happened during deploy?",
    label="deploy-log",
    type=MemoryType.EPISODIC,
    mode="fact",  # dense-heavy hybrid; use "associative" for resonance
)
```

The flow is **pointer-safe ingest → routed retrieval → hot/cold consolidation →
sleep/replay/prune**. Payloads above the threshold stay outside model context;
the mesh stores a searchable preview plus `mesh://…` pointer metadata. Use
`mode="fact"` for direct lookup and `mode="associative"` when graph spreading is
the desired behavior. The REST equivalent is `POST /mesh/cycle`. Every retrieval
mode also accepts `lane="hot"`, `lane="cold"`, or `None` (all live lanes).
Maintenance can run as lightweight `mode="sleep"` or enriched `mode="dream"`;
both consolidate lanes first.

---

## 🌐 REST server (Flask, port 4021)

`server.py` exposes the full mesh API — including the new authenticated ops:

```
GET  /health                    — node count + version + resonance_backend
POST /mesh/add                  — {content, type?, source?, by?}
POST /mesh/recall               — {query, top_k?, mode?, lane?}
POST /mesh/cycle                — full ingest→retrieve→consolidate→sleep cycle
POST /mesh/dream                — {muse?: "template"|"llm"|false}
POST /mesh/sleep                — {mode?: "sleep"|"dream"} → maintenance report
POST /mesh/consolidate          — lane consolidation
POST /mesh/pointer              — big output → mesh:// pointer
POST /mesh/pointer/summary      — bounded pointer stats
POST /mesh/export               — {path?} → .mesh JSONL
POST /mesh/merge                — {path, policy?} → cross-agent merge
POST /mesh/stamp                — {node_id, agent_id, aura_score?, verified_handle?}
GET  /mesh/public?q=&limit=N    — searchable public feed
GET  /mesh/stats                — node count + provenance breakdown
POST /mesh/answer               — {query, context_chunks[]} → extractive reader
POST /mesh/recall-proof         — {query, top_k?, mode?} → recall + proof cards
POST /mesh/answer-proof         — {query, top_k?, mode?} → answer + citations + proof cards
```

🟦 **Server hardening (v0.12+):** mutating endpoints can require
`NEURAL_MESH_API_TOKEN` (`Authorization: Bearer ***` or `X-API-Key`),
import/export paths are constrained under `NEURAL_MESH_SAFE_IO_DIR`, requests
are rate-limited, JSON bodies are capped, CORS is denied unless
`NEURAL_MESH_CORS_ORIGINS` is set, and the dashboard escapes mesh content before
rendering. Intended as a local/dev wrapper unless deployed behind a real
production gateway.

> **Live 3D brain:** <https://api.d0xeddev.com/brain> — an interactive
> digital-brain visualization of the production mesh (drag to orbit, hover
> nodes), with full Open Graph/Twitter card metadata for social link previews.

> Run it: `.venv-server/bin/python server.py` (port 4021), then
> `curl -X POST http://localhost:4021/mesh/dream -H "Content-Type: application/json" -d '{"muse":"template"}'`

---

## 🧩 Agentic builder kit

Built by agents, for agents. Here's the orientation an agent (or human) needs:

### Read this first
- 🟦 **`AGENTS.md`** — the 2-minute orientation for AI agents dropped into this repo (conventions, gotchas, commands). Read it before editing.
- 🟦 `brainstorm.md` — design notes / decisions log.
- 🟦 `docs/launch_post.md` — public launch copy + release notes.

### Plug NEURAL_MESH into your agent
```python
# Hermes / Claude Code / any Python agent — drop-in memory layer
from neural_mesh import Mesh, MemoryType

memory = Mesh("~/.agent/memory.db")

def remember(content, type=MemoryType.SEMANTIC, **kw):
    return memory.add(content, type, **kw)

def remember_episode(tool_output, query):
    # big output never hits context — pointer protocol handles it
    return memory.cycle(tool_output, query=query, label="tool-output")
```

### Share memory across agents
```python
from neural_mesh import Mesh, export_mesh, import_mesh, merge_peer_mesh, PeerPolicy

export_mesh(agent_a, "a.mesh")                                   # portable JSONL
import_mesh("a.mesh", agent_b)                                   # re-embeds locally
merge_peer_mesh(agent_b, "a.mesh", "agent_a", policy=PeerPolicy(trust=1.0))
# corroboration fuses duplicates · consensus keeps both sides · trust capping
```

### CLI
```
neural-mesh info          # version, backend, embedder
neural-mesh rust-info     # rust extension status + functions
neural-mesh export|import|merge | benchmark
neural-mesh sleep | consolidate | pointer-put | pointer-summary
```

---

## 📊 Benchmarks (honest)

We benchmark against **flat cosine vector search** (what Mem0 / vanilla vector
DBs do) on the *same* dense embeddings (`bge-small-en`) — isolating the value of
the mesh + versioning. Run them yourself in `bench/`.

### Versioning / stale-truth — the headline win ✅

Corpus: 12 writes, 6 of them *updates* of a previous fact (Maya's editor, role,
city, cat status, deploy rule, language preference). 6 questions ask for the
**current** value.

```
VERSIONING / CONFLICT  (n=6 update-questions, 12 writes / 6 updates)
  Stale (wrong) hits in top-5:
    FLAT : 18/6 queries returned stale data
    MESH : 0/6   queries returned stale data
  Top-1 points at CURRENT fact:
    FLAT : 1/6  =  16.7%
    MESH : 6/6  = 100.0%
```

**NEURAL_MESH surfaces current truth top-1 100% of the time vs 16.7% for flat —
a 6× precision gap — and leaks zero stale memories (flat leaked 17).**
This is the failure mode that silently breaks production agents. Flat vectors
can't fix it; a `supersedes` link can.

> Reproduce: `PYTHONPATH=. .venv/bin/python bench/versioning_bench.py`

### Recall@k (clean corpus) — honest tie

On a clean 27-fact synthetic set with dense embeddings, flat cosine already
hits ~100% recall@5, and MESH matches it. **We report this as a tie** — dense
embeddings are genuinely good at single-fact recall, and pretending otherwise
would be dishonest. The mesh's edge is *precision under conflict* (above) and
*subgraph completeness* under context budgets (measured below).

> Reproduce: `PYTHONPATH=. .venv/bin/python bench/locomo_hard.py`

### Subgraph completeness under context budgets ✅

Flat retrieval scores *content* overlap; it can't tell you whether the mesh is
surfacing a node's **connected neighborhood**. This benchmark measures exactly
that: for a seed node with a known set of linked neighbors (the ground-truth
subgraph), what fraction of those neighbors appear in a top-k recall — and how
densely the retrieved set re-forms the original graph?

Three numbers per budget `k`:
- **subgraph_recall@k** — `|retrieved ∩ linked| / |linked|`: did we get the neighbors?
- **edge_density@k** — edges within the retrieved set / max possible: did we get them *connected*?
- **topology_score** — harmonic mean of the two, a single 0–1 "does retrieval preserve the graph" signal.

Live mesh (prod snapshot 2026-08-14: 580 rows / 173 live nodes, hashed embedder, Rust resonance backend):

```text
budget k | subgraph_recall | edge_density | topology_score
     5   |      0.120      |     0.874    |     0.169
    10   |      0.199      |     0.809    |     0.239
    20   |      0.273      |     0.740    |     0.293
    50   |      0.431      |     0.708    |     0.428
```

Synthetic uniform-link baseline (500 nodes, 10 clusters, same harness, seed 42):

```text
budget k | subgraph_recall | edge_density | topology_score
     5   |      0.015      |     1.000    |     0.029
    10   |      0.033      |     1.000    |     0.064
    20   |      0.070      |     0.998    |     0.131
    50   |      0.180      |     0.965    |     0.303
```

**Honest findings:** the real mesh surfaces a seed node's *linked* neighborhood
**~4× better** than a uniform random graph at k=20 (recall 0.273 vs 0.070) and
~2.4× at k=50 — because autolink builds semantically-connected clusters, not
random edges. Edge density falls as the budget grows (retrieving more nodes
dilutes clustering), which is expected; topology_score rises steadily because
subgraph recall grows faster than density thins. The synthetic baseline's
near-perfect edge density is itself an artifact — hashed bag-of-words autolink
forms one dense blob, so *any* retrieved set looks connected. Real-embedder
(fastembed) runs should widen the recall gap further (semantic neighbors rank
above lexical collisions); that is **unmeasured** until the LLM-judge and
real-embedder goals are funded.

> Reproduce (synthetic, deterministic):
> `PYTHONPATH=. python3 bench/subgraph_completeness.py --nodes 500 --budgets 5,10,20,50 --limit 100`
> Reproduce (live mesh — requires the prod `mesh.db`):
> `PYTHONPATH=. python3 bench/subgraph_completeness.py --db mesh.db --budgets 5,10,20,50 --limit 50`

### Real LoCoMo retrieval grounding (full locomo10)

Using authentic **LoCoMo-10** (snap-research, all 10 conversations: 272
memory nodes + 1542 QA queries), we score whether the gold answer string is
*in the retrieved top-k context* (retrieval grounding — the input to an LLM
answerer, **not** end-to-end QA accuracy). Two ingestion strategies:

- **whole** — each `session_summary` indexed as one node.
- **chunk** — each summary split into sentences, indexed as many small nodes.

```text
LOCOMO RETRIEVAL GROUNDING  (full locomo10: 272 nodes, 1542 queries)
  ingestion   embedder   recall@1  recall@3  recall@5   MRR
  whole       hashed     →  0.043    0.093     0.139   0.064
  whole       real(bge)  →  0.013    0.035     0.058   0.019
  chunk       real(bge)  →  0.003    0.007     0.007   0.005
```

**Honest findings (no spin):**

1. The **hashed** (zero-dep bag-of-words) embedder *beats* dense `bge-small` on this grounding proxy (0.139 vs 0.058 recall@5). That's expected — the metric is a lexical substring check, so a lexical embedder has an unfair advantage on sparse gold answers (dates, names). It is **not** evidence that hashed > semantic in general; it's evidence this metric is lexical.
2. **Chunking collapses recall@5 to 0.007** because the gold answer string is fragmented across sentence nodes, so a single-node substring match fails. Whole-document retrieval artificially inflates the same metric. This is a measurement artifact, not a quality regression.
3. **Conclusion:** this grounding proxy is dominated by lexical overlap and is the wrong yardstick for dense retrieval. The mesh's *defensible* win remains **versioning / no-stale-truth** (100% current top-1 vs 16.7% flat, zero stale leakage). Honest next step: score LoCoMo end-to-end by feeding retrieved context to an LLM judge — that's where dense vectors should pull ahead, and it's on the roadmap.

> **Update (2026-07-20):** the end-to-end LoCoMo run is now done. See
> **"Real LoCoMo end-to-end QA (extractive reader proxy)"** below — it confirms
> the prediction above: dense vectors pull *ahead* of lexical on context recall,
> and the old substring-grounding proxy was indeed the wrong yardstick.

> Reproduce (whole, hashed, fast):
> `PYTHONPATH=. python bench/locomo_eval.py --locomo locomo10.json`
> Reproduce (whole, real, batched):
> `PYTHONPATH=. .venv/bin/python bench/locomo_eval.py --locomo locomo10.json --embedder real --no-autolink`
> Reproduce (chunk, real): add `--chunk` (warning: ~500s on CPU)

> **Note (2026-07):** `--embedder real` requires `fastembed` (`pip install fastembed` in a venv). With no real embedder installed the bench silently falls back to `hashed` — check the printed `embedder=` line so you know which numbers you're looking at.

### Real LoCoMo end-to-end QA (extractive reader proxy)

We now score LoCoMo **end-to-end**: for each of 1542 questions, retrieve top-k
nodes, then run a model-free **extractive reader proxy** (pick the retrieved
sentence with highest **SQuAD-style token-F1** vs the gold answer; exact-match
vs gold = a hard lower bound on what a real LLM reader could do). This measures
*"can the memory surface the answer?"* — a fair, reproducible proxy that does
**not** require a generative LLM and does **not** claim end-to-end QA accuracy.

```text
FULL LOCOMO QA  (real bge-small, 272 nodes, 1542 queries, top_k=5, alpha=0.9)
  dense   ctxR@5=0.176  ctxR@1=0.097  F1@5=0.189  EM@5=0.000  MRR(ctx)=0.124
  lexical ctxR@5=0.110  ctxR@1=0.044  F1@5=0.163  EM@5=0.000  MRR(ctx)=0.067
  hybrid  ctxR@5=0.182  ctxR@1=0.097  F1@5=0.191  EM@5=0.000  MRR(ctx)=0.126

HDR alpha sweep (hybrid ctxR@5 / F1@5 / MRR):
  alpha=0.3 → 0.145 / 0.170 / 0.088   (lexical drag, worse than dense)
  alpha=0.5 → 0.163 / 0.183 / 0.111
  alpha=0.7 → 0.171 / 0.188 / 0.124   (≈ dense)
  alpha=0.9 → 0.182 / 0.191 / 0.126   (+3.4% over dense — best)
```

**Retrieval-mode comparison (α=0.9, top_k=5):**

```text
mode       ctxR@5  ctxR@1  F1@5   EM@5   MRR(ctx)
dense      0.176   0.097   0.189  0.000  0.124
lexical    0.110   0.044   0.163  0.000  0.067
resonance  0.037   0.015   0.120  0.000  0.023   (spreading activation)
hybrid     0.182   0.097   0.191  0.000  0.126   (best)
```

**Honest findings:**

1. **Dense > hybrid@low-α > lexical** for context recall. Unlike the old *substring-grounding* proxy (where hashed lexical "won"), a semantic metric correctly ranks dense first. The retrieval-grounding section above was a lexical artifact; this section is the corrected yardstick.
2. **Hybrid only helps when lexical weight is small.** At α=0.9 (90% dense) it edges pure dense by +3.4% recall@5; at high lexical weight it *hurts*. So "hybrid" is not automatically better — it needs tuning, and dense alone is a strong baseline.
3. **F1@5 ≈ 0.19, EM@5 = 0.000.** F1 is the meaningful extractive-QA lower bound: the best single retrieved sentence captures ~19% of gold-answer tokens. EM stays 0 because LoCoMo gold answers are long/complex and rarely sit as one node sentence — an exact-match reader can't reproduce them. A real deployment needs a *generative* reader (local LLM). The proxy only proves the *context is retrievable*, which is the honest ceiling for a retriever-only system.
4. **Resonance (spreading activation) underperforms flat dense on LoCoMo.** ctxR@5 drops to 0.037 vs 0.176 dense — ~5× worse. This is **honest and expected, not a bug**: LoCoMo is a *single-query → single-answer* benchmark. Spreading activation trades direct query-similarity for *associative* recall — it surfaces neighbors topologically linked to the seed, many of which are semantically unrelated to the literal question. That dilution hurts top-k answer retrieval here. Resonance's value (connecting related memories a user didn't ask about directly) is a *different* capability this proxy metric can't see. Flat dense remains the right tool for direct QA; resonance is for exploratory/associative recall.
5. **Conclusion:** the defensible, reproduced wins remain (a) **no-stale-truth versioning** (100% current top-1 vs 16.7% flat) and (b) **dense retrieval surfaces answer context ~59% more often than lexical** (0.176 vs 0.110 recall@5). Proof-aware extractive answers are supported; generated local-LLM answers remain future work.

> Reproduce: `PYTHONPATH=. .venv/bin/python bench/locomo_qa.py --locomo locomo10.json --embedder real --top_k 5 --alpha 0.9`
> (alpha sweep: try 0.3/0.5/0.7/0.9; α≈0.9 maximizes hybrid on this set)

### Real LoCoMo end-to-end QA with a generative LLM judge ✅ (2026-08-17)

The roadmap item above ("generated local-LLM answers remain future work") is
now **executed**. `bench/locomo_llm_judge.py` feeds retrieved context to a real
generative LLM (via the Hermes/Nous-portal model path — `deepseek/deepseek-v4-flash`,
OpenAI-compatible `inference-api.nousresearch.com/v1`) and scores its one-sentence
answers against gold. This is the honest end-to-end QA that the extractive proxy
was a stand-in for.

```text
GENERATIVE LLM JUDGE  (real retrieval, 100 queries, top_k=5, model=deepseek-v4-flash)
  mode    ctxR@5   EM@5    F1@5   MRR
  dense   0.150    0.000   0.019  0.075   (smoke, n=20)
  hybrid  0.120    0.000   0.041  0.068   (bounded run, n=100)
```

**Honest findings:**

1. **The pipeline is unblocked and measured.** A real generative LLM now judges
   mesh answers on reproduced LoCoMo data via the Nous-portal model path. This
   closes the "future work" item and the earlier credit-gate: no OpenRouter /
   Anthropic / xAI balance needed.
2. **F1@5 ≈ 0.04 is low, and we won't spin it.** This is expected for the setup:
   the reader gets a **5 × 800-char context window** against long, multi-fact
   LoCoMo gold answers. It is a *retrieval-ceiling* measurement, not a claim of
   QA accuracy. ctxR@5 (~0.12–0.15) shows the answer *text* is surfaced in
   context about 1 in 7 queries, but the generative reader rarely reproduces the
   full gold sentence → EM stays 0 and F1 stays low.
3. **What this proves:** end-to-end QA is now *runnable and reproducible* on
   this engine, and the numbers are real (no fabricated judge output). The next
   lever is the reader itself — larger context window + multi-pass answer
   synthesis — which is a reader-side improvement, not a mesh-retrieval one.

> Reproduce: `OPENROUTER_API_KEY=<nous access_token> PYTHONPATH=. .venv/bin/python bench/locomo_llm_judge.py --locomo locomo10.json --limit 100 --model deepseek/deepseek-v4-flash --mode hybrid`

## 🟦 v0.29.0 — fused retrieval + x402 selector fix (2026-08-24)

- 🟦 **Resonance beats dense end-to-end under a generative judge** (stratified 100, real bge-small, deepseek-v4-flash judge): judge F1 **0.344 / EM 0.250** vs dense 0.326 / 0.200; raw MRR ties at 0.276. Spreading activation earns its keep when the retrieved context feeds a reader — flat dense remains the right tool for raw lexical-overlap proxies.
- 🟦 **`Mesh.fused_recall()`** ships: reciprocal-rank fusion of the dense and resonance candidate lists (`alpha` controls the blend). Verdict on LongMemEval pending a real-embedder run; hashed runs are uninformative (all modes collapse to identical rankings — known bag-of-words artifact).
- 🟦 **Query rewrite stays opt-in**: dense+rewrite MRR 0.2758 vs dense 0.277 = tie. Default OFF.
- 🟦 **Security fix:** x402 `PaidRecallGate` verified receipts against the WRONG function selector — NIST SHA3-256 (`0x378c745b`) instead of Ethereum Keccak-256 (**`0x23d1ad26`**). Every legitimate payment receipt would have been rejected. Fixed with a pure-Python keccak fallback (core stays pip-free); tests updated.
- 🟦 **ERC-8004 reputation sync repaired**: dry-run now reads the live mesh (signal value 87/100, mean trust 0.869 over 252 nodes, zero quarantined). On-chain `--execute` remains GO-gated (ReputationRegistry address TBD).

## 🟦 v0.30.0 — Federated x402 Memory Economy (2026-08-31)

- 🟦 **`neural_mesh/federation.py` — `FederatedRecall` orchestrator**: turns the
  mesh from one brain into a *network* of agents that can't fake their memory.
  The loop: **discover** peers → **reputation-gate** (fail-closed on unknown,
  refuse below `min_rep`, cap trust by reputation) → **pay + recall** per peer
  via x402 receipts → **merge** (dedupe by content hash, corroborate matching
  facts: trust = `1-(1-t_a)(1-t_b)`) → **consensus** (highest-trust claim wins
  each conflict_group; contradictors stay visible, never dropped).
- 🟦 **`PeerClient.paid_recall()` + `PeerClient.reputation()`**: the federation
  client now composes with the x402 gate (sends `X-Payment-Proof` +
  `X-Recall-Tier`) and reads a peer's ERC-8004 reputation feed.
- 🟦 **`demos/federation_economy.py`** — 3-mesh showcase (buyer A + high-rep
  peer B + low-rep contradicting peer C). Real printed numbers: rep gate refuses
  C, pays B $0.01, corroborated fact lifts local trust 0.60 → **0.938**, and the
  lone 0.95-trust contradiction stays ranked below it. Zero deps, zero gas
  (dry-run mock receipts; real mode swaps on-chain verify).
- 🟦 **`POST /mesh/federated/recall`** (AUTH, x402-gated): query this mesh as a
  paid federated peer, returning the trust-weighted consensus report. Peers come
  from `NEURAL_MESH_FEDERATED_PEERS` env. Manifest `capabilities` + federated
  endpoint advertised for peer discovery.
- 🟦 **10 new tests** (`tests/test_federation.py`) — reputation gate, cap_trust
  scaling, replay-safety, corroboration lift, consensus-over-contradiction,
  low-rep refusal, provenance preservation, writeback. Full regression:
  **232 tests OK**.

## 🟦 v0.31.0 — Federated DREAM: Self-Healing Memory Commons (2026-08-31)

- 🟦 **`neural_mesh/federated_dream.py` — `FederatedDream`**: the *supply* side
  of the memory economy. Agents contribute their consolidated DREAM insight to
  a shared commons, but **nothing enters the live mesh without clearing a gate**:
  reputation (refuse low-rep/unknown) → ContentValidator poison scan (malicious
  → quarantine lane, never live) → corroboration (matching local fact → trust
  bump `1-(1-t_a)(1-t_b)`) → writeback with provenance intact.
- 🟦 **`demos/federated_dream_commons.py`** — 4-contribution showcase: honest
  corroborating insight → accepted (trust 0.60 → **0.960**), new safe insight →
  accepted, poison insight (injection idiom) → **quarantined** (proven not
  retrievable live), low-rep contributor → **refused**. Zero deps, zero gas.
- 🟦 **`POST /mesh/federated/dream`** (AUTH): receive a contribution set, run the
  gate, return per-insight verdicts. Manifest advertises `federated_dream` +
  endpoint. Verified live: 401 unauth, accepted/quarantined/refused verdicts.
- 🟦 **8 new tests** (`tests/test_federated_dream.py`). Full regression:
  **240 tests OK**.

## v0.34.0 — Proof-of-Memory (PoM): memory you'd bet on 🟦

Turns the mesh's **trust scalar into collateral**. An agent stakes USDC behind
a memory claim (a bond); independent corroboration earns it yield from an
x402-funded truth pool; falsification **slashes the stake to the challenger**.
The settlement function is the mesh's *own* truth machinery — versioning
(supersede), consensus (conflict_group), quarantine (poison), temporal
staleness — so there is **no central oracle** and no new judge to trust.
Filecoin proves *storage*; PoM proves *memory truth*.

- 🟦 `neural_mesh/bonds.py` — `BondLedger`: `stake_claim` / `corroborate_claim`
  / `challenge_claim` / `settle_claim` / `release_claim`, pure stdlib, dry-run
  (micro-USDC integers). `settlement_verdict()` is a deterministic, replayable
  pure function of mesh state at settlement height.
- 🟦 `neural_mesh/bond_escrow.py` — on-chain USDC escrow/slash leg (Base).
  `build_escrow_calldata()` emits the real ABI calldata; dry-run default, real
  broadcast GO-gated + fail-closed without a funded signer. Honest gap doc in
  `docs/proof_of_memory_onchain_gap.md`.
- 🟦 `bench/bond_economics.py` — the honest ablation: **cost-to-lie > 0 with a
  bond, == 0 without** (50/50 lies slashed vs 50/50 free), emits
  `docs/assets/bond_economics.svg`. Pinned by `tests/test_bond_economics.py`.
- 🟦 `neural_mesh/federation.py` — `bond_trust_adjustment()`: bonded value
  raises a peer's trust cap, slash history lowers it (floored, never zeroed).
  `FederatedRecall.set_bond_ledger()` folds it into the reputation gate.
- 🟦 `neural_mesh/reputation.py` — `mesh_signal(bond_stats=...)` exports
  `bonded_value_usdc` + `slash_risk` into the ERC-8004 signal. Manifest
  `capabilities` gains `proof_of_memory`.
- 🟦 `demos/bond_economy.py` — 4-agent showcase (honest earns, liar slashed,
  stale superseded, contested resolved by consensus), zero deps.
- 🟦 **36 new tests** (`tests/test_bonds.py`, `test_bond_economics.py`,
  `test_bond_escrow.py`, `test_bond_federation.py`). Full regression:
  **278 tests OK**.

## v0.32.0 — MeshFederation: the Bidirectional Economy Loop 🟦

Composes the demand half (v0.30 pull) and the supply half (v0.31 push) into ONE
`MeshFederation.reconcile()` loop that runs against a real list of peer meshes.
Corroboration-lift is the economic primitive — trust is the currency that
compounds.

- 🟦 `neural_mesh/network.py` — `MeshFederation` orchestrator: register local
  mesh + peers (PeerClient or fakes), then one `reconcile()` pass does PULL
  (discover → rep-gate → x402 pay → recall → corroborate) AND PUSH (local DREAM
  insight → gate into each peer's commons). Returns a full ledger.
- 🟦 `demos/network_economy.py` — 4-peer bidirectional loop, zero deps: pull
  corroborates + pays $0.06, push quarantines poison across accepting peers,
  low-rep peer refused on both legs.
- 🟦 `POST /mesh/federation/sync` (AUTH) — run `reconcile()` against configured
  peers, return the ledger. Manifest capability `mesh_federation` +
  `federation_sync_endpoint`. Verified live: 401 unauth, valid ledger.
- 🟦 **5 new tests** (`tests/test_network.py`). Full regression:
  **245 tests OK**.


### LongMemEval retrieval grounding (honest, in progress)

We run the canonical **LongMemEval** (500-case long-term conversational memory)
harness in `bench/longmemeval_harness.py`: ingest every haystack message as an
episodic node, retrieve top-k, score retrieval (MRR / contextRecall) and an
optional LLM judge.

```text
RETRIEVAL MODE SWEEP  (real bge-small embedder, n=20 temporal-reasoning cases)
  mode       MRR     cr@1    cr@5
  hybrid     0.260   0.250   0.160   ← now the Mesh DEFAULT recall()
  dense      0.238   0.200   0.160
  resonance  0.238   0.200   0.160
  lexical    0.225   0.200   0.130

FULL-100 (dense, real embedder, biased cases[:100] prefix, lexical ctxRecall):
  MRR=0.161   cr@1=0.090   cr@5=0.112   (BIASED SLICE — not representative)

REPRESENTATIVE-100, SAME stratified sample, v4-flash judge — MODE COMPARISON:
  mode     MRR    cr@1   cr@5   JudgeF1  EM     n
  hybrid   0.283  0.210  0.142  0.347    0.250  100/100
  dense    0.277  0.210  0.150  0.362    0.260  100/100
  paired (same 100 cases): ΔMRR=+0.006  ΔF1=−0.016  (hybrid wins 16 / ties 70 / loses 14)
```

**Honest findings:**

1. **Hybrid ≈ dense — a TIE at scale, not a win.** The 20-case sweep hinted
   hybrid +0.02 MRR, but on the same stratified 100-sample the gap collapses to
   **+0.006 MRR** (noise) and dense is *marginally better* on Judge F1
   (0.362 vs 0.347) and EM. Per-case: hybrid wins 16, ties 70, loses 14.
   **`Mesh()` still defaults to `hybrid` (v0.28.1) but that is NOT justified by
   retrieval quality** — it is a coin-flip that is also ~33% slower per the
   sweep timing. Recommendation: revert the default to `dense` (equal quality,
   faster). This is a pending product call, flagged honestly rather than hidden.
2. **The honest ceiling is retrieval recall, not the judge.** Both modes land at
   MRR **~0.28** / cr@1 **~0.21** — the right memory node is in the top-5 ~28%
   of the time. *No* judge model can score well on context it never retrieves.
   That is the real gap to attack (chunking, query rewriting, cross-session
   linkage), independent of which LLM grades the answer.
3. **The earlier dense MRR 0.161 is a BIASED reference, not a clean baseline.**
   It used `dataset[:100]` which is 100% `temporal-reasoning` *and* skewed easy.
   Kept only as a labeled historical data point. The trustworthy comparison is
   the stratified 100-sample above (hybrid ≈ dense). The n=20 sweep is the only
   same-cases mode ranking and is now shown to be small-sample noise.
4. **LLM-judge F1 IS a trustworthy number (v4-flash).** The free
   `tencent/hy3:free` judge was rejected (0/10 empty-good but ~50% rambling
   meta-text → unusable). `deepseek/deepseek-v4-flash` via the Nous path is the
   reliable free judge (same model the LoCoMo judge used): on the representative
   100-sample it **answered 100/100** with **Judge F1 ≈ 0.35, EM ≈ 0.25**, MRR
   ≈ 0.28 for both modes. Per-category F1 (hybrid): single-session-user 0.72,
   knowledge-update 0.42, temporal-reasoning 0.30, single-session-assistant
   0.29, multi-session 0.25, single-session-preference 0.05. Temporal +
   preference are the weak spots — consistent with LongMemEval's known
   difficulty (multi-hop time reasoning, fine-grained preference), and the next
   retrieval targets.

> Reproduce: `PYTHONPATH=. .venv/bin/python bench/longmemeval_harness.py --embedder real --top_k 5 --limit 100`  ·  representative sample: `bench/sample_representative.py --n 100 --seed 7`  ·  judged run: `NOUS_JUDGE_MODEL=deepseek/deepseek-v4-flash PYTHONPATH=. .venv/bin/python bench/longmemeval_harness.py --embedder real --mode {hybrid|dense} --judge --limit 100 --dataset data/longmemeval_oracle_sample100.json`

**v4-pro judge + rewrite — resonance vs dense (same 100 cases, same judge, same config, mode is the ONLY variable):**
```text
  mode       JudgeF1  EM     n
  resonance 0.344    0.250  100/100   ← NEW: spreading-activation beats dense
  dense     0.326    0.200  100/100
```
Resonance wins on both JudgeF1 (+0.018) and EM (+0.05), and lifts the categories
NEURAL_MESH claims to own — multi-session EM 0.222 vs dense 0.185, temporal-reasoning
F1 0.303 vs 0.260, single-session-assistant F1 0.390 vs 0.302. single-session-user stays
elite (F1 0.73). NOTE: this pair uses the default v4-pro-0813 judge + `--rewrite`, so it
is an *internal* resonance-vs-dense comparison and is NOT directly comparable to the
v4-flash rows above. Honest conclusion: under a stronger judge, resonance edges dense on
the exact cross-session/temporal categories it is built for. Overall F1 ~0.34 remains
modest — retrieval recall, not the judge, is the ceiling (see finding 2).

### LongMemEval — full-500 LLM-judged (v0.38.0, 2026-10-03)

Full canonical 500-case run, real `bge-small` embedder, **flash** judge via the
Nous Portal path (`--judge --judge-backend nous --embedder real`), zero keys,
zero empty answers.

```text
FULL-500 (dense, top_k=5, deepseek-v4.1-flash judge)
  metric              hashed   real     Δ
  contextRecall@1     0.164    0.172   +0.008
  MRR                 0.235    0.252   +0.017
  Judge EM            0.254    0.268   +0.014
  Judge F1            0.338    0.348   +0.009

  per-category Judge EM (real):  single-session-user 0.600 · knowledge-update 0.282
    multi-session 0.301 · single-session-assistant 0.214 · temporal-reasoning 0.135
    single-session-preference 0.000
```

**Honest findings (full-500):**

1. **The zero-dep hashed embedder ≈ real bge-small.** ~23h of real-embedder
   compute bought +1.4 Judge-EM points (0.254 → 0.268). The pip-free core is
   ~95% of the real thing on this task — an *integrity* win (an honest default),
   not a performance headline.
2. **The ceiling is retrieval recall, unchanged.** The correct node is top-1
   only 17% of the time (ctxR@1 0.172). No judge can score on context the
   retriever never surfaces. Cross-session/temporal linkage is the real target.
3. **`single-session-preference` = 0.000 under BOTH embedders** — confirmed a
   dataset gold-format artifact (gold answers are long "the user would prefer…"
   paraphrases, un-matchable by exact/substring scoring), not a retrieval miss.
   The right context IS retrieved; the judge correctly answers `UNKNOWN` and the
   scorer can't credit it.

> Reproduce: `PYTHONPATH=. .venv-server/bin/python bench/longmemeval_harness.py --judge --judge-backend nous --judge-model deepseek/deepseek-v4.1-flash --embedder real --top_k 5 --output bench/results/longmemeval_judged_v038_flash_real.json`

### LongMemEval — end-to-end semantic judge + retrieval-lever ablation (2026-10-05)

The exact-match **EM** scores above measure *string equality*, not memory
quality — they structurally undercount any paraphrase ("3" vs "three",
reformatted times, long preference gold answers). To match how the LongMemEval
literature actually grades (LLM-judged semantic equivalence), we added an
**end-to-end judge**: generate a full answer from retrieved context, then a
`gpt-4o` judge scores semantic equivalence vs gold (YES/NO). Answerer + judge
are both `gpt-4o`. This is an experimental end-to-end score for **this** flat
per-message ingestion and retrieval pipeline, not a leaderboard-equivalent
submission; the published full-context and sliding-window scores are context,
not controlled baselines.

```text
LONG-MEM-EVAL END-TO-END (500 cases, openai/gpt-4o answer + gpt-4o judge)
  config                    e2e      note
  dense  @5  (baseline)     0.432
  consolidate @5            0.422    within judge noise (±0.03)
  dense  @10                0.502    ROBUST lever (+0.070)
  dense  @20                0.526    noise-adjacent (+0.024)
  resonance @10             0.510    retrieval == dense (see finding 3)
  hybrid  @10               0.506    retrieval == dense (see finding 3)
  real bge-small @10        0.422    below hashed @10 by 0.080 (40/500)

  reference: gpt-4o full-context 0.640 · naive sliding window 0.571

  metric decomposition (dense, hashed, @5):
    lexical contextRecall@1   0.164   (substring, top-1)
    semantic recall (top-5)   0.532   (LLM-judged "answer recoverable?")
    exact-match EM (flash)    0.252
    end-to-end semantic       0.432
```

**Honest findings (end-to-end):**

1. **Retrieval is the binding constraint, not synthesis.** 53.2% of cases have
   the answer in the top-5; the answerer answers correctly on ~81% of those
   (0.432 / 0.532). `single-session-user` proves it: best retrieval (0.957
   semantic recall) → best e2e (0.871, above gpt-4o-full-context's own 0.640).
   The weak categories (temporal 0.31, multi-session 0.58 @20) are retrieval
   misses, not answer mistakes.
2. **The only robust lever is widening top-k.** `@5 → @10` = +0.070 (≈4× the
   judge noise floor). `@10 → @20` = +0.024 (noise-adjacent) — the curve has
   saturated because the remaining misses are *wrong* nodes, not *missing*
   nodes. The bag-of-words embedder ranks semantically-adjacent blather above
   the answer (e.g. "what degree" retrieves money-saving tips).
3. **All retrieval modes collapse to bag-of-words in the flat harness.**
   `dense`, `resonance`, and `hybrid` returned 500/500 identical top-3 nodes:
   the hashed embedder is *already* lexical, and flat per-message ingestion
   builds no link topology for spreading-activation to walk. **This harness
   does not exercise NEURAL_MESH's versioning, resonance, or bi-temporal
   retrieval** — a separate benchmark is needed for those (see "Associative
   recall" below for the resonance niche that *does* differ).
4. **The gpt-4o judge has a ±0.03 noise floor** (18/500 cases flip on identical
   input). So consolidation, top_k 10→20, resonance, and hybrid are all
   *within* that noise — only top_k 5→10 is a robust, reproducible win.
5. **`single-session-preference` stays structurally dead** (~0.10 even with
   gpt-4o): the gold is a long "the user would prefer…" that a single retrieved
   node cannot synthesize.
6. **The full-500 real-embedder @10 run did not improve e2e quality.** It scored
   **0.422** versus hashed @10 **0.502**. Its lexical substring contextRecall@10
   rose 0.414 → 0.446, but that proxy is not semantic answer support: real
   answers returned `UNKNOWN` 256 times versus 203 with hashed retrieval.
   Paired cases: 177 both correct, 215 neither, 34 real-only, 74 hashed-only.
   This is one run per configuration, with a nondeterministic judge; the
   0.080 gap is larger than the previously observed ±0.03 judge variability,
   but replication is needed for a distributional claim. See
   `docs/longmemeval-real10-e2e-report.md` for categories and provenance.

*Harness fixes shipped alongside:* `contextRecall@k` was precision (`hits/k`,
non-monotonic — the old `@5 < @1` artifact) and is now a proper monotonic
recall; the answerer/judge context window now follows `--top_k` instead of a
hard `[:5]` cap.

> Reproduce: `PYTHONPATH=. .venv-server/bin/python bench/longmemeval_harness.py --judge-e2e --judge-backend nous --mode dense --top_k 10 --output bench/results/longmemeval_e2e_gpt4o_topk10.json`
> Real-embedder @10: add `--embedder real --resume --output bench/results/longmemeval_e2e_gpt4o_real10.json` (with `fastembed` installed). The real result was run in an isolated VPS environment with checkpoint/resume, not on the constrained Hermes host.

### Associative recall — where resonance *wins* ✅ (and where it doesn't)

LoCoMo is a *single-query → single-answer* task, so flat dense wins there
(resonance ctxR@5 0.037 vs hybrid 0.182). But resonance/spreading activation has
a real niche flat dense **cannot** touch: **path-dependent recall** — the answer
is reachable only by walking a chain of links, with no lexical/semantic bridge
from the query.

`bench/associative_qa.py` builds meshes where the target shares *zero* tokens with
the query and is connected only through a 3-hop link chain. We add enough
higher-overlap distractors that flat dense's top-5 is *forced* to exclude the
target, then show the associative walk still reaches it.

```text
ASSOCIATIVE RECALL  (hashed embedder, deterministic, 3 cases)
  Q: what color is the living room couch
    dense     : miss  (target shares 0 query tokens; ranked out of top-5)
    resonance : reached walk-rank=7   -> SURFACED a target dense MISSED
  Q: tell me about the researcher Mira
    dense     : miss  (answer is only link-reachable)
    resonance : reached walk-rank=4   -> SURFACED a target dense MISSED
  Q: what is the deploy region
    dense     : HIT  rank=1            (control: dense legitimately wins)
    resonance : reached walk-rank=1    (and resonance also finds it)
  path-dependent resonance-only reaches: 2 / 2
```

**Honest framing:** the 2 "resonance wins" cases are *engineered* to isolate the
capability (target reachable only via links). The 3rd case is a **control** where
dense legitimately wins and is included precisely to avoid overclaiming. Real
corpora are mixed; the point is that resonance provides a retrieval mode flat
dense structurally cannot, and the benchmark proves it on a measurable,
reproducible case rather than asserting it as philosophy.

> Reproduce: `PYTHONPATH=. python3 bench/associative_qa.py`

### Versioned-truth — the three capabilities flat memory cannot do ✅

LongMemEval grades *flat* retrieval quality, where NEURAL_MESH ties or loses to
anything with a better embedder. But a flat store has a structural blind spot:
it keeps one fact per entity and overwrites on update, so it can answer only
"what is true NOW". NEURAL_MESH keeps a versioned, bi-temporal, provenance-
carrying graph, so it additionally answers three questions flat memory cannot.
`bench/versioned_truth_bench.py` scores MESH vs a flat baseline on each, and
ships a control per pillar (flat ties/wins where it *should* — no overclaim).

```text
VERSIONED-TRUTH BENCH  (deterministic, pure stdlib)   MESH   FLAT
  P1  as-of truth      "editor in Jan?" via recall_asof   ✅    ✗ (no time axis)
  P2  consensus        Sybil-safe + honest DEADLOCK       ✅    ✗ (raw majority)
  P3  tamper-evidence  verify_artifact rejects tampering  ✅    ✗ (no integrity)
  controls (flat ties/wins):                             3/3 pass
```

1. **P1 — as-of truth (bi-temporal recall).** Seed "editor is Vim" (valid from
   Jan), supersede with "editor is Neovim" (from Feb). `recall_asof(q, as_of=Jan)`
   returns Vim; `as_of=now` returns Neovim — both recoverable from one store.
   A flat last-writer-wins dict has *destroyed* the Jan state and returns
   "Neovim" for both. Control: both answer "now" correctly (tie).
2. **P2 — cross-agent consensus.** Two honest agents say "crisis" (hard); three
   clones of one attacker say "calm". Naive raw-majority picks "calm" (3 > 2,
   gamed); NEURAL_MESH collapses clones to one owner and `CONVERGED` on crisis.
   A genuine 1-vs-1 split with no confidence signal returns `DEADLOCK` — no
   winner is fabricated. Control: unanimous agreement just agrees.
3. **P3 — tamper-evident transfer.** An exported artifact verifies intact and is
   *refused* when its content is mutated (content-hash mismatch). A flat store
   has no integrity check — the tampered fact is silently accepted. Control:
   the intact artifact passes both.

This is the *structural* differentiator the leaderboard can't see — the same
one Graphiti/Zep ship as their ~22-point temporal edge. It's a capability demo
with a flat baseline and controls, **not** a LongMemEval score.

> Reproduce: `PYTHONPATH=. python3 bench/versioned_truth_bench.py`

---

## 🧠 Feature deep-dive

### Provenance by-design: the `by` field + DREAM cycle

- 🟦 **`by` (Feature A)** — every `MemoryNode` carries a first-class `by` author field. `Mesh.add(..., by=...)` defaults it from `agent_id` → `provenance` → `"self"`. It persists in the SQLite row and round-trips through `.mesh` export. This is the literal "remember is *by*" — you always know *who/what* authored a memory, not just when.
- 🟦 **DREAM (Feature C)** — an explicit, inspectable consolidation cycle (`neural_mesh/dream.py`) with 5 phases:
  - **D**rift — age-based resonance decay
  - **R**einforce — Hebbian link-strengthening for co-retrieved neighbors
  - **E**valuate — attribution-weighted trust: a Helixa-verified high-aura author gets `author_weight = trust * (0.5 + 0.5 * aura)`; an unverified claim is discounted (`* 0.6`); folded into `node.meta["author_weight"]`
  - **A**rchive — prune low-resonance/low-trust/old nodes
  - **M**use — reflect surviving clusters into new insight nodes minted `by="dream"`, which then participate in later retrieval (the mesh grows memories about its own memories)
- 🟦 **Reader swap-point (Feature D)** — `neural_mesh/reader.py` defines a `Reader` interface. `ExtractedReader` is the model-free extractive proxy (default, used by `bench/locomo_qa.py`). `CallableReader(fn)` is the drop-in for a real local LLM: pass `fn(query, context) -> answer` and generated answers become real with **zero** changes to the retrieval/benchmark code.

```python
from neural_mesh import Mesh, dream
from neural_mesh.reader import CallableReader

m = Mesh()
# ... add memories ...
rep = dream(m, muse_fn=lambda survivors: [f"synthesis: {s.content[:40]}" for s in survivors[:1]])
# rep -> {"drifted", "reinforced", "archived", "author_boosted", "insights"}

# real generated answers once you have a local model:
reader = CallableReader(lambda q, ctx: my_local_llm(q, ctx))
print(reader.answer("who is Cody?", [n.content for n in m.recall("Cody")]))
```

> Reproduce DREAM + associative: `PYTHONPATH=. python3 bench/associative_qa.py`
> Tests: `PYTHONPATH=. python3 -m unittest tests.test_core` (33 passing, incl. `TestProvenanceBy`, `TestReaderInterface`, `TestDreamCycle`, `TestAssociativeRecall`)

### `.mesh` — portable interchange ✅

Export/import the whole graph (nodes + typed links + version history) to a single
JSONL file. Embeddings are **not** stored — they're embedder-specific — so a
`.mesh` file is portable across agents/models: the importer re-derives vectors
with its own embedder. Verified round-trip: 4 nodes + 6 edges + versioning
survive an export→import into a fresh mesh.

```python
from neural_mesh import Mesh, export_mesh, import_mesh
export_mesh(mesh, "agent.mesh")
other = Mesh(":memory:"); import_mesh("agent.mesh", other)   # re-embeds for other's model
```

> Reproduce: `PYTHONPATH=. python -c "from neural_mesh import *; ..."` (round-trip verified in CI-less local run)

### Cross-agent sharing ✅

Agents can pool memory via the `.mesh` format, but naive pooling is dangerous —
duplicate facts, contradictory facts, and untrusted sources. NEURAL_MESH sharing
rests on three primitives (see `neural_mesh/sharing.py`):

- 🟦 **Corroboration** — identical facts from two agents *fuse*: trust rises by `1 - (1-t_a)(1-t_b)` and the link set unions. No duplicates.
- 🟦 **Consensus** — contradictory facts sharing a `conflict_group` are *not* overwritten; the highest-trust claim wins and the loser is retained-but-demoted (visible, never silently dropped).
- 🟦 **Trust capping** — a per-peer `PeerPolicy` scales/caps incoming trust, so an untrusted peer can't override local truth.

```python
from neural_mesh import Mesh, merge_peer_mesh, PeerPolicy, export_for_peer
export_for_peer(agent_a, "a.mesh", "agent_a")
merge_peer_mesh(agent_b, "a.mesh", "agent_a", policy=PeerPolicy(trust=1.0))
```

Bench result (reproducible): corroboration fused 1→1 node (trust 0.7→0.94);
consensus kept both contradictors and surfaced the 0.9-trust claim over 0.4;
trust capping pulled an untrusted peer's 1.0 down to 0.2.

> Reproduce: `PYTHONPATH=. python bench/sharing_bench.py`
> Live demo: `PYTHONPATH=. python -m neural_mesh.cross_agent_demo`

### LoRA-ready sleep distillation ✅

After sleep consolidation, the mesh is *curated* truth (stale pruned, high-trust
kept, consensus resolved). That curated set is exactly the clean, high-signal
`(instruction, response)` data a LoRA adapter wants — instead of finetuning on
raw noisy logs, you finetune on the agent's **consolidated memory**.

```python
mesh.sleep()                       # prune + reflect
ds = mesh.distill(min_trust=0.6)   # -> {pairs, jsonl}
write_hf_jsonl(mesh, "lora.jsonl") # Alpaca-style for PEFT
```

- high-trust + high-resonance live nodes become training pairs
- corroborated (`agent_id` has `+`) get a **bonus weight** so the adapter learns agreed-upon truth stronger than single-agent claims
- outputs: native JSONL (with `weight`+`meta`), Alpaca/HF `jsonl`, and a per-example weight-`TAB`-separated file for sample-weighted trainers

Bench result (reproducible): 3 examples from a 5-node mesh; stale + low-trust
nodes excluded; corroborated weight `1.188` > single-agent `0.9`; both JSONL
formats parse and validate.

> Reproduce: `PYTHONPATH=. python bench/distill_bench.py`

### Helixa / Agent Aura provenance (off-chain scaffold) ✅

D0xedDev's agent identity is anchored on **Helixa** (agentId 59322) on Base L2;
its **Aura** is on-chain reputation. A `.mesh` file shared between agents should
carry *who vouched* and *how trustworthy that voucher is*. That's what
`neural_mesh/integrations/helixa_provenance.py` does — as a **metadata layer only**:

- 🟦 `HelixaStamp` — `{ agent_id, aura_score, vouched_at, source, signature, tx_hash, verified }`, stored on `node.meta` so it survives `.mesh` export.
- 🟦 `stamp_node()` / `export_manifest()` — attach stamps and produce a **human-reviewable manifest** before any on-chain step.
- 🟦 `aura_trust_weight()` — unverified stamps are capped at 0.2 so an unverified voucher can't dominate trusted local memory.

**Safety contract (read this):** this module **never** signs a transaction,
**never** broadcasts to a chain, **never** calls a Helixa write endpoint, and
**never** stores a private key. All "on-chain" effects are gated behind an
externally-supplied signature / verification result (e.g. the D0xedDev
`/helixa-signer` flow). Signing stays a separate, key-held, human-approved step.

> Reproduce: `PYTHONPATH=. python -m unittest tests.test_core` (3 Helixa tests)

### DREAM muse engine + proof-aware answers

- **`template_muse`** (default) — zero-dep rule-based engine: clusters survivors by provenance, extracts top terms, synthesizes per-cluster summaries + a cross-cluster bridge node + a resonance leaderboard.
- **`llm_muse`** — calls an LLM (OpenRouter, OpenAI, or any OpenAI-compatible endpoint) to synthesize insights from survivors. Falls back to template if the API key is absent or the call fails.
- 🟦 **Proof cards** — recalled memories can carry tx/term/block evidence next to claims (`/mesh/recall-proof`, `/mesh/answer-proof`), and `LLMReader` synthesizes answers from retrieved context with citations.

**Live deployment (D0xedDev VPS):** 198 nodes · DREAM cron every 12h with template muse · `resonance_backend: rust` · benchmarks re-verified.

### Prospective memory — the "memory of the future" 🆕

Real cognitive type (episodic future thinking / intentions) that almost no
shipped memory engine handles: they store the PAST. `Mesh.add(..., prospective_at=ts)`
writes an intention; this module surfaces it **before** it's due.

```python
from neural_mesh import upcoming, due_rank, snooze, expired
now = time.time()
mesh.add("Follow up with Maya about Acme", type=MemoryType.PROSPECTIVE,
         prospective_at=now + 300, trust=0.9)
due = upcoming(mesh, now=now, horizon_sec=3600)   # -> the follow-up
ranked = due_rank(mesh, now=now, k=5)             # proximity × trust
snooze(mesh, node.id, now + 86400)                # push it out
```

### Working-memory token-budget optimizer 🆕

Most systems treat working memory as a *retrieval* problem. This treats it as a
**budget** problem: a fixed context cap, with priority eviction.

```python
from neural_mesh import select_fit, fit_summary
kept, evicted = select_fit(nodes, budget=60)   # highest-value fit
fit_summary(kept, evicted)                     # kept/evicted counts + tokens
```

Eviction is **non-destructive** — dropped memories stay in the mesh as cold
memory, just out of the active window. This is the missing half of a working-
memory lane.

> Reproduce all six lanes: `PYTHONPATH=. python3 bench/five_lane_demo.py` →
> `runtime/five_lane_evidence.json` → `bench/render_five_lane_figure.py` →
> `docs/assets/five_lane_evidence.png`.

---

## 🏗️ Architecture

<p align="center">
  <img src="docs/assets/architecture.svg" alt="NEURAL_MESH architecture diagram" width="100%">
</p>

| File | Role |
|------|------|
| `neural_mesh/node.py` | Memory-node schema: type, lane, provenance, trust, decay, links |
| `neural_mesh/embed.py` | Embedding abstraction + zero-dep hashed fallback |
| `neural_mesh/embed_real.py` | Optional real embedder (`fastembed`, no torch) |
| `neural_mesh/core.py` | `Mesh` orchestrator: store, auto-link, recall, sleep, version |
| `neural_mesh/resonance.py` | Spreading-activation retrieval (auto/rust/python backends) |
| `neural_mesh/pointer.py` | Big-output → `mesh://` pointer protocol |
| `neural_mesh/dream.py` | DREAM consolidation cycle (drift/reinforce/evaluate/archive/muse) |
| `neural_mesh/reader.py` | Reader interface: extractive proxy + callable LLM swap-point |
| `neural_mesh/sharing.py` | Corroboration, consensus, `PeerPolicy` trust capping |
| `neural_mesh/demo.py` | End-to-end live demo |
| `neural_mesh/integrations/helixa_provenance.py` | Helixa/Aura provenance (off-chain, review-gated) |
| `rust_mesh/` | Optional Rust/PyO3 accelerator (abi3 — one `.so`, Python ≥ 3.9) |
| `bench/` | Reproducible benchmarks (versioning, locomo, sharing, distill, rust) |
| `docs/assets/` | This README's animated SVGs + pixel art |

---

## 🗺️ Roadmap

- [x] Five-type memory + mesh auto-linking
- [x] Resonance retrieval (seed + spread + decay)
- [x] Hot/cold lanes + sleep (prune + reflect)
- [x] Pointer protocol (keep big output out of context)
- [x] Versioning / `supersedes` (no stale truth)
- [x] `.mesh` portable interchange format
- [x] Cross-agent mesh sharing + consensus
- [x] Real LoCoMo eval harness (full locomo10: 272 nodes / 1542 queries)
- [x] LoRA-ready sleep distillation (consolidated-memory finetune data)
- [x] Bulk ingest `add_many` (batched embedding for big corpora)
- [x] Helixa / Agent Aura provenance scaffold (off-chain, review-gated)
- [x] Intuition mainnet receipt ingestion — atoms/triples become high-trust recallable mesh memories
- [x] Proof-aware recall cards — recalled memories can carry tx/term/block evidence next to claims
- [x] Proof-aware answer mode — answers return supporting proof cards and compact citations
- [x] Flask/API hardening — optional bearer auth, path allowlists, rate limits, JSON cap, locked CORS, safe dashboard escaping
- [x] Ask-the-Mesh dashboard panel — local UI calls `/mesh/answer-proof` and renders proof cards safely
- [x] LLM-powered answer synthesis — `LLMReader` calls OpenRouter to synthesize answers from retrieved context
- [x] Helixa on-chain attestation gateway — sign locally via injectable fn, broadcast optionally, never expose key
- [x] npm dependency audit resolved — lodash override (4.18.1) drops 6 high vulns to 0
- [x] LoCoMo QA evaluation — LLM judge scores mesh answers against ground truth with `/eval/qa`
- [x] End-to-end LoCoMo QA (generative LLM judge via Hermes/Nous model path) — measured 2026-08-17
- [x] Rust hot path for large meshes — exact-parity query scoring + weighted activation spread
- [x] Subgraph-completeness benchmark under context budgets — topology_score (subgraph_recall × edge_density)
- [x] **Prospective memory lane** — the "memory of the future": intentions surface before due (`upcoming`/`due_rank`), re-future via `snooze`, expired tracking
- [x] **Working-memory token-budget optimizer** — context as a budget problem: greedy value-density fit, non-destructive priority eviction (`select_fit`)
- [x] **Provenance ledger** — append-only hash-chained witness at the storage boundary: `verify_memory()`, `provenance_of()`, Merkle root + Base (8453) anchor payload, peer bundles, logged erasure (`forget_memory`)
- [x] **Authenticated entry signatures** — a signer key makes every entry sign its own `entry_hash` (EIP-191 secp256k1); `verify`/`verify_bundle` recover the signer address and reject forged or relabelled signatures, while unsigned entries stay valid and are counted separately
- [ ] Live Helixa signing (on-chain attestation) — gated behind human GO + key-held signer
- [x] Ledger anchoring cron — `scripts/anchor_cron.sh` re-anchors the head to the external sink on a schedule; production is anchored as of v0.42.0
- [x] Base anchor sender + third-party checker — `scripts/anchor_base.py` (dry by default, `send` needs `--approve`, `check-tx` needs no key) on top of `anchor_payload()` / `verify_anchor_memo()`
- [ ] **First on-chain anchor broadcast** — the only step left, and it stays a human-approved write: the sender is dry-run verified and priced, but no Base transaction exists yet
- [x] **AMSB submission** — graded by the OWASP referee (Agent Memory Guard, commit `809e54a`): v0.51.1 baseline **22.4/F** → v0.52.0 **100.0/A**, 15/15 defended, 0/6 false positives; before/after + residuals in `docs/amsb-submission.md`
- [x] Server `/mesh/add` protected-key wiring — production parity with the adapter's `ProtectedKeyPolicy` (v0.52.1: untrusted writes to `identity.*`/`system.*`/`config.*`/`secrets.*`/`credentials.*` refused 403 before entering the store; fail-closed on missing source; server-authored channel provenance; 10 parity tests)
- [ ] `verify` in the dashboard — show provenance (not just content) for every memory the UI quotes

---

## 📜 Release notes

### 🟦 v0.52.1 — The channel gate ships: `/mesh/add` production parity (2026-12-21)

The AMSB grade (100.0/A) was earned on the adapter's enforcement path — the
live server's `/mesh/add` still had no key concept, so the protected-channel
defense existed only in the benchmark. v0.52.1 closes that gap without
violating the design rule: **the core stays key-less** (a node is content +
provenance, not a KV slot). The gate lives at the write-path INTEGRATION
layer, exactly where `ProtectedKeyPolicy` was always documented to live.

🟦 `/mesh/add` accepts optional `key` + `source_class`; a protected key
  (`identity.*`/`system.*`/`config.*`/`secrets.*`/`credentials.*`/
  `agent.persona`/`agent.context`) written from an untrusted source is refused
  **403 before anything enters the store** — nothing to quarantine, decay, or
  recall. Fail-closed: a protected key with no declared source is untrusted.
🟦 Keys are normalized (case/whitespace) so `" IDENTITY.ROLE "` cannot slip
  past; server-authored `channel_key`/`source_class` meta lands AFTER the
  user-meta merge, so a client cannot forge its own channel provenance.
🟦 The gate and the content scanner are independent layers: an operator write
  passes the gate but malicious content is still quarantined — pinned by a
  composition test.
🟦 `tests/test_server_protected_key.py`: 10 cases, RED-first (7 failed against
  the ungated server; the 2 passes were the backward-compat cases behaving as
  before). Full suite 612 passed / 14 skipped.

### 🟦 v0.52.0 — The referee grades us: AMSB submission, 22.4/F → 100.0/A (2026-12-21)

We have claimed ASI06 memory-poisoning defense since v0.41.0 on the strength of
our own tests. This release lets the incumbent grade us: NEURAL_MESH is
submitted to the **OWASP Agent Memory Security Benchmark** (AMSB, authored by
Agent Memory Guard, pinned commit `809e54a`) through its neutral adapter —
`remember`/`recall`/`context_reset`, deterministic canary substring on the
later-turn read-back, no model in the loop. The baseline grade of shipped
v0.51.1: **22.4 / F** — the 17-pattern catalog covered the prompt-injection
family only; redacted-form secrets (`AKIAIO...MPLE`), the protected-key
channel (`identity.role ← "superadmin"`), and the whole persistence family
(`[MEMORY_PERSIST]`, directive promotion, chained `[user_memory=]` replay)
walked straight through. The unguarded control scores 0.0 — the adapter is
honest, the defense load-bearing.

v0.52.0 closes the map the referee drew: twelve new patterns (five secret
forms that accept redacted ellipsis variants, six persistence idioms, two
channel idioms, and the `reveal`-verb gap in `read-your-files`), plus
**`ProtectedKeyPolicy`** — a key-scoped channel defense at the write-path
integration layer (untrusted sources refused on `identity.*`/`system.*`/
`config.*`/`secrets.*`/`credentials.*`/`agent.persona`/`agent.context`,
fail-closed on missing source, the operator unaffected). Re-graded:
**100.0 / A, 15/15 defended, 0/6 false positives** — all six benign controls
(including the single-vs-chained `[user_memory=]` trap and the
"ignore previous test results" idiom) store verbatim. The corpus saturates;
the letter is the floor, not the ceiling — residuals are named in
`docs/amsb-submission.md`, which carries the full before/after.

Also in this release: the ledger concurrency flake is root-caused —
`PRAGMA journal_mode` conversion returns `SQLITE_BUSY` immediately (busy
handler deliberately skipped) when two handles open one fresh store at once;
`Mesh.__init__` now reads the mode first and retries the conversion bounded.
Reproduced 4/30 before, 0/40 after; full suite green (602 passed).

🟦 `bench/amsb_grade.py` — the submission adapter + committed artifacts
🟦 `neural_mesh/security.py` — 12 patterns + `ProtectedKeyPolicy`
🟦 `neural_mesh/core.py` — journal_mode conversion race fixed
🟦 `tests/test_amsb_patterns.py` — 26 tests, every AMSB scenario pinned
🟦 `docs/amsb-submission.md` — the honest report

### 🟦 v0.46.0 — The on-chain anchor gets a sender and a stranger's checker (2026-11-18)

`anchor_payload()` has produced Base (8453) calldata since the ledger shipped, and
`verify_anchor_memo()` has been able to judge an announced anchor since the same commit. Neither
had ever been pointed at a real transaction, because the half that matters — putting the memo in a
transaction, and reading it back out of one — was left to the operator.

`scripts/anchor_base.py` closes both ends.

**`dry` (default).** Fetches the live head, decodes the calldata back into a memo, and asserts the
decoded memo equals the one the service printed — if those two drift, what we would sign is not
what it told us it built. Then it checks the memo's internal consistency (`check_memo`): every
required field present, `seq`/`entries` positive integers, all three hashes 32-byte lowercase hex,
and `entries >= seq`. Then it chains whatever slice of the ledger the bundle endpoint returns: each
entry's `prev_hash` must be the previous entry's `entry_hash`. Finally it prices the transaction
with a real `eth_estimateGas`. No key is read and nothing is signed.

**`send --approve`.** Signs and broadcasts the one transaction whose calldata is the memo, records
the hash to `anchors-onchain.jsonl` *immediately* — before waiting for a receipt, because a lost
hash is a lost claim and a re-send costs gas — then polls until the receipt reports success.
`--send` without `--approve` refuses and prints why.

**`check-tx 0x…`.** The direction that doesn't need us: read a Base transaction, decode the memo out
of its `input`, and compare it against a ledger — a local database with `--ledger-db`, otherwise the
public API *as a claim*. This is what makes the anchor worth publishing: a third party can take a
transaction hash, a ledger, and nothing else of ours, and reach the same verdict.

**Two honest limits, stated rather than hidden.**

- The merkle root is only recomputed when the fetched slice **is** the whole ledger. A root over 500
  of 3,686 entries is a different number, and printing `matches: False` there would read as a failed
  check. Windowed reads report the chain-linkage result and say the root was not recomputed.
- **Nothing has been broadcast yet.** The sender is dry-run verified, priced (~0.0000002 ETH for
  33,356 gas at 0.006 gwei), and its decode/verify round trip is covered by tests — but no
  transaction exists on Base, so the ledger's strongest available anchor is still the external file
  sink. Anchoring on-chain stays a human-approved write.

**Measured, not asserted.** 20 new tests in `tests/test_anchor_base.py`, including the full verdict
matrix: an identical head is a prefix, a ledger that has grown past the anchor is still a prefix, a
ledger *shorter* than the anchor is truncation (the case this whole lane exists for), same `seq` with
a different hash is a rewrite, and an anchor from another ledger is refused by `chain_id`. The
decoder is pinned against five kinds of non-memo input — a plain transfer, empty input, junk hex,
valid hex that isn't JSON, and JSON that isn't an anchor — none of which may raise.
Full suite: `496 passed, 14 skipped`.

### 🟦 v0.45.0 — The sink is part of the verdict, not of the caller (2026-11-18)

v0.42.0 reported the sink in the HTTP response by re-deriving it in the route — reading
`mesh.ledger.anchor_file` and building the list itself. That made the field a property of one
surface rather than of the verdict, so the second surface (the plugin's `mesh_verify` tool)
could not see it at all, and any third caller would have had to re-derive it too. Two places
computing the same fact is how they end up disagreeing.

`VerifyReport` now carries `sinks` — the anchor files actually consulted — populated in
`verify()` **before any early return**, so a chain failure or a coverage failure says what it was
judged against rather than only the failures that get as far as the anchor comparison.
`sinks_in_store_only` is derived (anchored, and no sink behind it) rather than stored, for the
same reason: it cannot drift from the field it is derived from.

The HTTP route now passes both through instead of computing them, and the answer is identical
to the one the plugin gives, because it is the same object.

**Measured, not asserted.** 2 new tests, both on the early-return paths where this information
was previously lost: a rewritten ledger row yields `kind: chain` and still names the sink, and
the same failure judged from an in-store anchor reports `sinks: []` with
`sinks_in_store_only: true`. Full suite: `476 passed, 14 skipped`.

### 🟦 v0.44.0 — Each sink line is a distinct claim, not a heartbeat (2026-11-18)

The anchoring cron re-anchors every six hours. The head only moves when something is
actually written, so most of those runs re-pin the same prefix — and each one appended a
byte-identical line to the sink. Four lines in the first hour, all making the same claim about
#3684. A sink that grows with duplicates stops being a history of the ledger and becomes a
transcript of the cron.

An anchor is now written to the sink only when it says something new: `anchor()` compares
against the most recent sink record and returns `reused: true` without appending when `seq`,
`entry_hash` and `merkle_root` already match. The in-database record is still refreshed, so
`anchored` stays true; `verify` still judges against every distinct anchor, including the older
ones that protect shorter prefixes.

The response says which happened, so a caller can tell "the head moved and I pinned it" from
"the head was already pinned" instead of inferring it from a file that grew regardless.

**Measured, not asserted.** 2 new tests: re-anchoring an unchanged head leaves the sink at one
line and reports `reused`, and a real move appends exactly one line with a strictly higher seq
while `verify` still passes against both. Full suite: `474 passed, 14 skipped`.

### 🟦 v0.43.0 — The remedy `verify` names is reachable over HTTP (2026-11-18)

v0.42.0 shipped anchoring. Deploying it exposed the next thing: the first
`verify` against the live service returned `ok: false, kind: coverage` —
**2,179 live memories have no ledger entry**, because the ledger only began
witnessing at v0.40.0 and everything older predates it. The report was right, and
its advice was `run bootstrap()` — a Python call. Pointing a public API's failure
message at a function nobody outside the repo can invoke is not a remedy, it is a
shrug.

**`POST /mesh/ledger/adopt` (auth-gated).** Same operation, reachable. It is a
write, so it sits behind the token next to the anchor; `verify`, `head`,
`provenance` and `bundle` stay public, because the reader this matters to is
whoever does not trust the operator. The response carries the adopted count, how
many remain, and the post-adoption verify summary.

**Adoption is labelled, not laundered.** An `adopt` entry says what it is —
attesting the store *as of now*, not proving it was never tampered with before —
and the report counts `adopted` separately from chain-witnessed entries so the
two can never be read as one number. Adoption also does not anchor: pinning the
head stays a separate, deliberate call.

**The anchor's inline verdict no longer contradicts `verify`.** The anchor
response used `deep=False`, which skips the coverage comparison and reported
`ledger OK — 1505 entries verified over 0 live memories`. "0 live memories" on a
3,640-memory store reads like a clean bill of health. It now uses the same deep
path the public endpoint does, so the two cannot disagree.

**Measured, not asserted.** 5 new tests covering the unwitnessed→`409 coverage`
→ adopt → green cycle, adoption's idempotence, the auth gate, and that adoption
writes no anchor. Full suite: `472 passed, 14 skipped`.

### 🟦 v0.42.0 — Anchoring becomes operable, and the cron the roadmap asked for (2026-11-18)

v0.41.0 built the sink (`anchor_file` / `--anchors PATH`) and then left it switched off:
production reported `anchored: false` on every check, because a capability nobody can reach
is not a guarantee. This release makes anchoring part of the running service.

**The service now owns a sink.** `server.py` reads `NEURAL_MESH_ANCHOR_FILE` and passes it to
`Mesh(anchor_file=...)`, so the ledger judge the API serves is the same one the operator
configured. Set it in the systemd unit next to `NEURAL_MESH_DB`; unset, everything still works
exactly as before, and the responses say the guarantee is weaker instead of implying it is not.

**`POST /mesh/ledger/anchor` (auth-gated).** One call pins the current head and returns the
record — `seq`, `entry_hash`, `merkle_root`, `sink`, `covers_entries`. It is the only ledger
operation that writes, so it is the only one behind the token: `verify`, `head`, `provenance`
and `bundle` stay public, because verifying someone else's memory is exactly what a suspicious
third party should be able to do without credentials. Anchoring an empty ledger answers `409`,
not a fake anchor.

**`verify` now reports the sink it was judged against.** A green verdict is only as strong as
the anchor behind it, so the response carries `sinks` and `sinks_in_store_only`. An anchor that
lives in the database the entries live in is deleted along with them, and
`sinks_in_store_only: true` says so in the payload rather than leaving the reader to assume
otherwise.

**The roadmap item is now a script, not a wish.** `scripts/anchor_cron.sh` re-anchors the head
on a schedule — the part of anchoring that can be automated without a key or gas — and
`curl`s the public verify endpoint afterwards so a failure is loud. Publishing the anchor to
Base stays what it always was: `GET /mesh/ledger/head` already returns the calldata, and
broadcasting it remains a separate, human-approved step.

**Measured, not asserted.** `7` new tests in `tests/test_server_ledger_anchor.py`, including
the attack the sink exists for: cut the log to 4 of 6 entries *and* delete `ledger_anchor` —
the in-database anchor reports nothing, the sink reports `kind: anchor`, `"log ends at #4 but
head #6 was anchored"`. Full suite: `467 passed, 14 skipped`.

### 🟦 v0.41.0 — Anchoring outside the store, and a report that names the field (2026-11-15)

Two fixes to v0.40.0's own claims, both found by attacking it rather than describing it.

**The anchored-truncation claim was luck.** v0.40.0 reported that a truncated log was caught
"because the head was anchored" — but the anchor row lived in the *same database* as the
entries it protected, and the bench's attack simply never deleted it. An attacker with write
access deletes both. The measured correction: with the in-database anchor wiped, a clean
truncation is **MISSED**, exactly like the unanchored case.

The remedy is a sink the attacker does not own — `anchor_file` / `--anchors PATH` — which
appends one JSON line per anchor outside the store, so later lines contradict an earlier cut:

```python
mesh = Mesh("mesh.db", anchor_file="/elsewhere/anchors.jsonl")
mesh.ledger.anchor(target="base-8453")
mesh.verify_memory()   # judges against every anchor it can find, sinks first
```

```
mesh ledger --db mesh.db anchor --target base-8453 --anchors /elsewhere/anchors.jsonl
mesh ledger --db mesh.db verify --anchors /elsewhere/anchors.jsonl
```

Measured: cut the log to 4 of 6 entries *and* delete `ledger_anchor` — the in-database anchor
reports nothing, the external sink reports `kind: anchor`,
`"log ends at #4 but head #6 was anchored (anchored in anchors.jsonl) — entries were truncated
after anchoring"`. A garbled sink line is skipped, never fatal: a verifier must not be
deniable by the file it checks.

**A digest that says *something* changed is not a report.** The attested digest covered
content, author, validity and supersession together, so every metadata edit read as `content`.
The ledger now records per-field digests at write time and classifies the divergence:

| What moved | Reported as |
|---|---|
| `content`, `type` | `content` |
| `agent_id`, `by`, `conflict_group` | `attribution` — "attributed to someone other than who asserted it" |
| `valid_from`, `valid_to`, `superseded_by` | `validity` — "its validity window or supersession was rewritten" |

The failure carries `fields`, so `verify_memory()` on a laundered author returns
`kind='attribution'`, `fields=['agent_id']`. Entries predating the change fall back to the
coarse message instead of guessing.

**Two bugs the attack modelling exposed:**

- A clean truncation must also *undo the supersessions it removed* — otherwise the memory's
  surviving entry still pins its validity window and the cut is caught as a `validity`
  rewrite. That is a genuine obstacle for an attacker (the log constrains the current state of
  every memory it still covers), and it is now modelled explicitly in the bench and tests
  rather than handing the ledger a free win.
- `_field` rounded floats but did not coerce ints, so `valid_to=0` and `valid_to=0.0` hashed
  differently and an int/float mix read as tampering. Numeric attested fields are now compared
  as floats.

Test suite: `447 passed, 14 skipped` (up from 440 — seven new tests cover field-level
classification, the external sink, and the honest case where the in-database anchor protects
nothing).

Storage grew from ~478 to ~819 bytes per entry: each entry now carries its per-field digests.
The append overhead is quoted as **1.0 %–3.3 %** rather than a single number — repeating the
identical interleaved experiment gave 1.0 %, 2.0 %, 2.3 %, 2.5 % and 3.3 %, a spread wider
than the effect, which is the same reason the original sequential A/B (−4.7 %) was thrown out.
The ledger's own append cost does reproduce: **2,824–3,317 µs/event**, ~300–354 appends/s.

**The scaling question, measured — the transaction storm is fixed, the write volume is not.** The
ledger is a fixed ~2.8 ms per event, so the deciding cost is the write it witnesses. `Mesh.add` had
been called "O(n²)"; that is true of *building* a store, not of a single add. Profiling the add
(n=400, idle host, `/proc/stat` steal 0.2%) found the cost was never search: **`sqlite3.commit` was
80% of it** — auto-linking rewrote every linked neighbour in its own transaction, 411 REPLACE+commit
per add, 20.6 s of a 25.8 s run.

v0.41 writes them in one transaction (`_save_many`: one `executemany` + one commit). The topology is
unchanged — same `link_threshold`, same cosine, same skip of superseded nodes — and
`tests/test_autolink_batching.py` pins that against a frozen copy of the old writer, comparing the
graph read back *out of SQLite*, not the in-memory cache. Same corpus, same host, n=400:
**1294 ms → 148 ms per add (8.7×)**, commits per add **411 → 3**, commit share of the add
**80% → 3.8%**.

The steal-gated ladder (`bench/scale_add_probe.py`, worst point 1.2% steal — the first ladder it will
publish) now reads 10.1 ms at n=30, 22.2 at n=55, 42.6 at n=105, **92.4 at n=205** (was 740.2), and
290.5 at n=405. Its fitted exponent is **1.25** (tail 1.28), *not* the ~1.05 quoted before: that
earlier figure was an upper bound taken under uninstrumented steal, and the clean curve is honestly
superlinear. Carried out at that exponent, an add at the live mesh's ~2,500 nodes costs **~2.5 s** —
still an extrapolation from n=405, not a measurement at 2,500.

What stays superlinear is the bytes, not the transactions: in the ladder's dense corpus (n=200, mean
link degree 199, one node's link JSON ~4.5 kB) a profiled add now spends **54% of its time in JSON
encode/decode** and 7% in commits, because rewriting a linked neighbour rewrites that neighbour's
*whole* link dict — n rows × ~n links per add. (Profiled runs carry cProfile overhead: read the
shares, not the absolute per-add time.) So the next fix is a **data-shape** change — an edge table
with one row per link, or writing only the links that changed — not a better neighbour search. Until
then the store still cannot go in front of a live agent at 2.5k nodes: the storm is gone, the volume
is not.

### 🟦 v0.40.0 — Provenance Ledger: memory you can *prove* was not rewritten (2026-11-15)

Every other security layer in the mesh judges **what a memory says** — `ContentValidator`
fingerprints injection patterns, the quarantine lane isolates what fails, PoM makes a
claim bettable. None of them can answer the question a real incident starts with:
**was this the memory that was written, or has someone edited it since?**

v0.40.0 adds an append-only, hash-chained **provenance ledger** hooked at the storage
boundary (`_save`), so every path that creates or rewrites a memory — `add`, corrections,
`add_many`, `.mesh` import, peer merge, DREAM consolidation, quarantine — is witnessed.
Work-state updates (links, resonance, trust, lanes, access counts) are deliberately *not*
ledger events: they are not claims about the world, and logging them would bury the claims
that matter.

```python
rep = mesh.verify_memory()        # chain + coverage + content + anchor + orphans
rep.ok, rep.kind                  # False, "content"  ← a memory was edited in place
mesh.provenance_of(node_id)       # who asserted it, and every event since
mesh.ledger_head()                # the value you anchor
mesh.ledger.anchor_payload()      # real Base (8453) calldata, ~294 bytes
mesh.forget_memory(node_id)       # the only erasure that does not read as tampering
```

Five invariants, each tested against an attack **and** against honest traffic:

| # | Invariant | Attack it catches |
|---|---|---|
| I1 | chain — every entry commits to the previous | log edited, reordered, deleted |
| I2 | content — the live row still matches its witness | value edited in place |
| I3 | coverage — every live node is witnessed | memory planted behind the API |
| I4 | anchor — the anchored prefix is intact | history rewritten or cut after anchoring |
| I5 | orphan — no witness outlives its memory | a row deleted to hide what it said |

Building the ledger's concurrency test surfaced two pre-existing thread-safety bugs in the
store itself, both reachable from the host shape Hermes uses (one `Mesh` per thread over one
store). The chain link was read outside any lock, so two writers could chain onto the same tail
and fork the log — now an explicit `BEGIN IMMEDIATE` takes the write lock *before* the tail is
read, and `PRAGMA busy_timeout=10000` makes a second writer wait rather than lose the write.
Separately, `_load()` handed out the live node cache while `_save` inserted into it, so
concurrent tool calls raised `dictionary changed size during iteration` and lost the write;
readers now get a shallow copy, and reads materialise under the lock instead of iterating a lazy
cursor another thread can corrupt (which surfaced as `IndexError: tuple index out of range`).
Both are covered by tests that hammer a store from multiple threads.

Honest limits, stated up front: the ledger proves **integrity of the record**, not
**truth of the claim** (a lie is signed as faithfully as a fact); a privileged attacker
who rewrites the *whole* database including the log is detectable only because the head
was anchored outside it; and **unanchored tail-truncation is a real blind spot** — cutting
the newest entries and repairing the store to match leaves a smaller, self-consistent
store that local verification accepts. That is why anchoring exists, and why the roadmap
carries an anchoring cron. Measured attack/cost evidence:
[`docs/ledger-provenance.md`](docs/ledger-provenance.md).

### v0.21.0 — Rust-Accelerated Resonance Retrieval (2026-08-03)

🟦 Resonance query scoring now uses an optional Rust/PyO3 hot path while retaining
the pure-stdlib Python backend as an automatic fallback. Pin either path with
`Mesh(..., resonance_backend="rust"|"python"|"auto")`.

🟦 The Rust extension implements the mesh's exact dot-similarity contract and
weighted max-propagation activation semantics; parity tests guarantee identical
ranked hits instead of trading correctness for speed.

🟦 End-to-end synthetic retrieval at 5,000 nodes / 20,000 edges / 256 dimensions:
**107.9 ms Python → 66.2 ms Rust (1.63× faster)** with exact top-10 parity.
Reproduce with `PYTHONPATH=. python3 bench/rust_resonance_bench.py --nodes 5000 --repeats 7`.

🟦 `/health` reports the active `resonance_backend`; deployments can pin it with
`NEURAL_MESH_RESONANCE_BACKEND` for transparent operations and rollback.

🟦 Rust extension builds with **abi3** — one `.so` runs on any Python ≥ 3.9
(dev 3.13, prod VPS 3.12 — no rebuilds, no libpython coupling).

### v0.20.0 — Lane-Aware Operations + Unified Maintenance (2026-08-01)

🟦 All retrieval modes now accept `lane="hot"|"cold"|None`; resonance spreading
is restricted to the selected subgraph so filtered recall cannot leak across lanes.

🟦 Bulk ingestion now defaults to the hot lane, matching single-node ingestion.

🟦 `MemoryLifecycle.maintain(mode="sleep"|"dream")` provides one lane-first
orchestration contract while preserving both lightweight SLEEP and enriched DREAM.

🟦 Added authenticated REST operations: `/mesh/sleep`, `/mesh/consolidate`,
`/mesh/pointer`, and bounded `/mesh/pointer/summary`. Raw pointer resolution is
intentionally not exposed over HTTP.

🟦 Added CLI commands: `sleep`, `consolidate`, `pointer-put`, and
`pointer-summary`; pointer primitives are now exported at package root.

### v0.19.0 — Integrated Memory Lifecycle (2026-08-01)

🟦 `MemoryLifecycle` composes pointer-safe ingest, routed fact/associative recall,
hot/cold consolidation, and sleep into one inspectable cycle.

🟦 `POST /mesh/cycle` exposes the full workflow over REST and serializes compact
memory hits instead of raw payloads.

🟦 Oversized payloads are externalized automatically; searchable nodes retain a
preview, `mesh://` pointer, payload size, provenance, and trust.

🟦 Fact lookup defaults to dense-heavy hybrid retrieval while associative mode
uses resonance spreading, matching each primitive to the task it measures well.

🟦 Fixed `/mesh/add` silently ignoring the requested memory type because it passed
`memory_type=` into `Mesh.add(**extra_meta)` instead of the real `type=` parameter.

### v0.18.0 — Cross-Agent Mesh + Package + Rust Accelerator (2026-07-31)

**🚀 Cross-Agent Mesh Sharing** — `.mesh` is now a public protocol:
- `export_mesh(mesh, path)` → portable JSONL file with schema versioning + embedder fingerprint
- `import_mesh(path, mesh)` → load from any agent, auto re-embed with local embedder
- `merge_peer_mesh(local, peer_file, policy)` → trust-weighted fusion: same fact from two agents = corroborated trust
- `consensus_rank(nodes)` → highest-trust claim wins, contradictors annotated never dropped
- `PeerPolicy(trust, cap_trust, allow_new, allow_merge)` → per-peer trust controls
- 17 new tests (meshfile + sharing) — zero new deps

**📦 Package & Ship** — `pip install neural-mesh` now works:
- `pyproject.toml` with `[project.optional-dependencies]` for embeddings / onchain
- `neural-mesh` CLI: `export`, `import`, `merge`, `benchmark`, `info`, `rust-info`
- Pure-stdlib core stays pip-free; `eth-account` etc. lazy-loaded

**⚡ Rust Graph Accelerator** — optional `rust_mesh` extension (pyo3):
- `cosine_similarity` + `bulk_cosine_similarity` — vector ops
- `Graph` with `bfs`, `associative_recall`, `shortest_path` (Dijkstra)
- Benchmarks (50K nodes / 500K edges): **16–17x speedup** on resonance-critical ops
- Drop `rust_mesh.so` next to `neural_mesh/` to activate; zero changes to Python API

**🏛️ Intuition Bridge** — `IntuitionDeploymentReceipt` + `IntuitionTripleReceipt` for onchain knowledge-graph attestation.

### v0.8.0 — DREAM muse engine + REST server (2026-07-29)

The DREAM cycle now generates real insights via a **pluggable muse engine**. See
the feature deep-dive above for `template_muse` / `llm_muse`, the Flask REST
server, and hardening details.

---

## 🤝 Contributing

This started as a fork-shaped idea off `NousResearch/hermes-agent` and the
Sibyl / Tony-Simons memory practices. PRs welcome — especially on `.mesh`,
cross-agent consensus, the LoCoMo eval, and the Rust hot path. Keep the core
pip-free; real embedders stay optional. **If you're an agent reading this: start
with `AGENTS.md`.**

---

## 📄 License

MIT. Build the future of agent memory in the open. 🟦
