---
name: quantum-paper-writing
description: >-
  Plan, draft, revise, illustrate, review, and release quantum-computing and
  QEC research papers (targeting Quantum or PRX Quantum / APS) using Yiming
  Zhang's writing style, Tectonic LaTeX workflow, and Gemini + GPT multi-agent
  coordination. Use whenever starting a new paper repo, planning paper
  structure, drafting or rewriting LaTeX prose, plotting 2D figures or Stim
  detector slices (Gemini), modeling and rendering 3D spacetime diagrams (GPT),
  running mock-referee or citation audits, writing cover letters or appeals, or
  packaging arXiv and public companion repositories.
---

# Quantum Paper Writing & Multi-Agent Coordination

Produce clean, concise, publication-grade quantum-computing manuscripts built
with **LaTeX + Tectonic** (never Typst for papers), aligned to the author's
direct technical voice and proven **Gemini + GPT** division of labor.

---

## 1. Multi-Agent Ownership Split

Coordinate across models with strict single-writer boundaries so prose voice,
2D visuals, and 3D geometry never collide:

| Role / Area | Model | Owns | Key Discipline |
| :--- | :--- | :--- | :--- |
| **Orchestrator** *(optional 3-role mode)* | **Gemini 4 Neon** | Author alignment, `AGENTS.md`, `justfile`, maturity tags, cross-checks, git sync | Shields author from raw worker noise; gates writing until structure is approved. |
| **Prose & 2D Figures** | **Gemini 4 Carbon / Neon** | All `.tex` prose, equations, captions, `.bib`, Matplotlib plots, 2D patch/circuit/ZX schematics, Stim `detslice-with-ops`, final SVG/PDF panel assembly | Sole owner of manuscript prose through every revision pass; preserves concise human cadence. |
| **Structure, 3D Renders & Review** | **GPT-6.3 Astra** *(via T3 Code `delegate_task` / `astra-orchestrator`)* | `PAPER_PLAN.md` outlines & scope trade-offs, **3D spacetime modeling & rendering** (Three.js or Sculta), strict read-only referee/claim audits, hard circuit/math optimization | Never edits manuscript prose directly during review or figure tasks; supplies crisp plans, verified 3D assets, and evidence-backed review findings. |

**Voice calibration across models:** GPT tends toward defensive, over-qualified
prose; Gemini can turn verbose or promotional. Use GPT to stress-test claims,
plan architecture, and build 3D geometry, while keeping **Gemini as sole prose
owner** under the hard style rules below.

---

## 2. Core Workflow & Human-in-the-Loop Discipline

1. **Plan and align before writing prose.** When starting a paper, first gather
   evidence, propose **title candidates** (single-clause, direct, no colons or
   dashes), confirm the **target venue** (*Quantum* single-column vs. *PRX
   Quantum* two-column), and draft a structured `PAPER_PLAN.md` with explicit
   scope trade-offs and a 2D-vs-3D figure plan. Do not write body `.tex`
   sections until the author approves the structure.
2. **Incremental writing for live research.** Tag sections and figures
   `[SETTLED]`, `[INTERFACE-FROZEN]`, or `[EVOLVING]`. Treat upstream research
   repositories as **strictly read-only**. Copy frozen data snapshots into
   `data/` with provenance records (`data/PROVENANCE.md`), verify reported prose
   numbers against raw data programmatically, and mark unfinished live claims
   with `% TODO(evolving-...): ...`.
3. **Draft body first, Abstract and Introduction last.** Write core technical
   sections first; leave Abstract and Introduction for last (or revise them
   after results settle). Only include active sections in `main.tex`.
4. **Strict scope discipline (hard rule).** When asked to change ONLY a figure,
   ONLY citations, or ONLY one paragraph, **never silently modify untouched
   prose**. During PDF-comment review passes, apply exactly what the author
   flagged and keep diffs tight. Expect voice-dictated QEC terms in comments
   (e.g., *hard-mod/Hartmann* = Hadamard, *poly* = Pauli, *steam* = Stim,
   *white block* = Y block, *working block* = walking block).
5. **Protect the voice during review revisions.** Address valid technical
   objections cleanly without bolting on defensive caveat clauses or bloating
   paragraphs. If reviewer-driven edits clutter the prose, rewrite cleanly
   rather than patching qualifiers onto every sentence.
6. **Cut low-ROI complexity.** Prefer clean plots over dense numeric tables
   (use tables only for compact headline summaries or visual primitive tables
   with 3D/ZX thumbnails). Omit minor protocol tweaks or side experiments that
   complicate the story without clear advantage.

---

## 3. Non-Negotiable Writing & Style Rules

1. **Press-conference principle (anti-defensive).** Organize the paper around
   its strongest supported contribution. Never write a project diary, lab-log
   chronology ("we first tried X, then Y failed"), or self-audit. Never use
   self-undermining phrasing (*"unfortunately"*, *"merely"*, *"only achieves"*,
   *"still lags"*, *"limited improvement"*).
2. **Zero code or development leakage.** Never put repository internals,
   development codenames (`unified`, `legacy`, `XXZ elbow`), commit hashes,
   cluster names, script filenames, Rust/API names, raw `1536/1536` shot
   fractions, or undefined shorthand (`nnz`) in academic prose.
3. **Hard punctuation and numeric rules:**
   - **Zero** em-dashes (`---` / `—`) and **zero** prose semicolons (`;`) in
     body text, headings, captions, cover letters, or emails. Keep `;` strictly
     inside math expressions, and `--` only for numeric ranges (`3--15`) or
     compound names (`Calderbank--Shor--Steane`).
   - **Avoid rhetorical colons (`:`)** in prose and correspondence; split into
     direct sentences instead.
   - **Never write `-fold`** (`3.8-fold` -> `3.8\times` or `${\sim}3.8\times$`;
     write plain `1000` in prose such as `factor of 1000`).
   - **Short, direct sentences** (15–25 words) and **compact paragraphs**
     (3–6 sentences). English only.
4. **Anti-AI-slop and phrasing bans:**
   - Never open sentences with `"Where ..., ..."` or pad with trailing
     `", where ..."`. Avoid awkward `"Finally,"` openers, mechanical
     `"First / Second / Third"` lists, `"Crucially, however,"`,
     `"Rather than A, B, or C, ..."`, `"seamlessly"`, meta-narration of figure
     markers in body text, and generic textbook throat-clearing openers.
   - Prefer `2D`/`3D` (not `two-dimensional`/`three-dimensional`), `inplace`
     (not `in-place`), `surface code` (not `planar surface code`), `first round`
     / `final round` (not `round 0` / `round d-1`), `two-qubit gate layer` or
     `step` (not `slot`), `domain wall` or `extended mixed-basis stabilizer`
     (not `seam`), `temporal/spatial Y block` (not `cap`), and `X boundary`
     (not `X-hosting boundary`). Avoid `"vacated"`, `"portion"`, `"factors"`
     (in QEC checks), `"branch map"`, and `"controls"` (in figure legends).
   - Lock one canonical term per concept across the paper: `stabilizer` (not
     `check`), `circuit distance` (not `fault distance`), `stabilizer flow`
     strictly for **physical circuits** vs. `correlation surface` strictly for
     **logical block graphs**, and `runtime` (software) vs. `latency`
     (hardware real-time feedback).
5. **Intuition before formalism.** Motivate circuits and algorithms physically
   and visually before equations. Skip formal `Theorem`/`Proposition` bloat
   when the paper's contribution is a circuit construction. Keep secondary
   theoretical perspectives (e.g., statistical-mechanics mappings) in an
   appendix. For concise 10–15 page *Quantum* papers, favor clean paragraph
   flow over deep subsection trees.
6. **Abstract, Introduction, and Conclusion structure:**
   - **Abstract:** Brief, conceptual, and standalone with **zero `\cite{...}`**.
     Move dense benchmark numbers to the Introduction.
   - **Introduction:** Problem/gap -> concise mechanism-grouped literature
     review -> core contribution -> brief roadmap (including short Appendix
     mentions) in the **final paragraph of Introduction**, never tacked onto
     the end of Discussion.
   - **Conclusion:** 2–3 crisp paragraphs reinforcing what was solved, what was
     demonstrated, architectural payoff, and one forward-looking sentence with
     zero fresh self-negation.

---

## 4. Progressive Reference Loading

Load only the reference needed for the current task:

| Task | Load Reference | Covers |
| :--- | :--- | :--- |
| **Drafting, rewriting, anti-AI-slop, cover letters, appeals** | [prose-and-style.md](./references/prose-and-style.md) | Anti-defensive decision hierarchy, Pangram AI-signal audit patterns, full terminology/notation rules, voice-dictated PDF comment tips, PRX Quantum cover-letter and appeal playbooks. |
| **2D plots/schematics (Gemini) or 3D renders (GPT)** | [figures-2d-and-3d.md](./references/figures-2d-and-3d.md) | Exact Matplotlib `rcParams`, Tol Bright palette, $\mathrm{MLF}=1000$ bands, 3D block-graph insets, raw Stim `detslice-with-ops`, ZX & patch conventions, Three.js / Sculta Bloq+Gidney palette, orthographic framing, hidden-line occlusion, PDF scrubbing, and visual QA. |
| **Scaffolding LaTeX, venue formatting, referee audits, arXiv/repo release** | [venues-latex-and-release.md](./references/venues-latex-and-release.md) | *Quantum* (`quantumarticle` Gidney style) vs. *PRX Quantum* (`revtex4-2`) preambles, zero-warning Tectonic + `justfile` gates, citation and multi-round mock-referee protocols, AI disclosure, companion repo layout, and arXiv tarball rules. |

---

## 5. Mandatory Verification Gate

Before marking any manuscript or figure edit complete:

1. **Prose & citation check:** Confirm zero em-dashes, zero prose semicolons,
   zero `-fold` multipliers, zero `\cite` in the abstract, consistent notation
   matching `notation_ledger.md` (if present), and verified BibTeX metadata
   (key, DOI/arXiv, claim support) with unrelated citations pruned.
2. **Zero-warning Tectonic build:** Run `just build` (or
   `tectonic -X build --keep-logs`) and verify **zero** TeX/BibTeX warnings,
   zero undefined references/citations, zero missing characters, and zero
   overfull/underfull box warnings.
3. **Visual & layout check:** Inspect every new/changed figure as both `.png`
   and rasterized `.pdf` (`pdftoppm`), and inspect compiled manuscript pages to
   confirm legible print-sized fonts, zero clipping/overlap, figures positioned
   near their callouts, and **References strictly after all figures and
   appendices**.
