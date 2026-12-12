# Gemini 4 Carbon & Neon Manuscript Workflow Playbook (Antigravity)

This playbook defines reliable, verifiable workflows for **Gemini 4 Carbon** and **Gemini 4 Neon** in **Google Antigravity** without relying on fragile persona prompts or unverified model assumptions.

---

## 1. Model Selection & Execution Principles

- **Use the Active Selected Model Directly by Default**: Both **Gemini 4 Carbon** and **Gemini 4 Neon** handle demanding multi-step reasoning, mathematical auditing, and multi-file editing; Neon also serves effectively as a high-efficiency planner/orchestrator across multi-file LaTeX projects, while Carbon provides maximum reasoning depth on intricate proofs and architectural framing.
- **Do Not Hard-Assume Subagent Tier IDs**: Antigravity's `invoke_subagent` exposes `inherit`, `flash`, `flash_lite`, and `pro` tiers (which are platform-routed rather than permanently bound to a single named codename). Default to `Model: 'inherit'` unless the user explicitly asks for a lighter (`flash`) or heavier (`pro`) subagent tier.
- **Same Scientific Acceptance Bar on Every Model**: Agreement between two models is **never** a mathematical proof or citation verification. Every task below ends with an objective check the author (or compiler/script) can verify directly.
- **Respect Single-Agent Constraints**: Every operation below has a complete single-agent execution path. Never spawn subagents or recommend multi-agent shortcuts (`/boost`) if the user asks for a direct, inline, or no-subagent pass.

---

## 2. Four Core Manuscript Operations & Verification Contracts

### Operation 1: Proof, Bound & Assumption Audit
- **Bounded Context to Load**: Exact theorem/lemma statement, upstream definitions/macros, the proof block (main text + appendix), and the relevant card in [quantum-rigor-and-referee-checklist.md](./quantum-rigor-and-referee-checklist.md).
- **Procedure (Anti-"Derivation Smoothing")**:
  1. List every hypothesis stated inside the theorem and verify where each is used—and conversely whether the proof invokes unstated assumptions (commutativity, independence, boundary conditions, odd distance, constant check weight).
  2. Check index domains, Hilbert-space dimensions, inequality directions, norm conversions (e.g., $\frac{1}{2}\norm{\cdot}_\diamond$ vs. $\norm{\cdot}_\diamond$, trace vs. Frobenius/operator norm), and at least two Concrete Test Cases (e.g., $p \to 0$ and small even distance $d_{\mathrm{eff}} = 4$).
  3. Pinpoint the **first** unsupported inference (`file.tex:line`, `Eq. (X)`) and mark unproved bridges `% TODO(rigor): ...` rather than smoothing over them.
- **Author Verification**: Reproducing the short counterexample or limiting-case algebra directly on the flagged equation.

### Operation 2: Prose Polishing & Notation Alignment
- **Bounded Context to Load**: Target `.tex` section(s), preamble macro block, scoped `notation_ledger.md` (in scratch), and active Claim-Evidence Map.
- **Procedure (Surgical Preservation)**:
  1. **Protected Invariants**: During prose copyediting, never silently alter mathematical expressions, `\label{}`/`\ref{}`/`\eqref{}`/`\cite{}` keys, numerical values, asymptotic symbols ($\mathcal{O}, \Omega, \Theta, \tilde{\mathcal{O}}$), inequality directions, probability denominators (per-round vs. per-gadget, conditional vs. joint), or epistemic hedges (`suggests` / `extrapolates` $\not\to$ `proves` / `demonstrates`).
  2. Justify any intentional mathematical or terminological fix explicitly in your summary.
  3. Keep clean Physical Review prose: strong topic sentences, direct active verbs, concrete physical mechanisms instead of promotional adjectives, and properly escaped `%` (`0.82\%`) and `_` outside math mode.
- **Author Verification**: Inspecting the compact diff + running `audit_aps_manuscript.py` + building the root manuscript with `tectonic`.

### Operation 3: Translating Code & Simulation Outputs into Manuscript Text
- **Bounded Context to Load**: Target figure/table script, config/CLI launch files, raw output data/logs, and target `.tex` section.
- **Procedure (End-to-End Provenance)**:
  1. Trace `manuscript number / figure curve -> plotting script -> raw dataset / seed / config`.
  2. Never copy a default hyperparameter from Python/Rust/C++ source code and report it as the experimental setting unless the actual run config or output header confirms it!
  3. Record shot counts $N$, failure counts, error-bar definition, and whether data points are measured vs. fit/extrapolated; mark missing run metadata `% TODO(data): confirm ...`.
- **Author Verification**: Recomputing any quoted scalar/ratio with its exact units and uncertainty from the cited data file.

### Operation 4: Author-Side Mock Refereeing & Rebuttal Drafting
- **Bounded Context to Load**: Reachable manuscript tree, [quantum-rigor-and-referee-checklist.md](./quantum-rigor-and-referee-checklist.md), and (for rebuttals) the verbatim referee reports + git/LaTeX diff.
- **Procedure**:
  1. Distinguish author-side pre-submission critique from confidential third-party peer review (per APS AI policy).
  2. In rebuttal letters, generate point-by-point responses **only** for changes actually completed in the `.tex` files, keeping remaining experiments/proofs visibly tagged `[TODO]`.
  3. If `latexdiff` is requested and installed, generate the diff `.tex`, compile **both** the clean manuscript and the `latexdiff` manuscript with `tectonic`, and update equation/page pointers after compilation.

---

## 3. Clean Delegation Rules (When Subagents Are Requested)

Because Antigravity subagents start with a **fresh conversation context**, follow strict hygiene whenever parallelising a large whole-paper pass:

1. **Single Edit Owner**: Parallelize **read-only** audits (`research` for codebase/data provenance scouting; `self` for bounded proof-card or style-audit slices), and merge all `.tex`/`.bib` edits in **one** owning agent so macros and cross-references never collide.
2. **Explicit Subagent Briefs**: Pass each subagent: (a) the exact manuscript root path, (b) its bounded file list, (c) path to `notation_ledger.md` if applicable, and (d) an explicit read-only output format anchored to `file:line`.
3. **Tool Capability Matching**: Remember that the built-in `research` subagent runs in a read-only sandbox **without** network access—use `research` for local `.tex`/`.bib`/codebase exploration, and perform live web DOI/arXiv verification in a network-capable session (`search_web` in main thread or `self`).
4. **Optional Antigravity Slash Commands**: Recommend `/plan` or `/grill-me` when resolving structural framing/outline decisions upfront, and `/boost` (where available on the user's plan and when multi-agent verification is desired) for final pre-submission verification gates.
