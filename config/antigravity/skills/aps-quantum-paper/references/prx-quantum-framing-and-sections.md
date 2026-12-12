# PRX Quantum Editorial Framing & Section-by-Section Blueprints

## 1. APS Journal Target Matrix (Verified Against Official APS Guides)

Confirm both **target journal** and **article type** (*Regular Research Article*, *Letter*, *Perspective*, *Tutorial*, or *Comment*) before enforcing structural or length rules:

| Feature | **PRX Quantum** | **Physical Review X (PRX)** | **Physical Review Letters (PRL)** | **Physical Review A (PRA)** |
| :--- | :--- | :--- | :--- | :--- |
| **Tested `revtex4-2` Preview** | `aps,prx,reprint` | `aps,prx,reprint` | `aps,prl,reprint` | `aps,pra,reprint` |
| **Readership** | Multidisciplinary quantum (Physics, CS, EE, Materials, Chemistry) | All of physics (broadest physical impact) | All of physics (short, urgent breakthroughs) | Specialized AMO & Quantum Information community |
| **Title Capitalization** | **Title Case** | **Title Case** | **Title Case** | **Sentence case** |
| **Abstract Rule** | Stand-alone, single paragraph (~150–220 words typical), **zero numbered citations** | Stand-alone, single paragraph (~150–250 words), **zero numbered citations** | Strict **$\le 600$ characters** (incl. spaces), **zero numbered citations** | Stand-alone (~5% of article length, $< 500$ words), **zero numbered citations** |
| **Article Length** | No rigid cap (~8–25 pp typical; self-contained main text) | No rigid cap (comprehensive, self-contained) | **3,750 words** (incl. equation/figure/table word equivalents & captions) + up to **2 pp End Matter** | Regular: no rigid cap; **PRA Letters**: **4,500 words** |
| **Reference Titles** | **Required at production** (enabled by default in `revtex4-2`) | **Required at production** (enabled by default in `revtex4-2`) | Printed by default in `revtex4-2` | Printed by default in `revtex4-2` |
| **Popular Summary** | **Required before publication (~150 words)**, nontechnical | **Required (~150–200 words)**, nontechnical | Not standard unless Synopsis invited | Not required |

*(Sources: APS Journals Style Guide for Authors; APS Length Guide; PRX Quantum, PRX, and PRL Information for Authors.)*

---

## 2. Clearing the *PRX Quantum* Selection Bar: The Four Pillars

Per *PRX Quantum* editorial criteria (`DOI: 10.1103/PRXQuantum.6.020001`), technical correctness or incremental progress within a single niche does not clear initial screening. A Regular Research Article must demonstrate an **exceptional contribution** in at least one of four pillars:

1. **Exceptional Advance**: Pushes quantum science and technology in a consequential new direction (e.g., fault-tolerant architectures or logical gate schemes slashing circuit-level space-time overhead; quantum algorithms achieving provable end-to-end speedups including state preparation and readout; sharp complexity separations or no-go theorems).
2. **Exceptional Connection**: Links distinct subfields within quantum science or bridges to external disciplines (e.g., connecting many-body physics or statistical-mechanics phase transitions to QEC decoding; co-designing fault-tolerant compilers directly around hardware-native neutral-atom, trapped-ion, or bosonic physics).
3. **Exceptional Capabilities**: Delivers methodological, computational, compiler, or engineering advances solving critical bottlenecks across the stack (e.g., real-time high-threshold decoders avoiding the backlog problem; magic-state cultivation/distillation schemes cutting factory footprint; classical simulation/verification methods reaching new qubit/depth regimes).
4. **Exceptional Insight**: Addresses a timely, high-impact subject of broad interest to the multidisciplinary quantum community—whether by explaining *why* key quantum protocols succeed or fail under realistic noise, establishing unifying resource trade-offs, or resolving longstanding conceptual ambiguities.

**Cross-Disciplinary Readability Rule**: Because editors and referees span theoretical computer science, AMO/condensed-matter physics, and quantum hardware engineering, define subfield-specific terminology in Sections I–II (translate CS oracle/complexity notation into physical operations and hardware Hamiltonians into explicit fault/gate models).

---

## 3. Section-by-Section Rhetorical Contracts

### A. Title
- **Capitalization**: Use **Title Case** for *PRX Quantum*, *PRX*, and *PRL* (capitalize words except short articles `a, an, the`, coordinating conjunctions `and, or, nor`, and short prepositions `in, on, of, for, to, with, by, at` unless first/last word or following `:` / `---`; capitalize second parts of hyphenated nouns/adjectives like `Fault-Tolerant`, `Non-Clifford`, `Low-Overhead`). Use **Sentence case** for *PRA*.
- **Avoid empty prefixes**: Omit *"A Novel Approach to..."*, *"Study of..."*, or unproved *"Quantum-Enhanced..."*. Front-load the concrete mechanism and operational regime.

### B. Abstract (Stand-Alone, Zero Numbered Citations)
- **APS Standalone Rule**: Never place `\cite{...}` in the abstract. If referencing an external theorem or experiment is strictly unavoidable, write the bibliographic source inline in plain text (e.g., `[A. Yu. Kitaev, Ann. Phys. (N.Y.) 303, 2 (2003)]`).
- **Epistemic Verb Alignment**: Match every verb in the abstract to the Claim-Evidence Map (`we prove` $\to$ analytical proof; `we measure / observe` $\to$ direct data; `we extrapolate / estimate` $\to$ sub-threshold fit; `we propose` $\to$ unbenchmarked protocol).
- **5-Move Structure (~150–220 words for *PRX Quantum*; $\le 600$ chars for *PRL*)**:
  1. Broad scientific/architectural challenge;
  2. Specific bottleneck of prior methods;
  3. Core mechanism/protocol/compiler pass introduced here;
  4. Quantitative scaling, bound, or measured regime (with explicit noise/input assumptions);
  5. Consequence for quantum architectures or cross-disciplinary theory.

### C. Section I: Introduction
Structure around logical moves tailored to manuscript length (typically 4–6 paragraphs, ~1.5–2.5 pages for a Regular Article):
- **Broad Context & Stakes**: Open at a level accessible across physics, CS, and quantum engineering.
- **Conceptual Literature Synthesis & Bottleneck**: Group prior work by mechanism and fundamental trade-off rather than laundry-listing `[12] did X. [13] did Y.`
- **Core Contribution & Visual Anchor**: State your central idea clearly; when helpful for a multidisciplinary paper, anchor the workflow or architecture to an early schematic (`Fig. 1`).
- **Falsifiable Summary of Results**: State the main theorems, compiler trade-offs, or numerical findings with forward pointers (`Theorem 1 in Sec. III`, `Table I`, `Fig. 3`), keeping assumptions visible so no claim exceeds its proof or dataset.

### D. Section II: Preliminaries, Model & Cost Metrics
- Define the Hilbert space, stabilizer/operator conventions, native gate set/connectivity, input access model, and explicit fault model or error budget before stating main results.
- Keep textbook definitions brief; cite standard references and introduce only notation used later.

### E. Main Results (Theory, Compilation, or Numerics)
- **Motivate before formalizing**: Precede every `Theorem`, `Lemma`, or `Protocol` with 2–3 sentences explaining what operational question it answers.
- **Self-contained formal statements**: Put all hypotheses (code parameters, schedule constraints, gap/sparsity promises, $p < p_0$, failure probability $\delta$) *inside* the theorem environment.
- **Main-Text Proof Sketch + Appendix Proof**: Give a concise intuition/proof sketch in the main text so broad readers grasp *why* the bound holds, and place lengthy algebraic or combinatorial derivations in Appendices (or Supplemental Material where appropriate).
- **Numerics & Benchmarks**: Report exact system sizes, rounds, shot counts, failure counts, uncertainty estimators, and matched-resource baselines; open each paragraph with the physical trend rather than narrating axes.

### F. Discussion, Declarations & End-Matter
1. **`\begin{acknowledgments} ... \end{acknowledgments}`**: Colleagues, compute resources, and funding grants.
2. **`\section*{Data Availability}`**: Required in APS submissions. Prompt the author for the accurate statement rather than assuming open code/data:
   - *Open repository*: Cite the Zenodo/GitHub/archive record (with persistent DOI in the bibliography where applicable).
   - *Included in article*: *"All data that support the findings of this article are included within the article [and its Supplemental Material]."*
   - *Purely theoretical*: *"No data were created or analyzed in this study."*
   - *Restricted access*: State the restriction and access procedure per APS guidelines.
3. **APS AI Use Disclosure (When Applicable)**:
   - Under APS's *Appropriate Use of AI Tools* policy, light copyediting/grammar assistance does **not** require disclosure.
   - Substantive AI use in drafting text, generating code, or analyzing data must be recorded (tool name, version, specific role, and human verification), declared during submission, and printed under its own dedicated disclosure heading (placed below Conflicts of Interest per APS style basics—confirm exact author usage before inserting).
4. **Appendices vs. Supplemental Material**:
   - The main manuscript must stand on its own and be convincing without external files.
   - Essential context belongs in the main text or **Appendices** (`\appendix`); nonessential lengthy derivations, extra plots, datasets, or code bundles may be placed in **Supplemental Material**, which must be briefly described and cited in the main bibliography (with all references cited inside the supplement also included in the main reference list).

---

## 4. Cover Letter & Popular Summary

- **Cover Letter (~1 Page)**: (1) Concise pitch explaining *why* the advance matters across communities without pasting the abstract; (2) explicit mapping to one or more of *PRX Quantum*'s four pillars; (3) summary of rigor/evidence; (4) disclosures (arXiv ID, related submissions) and independent referee suggestions if the author team wishes to provide them.
- **Popular Summary (~150 Words for *PRX Quantum*)**: Required prior to publication and separate from both the abstract and cover letter. Explain in plain, equation-free scientific language: what barrier limits quantum computers/simulations here, how your core idea overcomes it, and what practical or scientific capability it unlocks.
