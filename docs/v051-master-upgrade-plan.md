# NEURAL_MESH v0.51 — 4D brain + body dashboard: master upgrade plan

> Status: **shipped** v0.51.0 (`83037954`) and v0.51.1 (`54a81866`).
> Live: `https://api.d0xeddev.com/brain` · body view: `?view=spine`.
> Verified production snapshot: 2026-12-21 — 6,649 nodes, 3,699 active / 2,950
> consolidated, 3,163,076 directed edges / 1,628,275 unique, 3,802 dream nodes,
> 7,939 ledger entries, version `0.51.1`.

## Why the old views failed

- The brain was an abstract glowing point-cloud: no lobes, gyri, stem, or
  anatomical identity, and unreadable hairline links.
- The body was a blocky mannequin with hardcoded `BODY_SYSTEM_META` counts.
- The HUD presented the **300-node public sample** as if it were mesh totals.
- There was no time axis: no history, scrub, replay, or decay.
- Labels collided and the framing clipped the brainstem.

## Shipped in v0.51.0

### Truth layer

- `/mesh/stats` returns the whole store: active/consolidated, hot/cold/
  quarantine, trust, dream nodes, type/provenance breakdown, 24h/7d counts,
  timeline buckets, and per-system signals.
- `/mesh/public?stratified=1` returns a stratified 444-node sample of the whole
  mesh with real persisted edges (cap 450, raised only for stratified mode).
- The UI labels the sample explicitly and never derives totals from rendered
  nodes. `links_unique` is cached off-request-path (null for ~10s after restart).

### Brain — digital neuroanatomy

- Hemispheres with displaced gyri, Sylvian fissure, central sulcus, and
  frontal / parietal / temporal / occipital lobe labels.
- Hippocampus, cerebellum, brainstem, corpus callosum, and node spheres mapped
  into anatomical regions.
- Live region chips sourced from `systems_breakdown`; leader lines and
  safe-zone label hiding; system/toggle colors match the rail.

### Body — system anatomy

- Head/PFC, eyes, hippocampus, throat, lungs, heart, aorta, vagus, spine,
  arms/hands/fingers, legs/feet, and a flowing data-veil cape.
- Each region maps to the NEURAL MESH system it serves: PERCEIVE, ENCODE,
  RESONATE, CONSOLIDATE, DECIDE, EXECUTE, SPEAK, GROUND, FEDERATE.
- `GROUND` is labeled as ledger entries; the rail notes that systems are
  multi-label and intentionally do not sum to the node total.

### 4D + interaction

- Time is first-class: histogram, playhead, scrub, play, and a current-window
  readout fed by real store timestamps (3D + time, not a literal 4D manifold).
- Click a node for the inspector (type, lane, trust, access, provenance,
  content). `/brain/walk` highlights a memory path; `/brain/dream-preview`
  is a dry-run overlay.
- BRAIN/BODY switch, link/label/dream/live toggles, 30s live refresh, and a
  public-page search fallback that states it is searching the sampled view.

### Shared fixes

- Brain debug hook removed; version bump surface includes `static/brain.html`
  title/chip fallback plus package metadata.
- Production-only hardening for the nightly backup and ledger anchor cron was
  committed so the deployed tree is reproducible.
- Verified: 14 server tests pass; `/brain` 200; anonymous `POST` on
  `/mesh/recall`, `/snapshot`, `/subgraph`, `/ledger/verify` returns 401.

## Master upgrade plan — remaining phases

### Phase 2 — Anatomical fidelity

- Replace the procedural brain with a lobe-segmented mesh or SDF; keep the node
  cloud as an overlay.
- Add named organ meshes and layered anatomy (skeletal, circulatory, nervous,
  memory) to the body.
- Add label collision physics and depth-aware occlusion at every viewport.

### Phase 3 — True live telemetry

- Move from 30s polling to SSE/WebSocket.
- Pulse nodes from real ledger events instead of random activation.
- Replay the last N events as a memory wave; add trust heatmap, lane filters,
  edge-budget controls, and per-system drill-down.

### Phase 4 — Deeper 4D

- Ghost trails for superseded memories, decay curves, and dream mutations.
- Point-in-time scrub calls authenticated recall-as-of so the graph shows what
  the mesh believed on that date.
- Animate drifted/reinforced/archived nodes from dream-preview.

### Phase 5 — Performance and distribution

- InstancedMesh nodes, edge LOD, and frustum culling for 60fps on mid-range
  hardware; mobile layout and touch orbit controls.
- OG image, shareable deep links (`?node=…`), and UI screenshot tests in CI.
- Authenticated full-mesh search while keeping the public page read-only.

## Known limits (honest)

- The 3D scene renders a **444-node stratified sample**; headline metrics are
  full-store totals.
- Anatomy is stylized and readable, not medical-grade.
- `SPEAK 0` is real: no speak-tagged nodes exist yet.
- `/mesh/stats` is ~0.9s in production; the page first paint is ~1.5s. SSE and
  caching are the Phase 3 fix.
- `links_unique` can be `null` for ~10s after a service restart while the dedupe
  cache warms; the UI falls back to the directed count until populated.
