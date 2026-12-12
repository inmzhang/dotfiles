---
name: aps-quantum-paper
description: >-
  Helps authors draft, structure, revise, and audit APS quantum-computation
  manuscripts in REVTeX 4.2, especially PRX Quantum, Physical Review X,
  Physical Review Letters, and Physical Review A papers on QEC, fault-tolerant
  compilation, quantum algorithms, complexity, and quantum simulation. Use for
  venue framing, LaTeX/Tectonic production, notation and proof audits, or
  author-side referee simulations and rebuttals.
---

# APS & PRX Quantum Paper Writing Skill

Turn research notes, proofs, compiler schedules, and numerical runs into verified **REVTeX 4.2** manuscripts built with **Tectonic** and engineered to clear **_PRX Quantum_** (and *PRX*, *PRL*, *PRA*) editorial and technical standards.

---

## 1. Non-Negotiable Operating Contract

1. **Zero "Vibe-Physics" or Unsupported Claims**: Never bridge missing hypotheses, even/odd distance edge cases, norm factors, or noise assumptions with plausible prose, and never populate tables or abstracts with placeholder thresholds or unverified scalings. Tagevery headline claim in the Claim-Evidence Map as **proved**, **measured**, **fit/extrapolated**, or **conjectured**, and mirror that exact epistemic strength in the Abstract and Introduction. Leave open steps marked `% TODO(rigor): ...`.
2. **Three-Part Citation & Abstract Integrity**:
   - Every citation must pass three checks: (a) key resolves in the built manuscript's active `.bib`/`.bbl`; (b) DOI or arXiv ID resolves to the stated authors, title, and year; (c) the work genuinely supports the specific claim cited. Emit `\cite{TODO:topic}` for unverified references.
   - **APS Abstract Rule**: Include **zero** numbered `\cite{...}` commands inside the `abstract` environment.
3. **REVTeX 4.2 & Tectonic Build Discipline**:
   - Default preview class for *PRX Quantum*: `\documentclass[aps,prx,reprint,superscriptaddress,floatfix]{revtex4-2}` (preserve valid existing author preambles; never pass nonexistent `prxquantum` or `prxq` options, which emit unused-option warnings and fall back to `pra`).
   - Never load `caption` or `subcaption` in REVTeX (`\usepackage[caption=false]{subfig}` if needed). Never use `eqnarray` or `$$...$$`.
   - Declare `mathtools` `\DeclarePairedDelimiter` macros (`\bra`, `\ket`, `\braket`) **before** loading `quantikz2` so `quantikz2`'s `\providecommand` defaults do not trigger `Command \bra already defined`.
4. **Scoped Notation & Numerical Provenance**:
   - For multi-file edits, maintain a scoped `notation_ledger.md` in scratch (tracking symbol, meaning, scope/section, and macro) while reusing the paper's existing macros.
   - When writing numerical prose from a codebase, trace `claim/figure -> plotting script -> raw data/config` rather than trusting script default arguments.

---

## 2. Task Routing, Deliverables & Progressive Reference Loading

Load **only** the reference file(s) needed for the active request:

| Mode | Request Type | Load First | Deliverable & Verification Gate |
| :--- | :--- | :--- | :--- |
| **Mode A: Venue Framing & Outlining** | New manuscript pitch, section outline, Cover Letter, Popular Summary, or *PRX Quantum* vs. *PRL*/*PRA* fit | [prx-quantum-framing-and-sections.md](./references/prx-quantum-framing-and-sections.md) | Claim-Evidence Map (with `proved`/`measured`/`extrapolated` tags) + section outline aligned to venue rules. |
| **Mode B: Drafting LaTeX / Circuits** | Converting notes, derivations, or run outputs into REVTeX 4.2 prose, equations, tables, or TikZ/`quantikz2` figures | [revtex-and-aps-style.md](./references/revtex-and-aps-style.md) (and [prx_quantum_template.tex](./resources/prx_quantum_template.tex) + [references.bib](./resources/references.bib) for new files) | Compilable REVTeX source + clean `tectonic` build + root-scoped audit check. |
| **Mode C: Prose, Style, or Proof Audit** | Copyediting `.tex` drafts, checking notation, auditing proofs/bounds, or submission readiness | [revtex-and-aps-style.md](./references/revtex-and-aps-style.md); **also load** [quantum-rigor-and-referee-checklist.md](./references/quantum-rigor-and-referee-checklist.md) whenever math/claims are audited | Compact diff (preserving math/inequalities/hedges unless justified) or file:line findings report + `audit_aps_manuscript.py` + `tectonic` check. |
| **Mode D: Mock Referee & Rebuttal** | Author-side *PRX Quantum* stress test or point-by-point referee response + `latexdiff` | [quantum-rigor-and-referee-checklist.md](./references/quantum-rigor-and-referee-checklist.md) | Severity-ranked findings (`🔴`/`🟡`/`🔵`) or response matrix pointing only to completed manuscript edits. |
| **Model & Subagent Workflow** | Coordinating complex multi-file work or delegation on **Gemini 4 Carbon** or **Gemini 4 Neon** | [gemini-4-workflow-playbook.md](./references/gemini-4-workflow-playbook.md) | Single-agent execution by default; bounded, read-only subagent scopes with one edit owner when delegation is requested. |

---

## 3. Staged Verification & Tectonic Compilation Gate

Resolve helper paths relative to this `SKILL.md`'s directory (`<skill-dir>/scripts/audit_aps_manuscript.py`):

1. **Root-Scoped Static Audit**:
   Run [audit_aps_manuscript.py](./scripts/audit_aps_manuscript.py) against the **manuscript root `.tex` file** (e.g., `main.tex`), or pass `--strict-submission` before final delivery:
   ```bash
   python3 <skill-dir>/scripts/audit_aps_manuscript.py path/to/main.tex
   ```
   - **`ERROR` (Build / Bib)**: Fix all items (invalid REVTeX options/packages, missing `.bib` databases, undefined `\cite` keys, missing cited article titles).
   - **`TODO` (Unresolved Author Items)**: Keep visible during drafting; resolve all `% TODO` comments, `\cite{TODO:...}` keys, and missing `Data Availability` sections before `--strict-submission`.
   - **`ADVISORY` (Editorial / Style)**: Review with author judgment—**never** blindly rewrite math when a heuristic fires on valid notation (e.g., `_{th}` representing two italic indices $t,h$ rather than the word "threshold").
2. **Tectonic Multipass Build & Log Inspection**:
   Compile the root `.tex` file using `/usr/sbin/tectonic` (`tectonic`):
   ```bash
   tectonic --keep-logs --keep-intermediates path/to/main.tex
   ```
   *(Add `-C` when running offline with cached bundles, e.g., inside a network-restricted sandbox.)*
   - Inspect `main.log` and `main.blg` after convergence: verify zero `Unused global option(s)`, zero undefined/multiply-defined references or citations, and zero `Overfull \hbox` collisions in two-column `reprint` mode. *(Ignore REVTeX's standard BibTeX control message `Warning--jnrlst (dependency: not reversed) set 1`.)*
   - Inspect the rendered PDF (theorem numbering, multi-line equation breaks, circuit labels, table widths, and final bibliography entry).
