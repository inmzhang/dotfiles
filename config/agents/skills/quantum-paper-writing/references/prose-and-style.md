# Prose, Anti-Defensive Style, Terminology & Correspondence

Reference for drafting, rewriting, copyediting, Pangram AI-signal cleanup,
PDF-comment revision rounds, and journal correspondence.

---

## 1. Anti-Defensive Writing ("Paper as Press Conference")

A paper is a press conference, not a lab log, project report, or self-audit.

1. **Organize around strengths only.** Identify the single sharpest publishable
   contribution (new capability, cleaner circuit, lower cost, wider
   applicability) and build the entire narrative around it. Content that creates
   no advantage does not enter the main storyline.
2. **Never write a development diary.** Remove chronology ("we first tried X,
   then unified Y, and Z failed") and never mention internal development labels
   (`unified`, `legacy bsd_r`, `v2`, `moonshot`, branch names). Present only the
   final standing logic: why the problem matters -> why existing methods fall
   short -> what this paper constructs -> how evidence supports it.
3. **Never set a contest you cannot win.** Frame the benchmark axes and
   comparison scope around where the method's real value lives (e.g., matched
   two-qubit-layer baselines, infidelity vs. attempts per kept shot `apk` rather
   than misleading expected volume).
4. **Decision priority for unfavorable or secondary material:**
   1. Delete content irrelevant to the core claim.
   2. Narrow the claim so it stays exact without inviting pointless head-on
      disputes.
   3. Explain differences as distinct goals, hardware constraints, or clear
      trade-offs.
   4. Move secondary perspectives or extensions (e.g., statistical-mechanics
      connections, compact small-output variants, multi-pass extensions) to an
      Appendix.
   5. Only state a caveat in the main text when unavoidable and material to the
      core claim, stated plainly in one concise clause without self-deprecating
      adjectives.
5. **Banned self-weakening phrases:** *"unfortunately"*, *"merely"*, *"only
   achieves"*, *"still lags far behind"*, *"limited improvement"*, *"severely
   insufficient"*.
6. **Epistemic accuracy without defensiveness:** Match verbs strictly to
   evidence (`prove`/`certify` for exact distance/algebraic results,
   `measure`/`sample` for Monte Carlo runs, `comparable` instead of `matches`
   when curves are close rather than identical). Never extrapolate beyond
   tested distances (`for d >= 5` instead of `across all distances` when `d = 3`
   differs).

---

## 2. Sentence Cadence, Punctuation & Anti-AI-Slop (Pangram Lessons)

From Pangram scans and 150+ line-by-line PDF edits across published papers,
strong AI-writing signals and reader friction cluster in predictable patterns:

### Punctuation & Numeric Rules
- **No em-dashes (`---` / `—`)** anywhere in prose, captions, or letters.
- **No prose semicolons (`;`)** anywhere in prose, captions, or letters
  (especially 3-to-5-semicolon chain sentences in setup/methods paragraphs).
  Reserve `;` strictly for mathematical expressions such as $p_{\mathrm{cond}}(u; s_X)$.
- **Eliminate rhetorical colons (`:`)** in prose, cover letters, and emails
  (e.g., avoid *"not zero cost: a spatial pipe..."* or *"Key insight: ..."*;
  write two clean sentences instead). Keep `:` only inside explicit step labels
  when unavoidable.
- **Minimal parentheses:** Fold real qualifiers into normal clauses and cut
  asides. Reserve `(...)` for first-use acronyms, mathematical tuples, and
  equation/panel labels.
- **Multipliers & numbers:** Always write `${\sim}3.8\times$` or `3.8\times`
  (never `3.8-fold`). In plain prose use `factor of 1000` (not `10^3`). State
  parameter ranges ($d$, $p$, shot counts) once in the benchmark setup or figure
  captions instead of repeating them across result paragraphs.

### Recurring AI-Slop Patterns to Rewrite on Sight
| Pattern Flagged by Author / Pangram | Fix |
| :--- | :--- |
| `"Where ..., it ..."` openers or trailing `", where ..."` padding | Direct subject-verb sentence or split into two short sentences. |
| `"Crucially, however,"` / `"Notably,"` / `"Importantly,"` / `"Finally,"` | Delete filler adverbs; let the technical fact carry emphasis. |
| `"Rather than A, B, or C, we ..."` / `"Not only X, but also Y"` | State directly what the construction does. |
| `"First, ... Second, ... Third, ..."` prose inventories | Weave mechanisms in causal or physical dataflow order. |
| Templated subsection repetition (identical 3-step template or repeated opener across sibling subsections) | Vary flow naturally; merge thin subsections into continuous paragraphs. |
| Generic textbook throat-clearing (*"Surface codes [1-4] operated by lattice surgery [5-7] are a leading approach..."*) | Open straight on the concrete scientific problem or symmetry gap. |
| Meta-narration of figure markers (*"Figure 9 illustrates these two contributions with circles and a diamond"*) | Explain the physical meaning in prose; keep visual encoding keys in the caption. |
| Unnecessary `"seamlessly"`, `"elegantly"`, `"serves as"`, `"deliberately"`, `"end-to-end"`, `"in simple stabilizer terms"` | Use plain verbs (`connects`, `uses`, `measures`, `cancels`). |
| Long 40+ word compound sentences | Split into crisp 15–25 word sentences. |

### Word & Phrase Preferences
- **Use:** `2D`, `3D`, `inplace`, `surface code`, `correlation surface`,
  `first round` / `final round`, `two-qubit gate layer` / `step`, `domain wall`
  or `extended mixed-basis stabilizer`, `temporal Y block` / `spatial Y block`,
  `X boundary`, `tracked in software`, `byproduct operators`, `inline Pauli
  feedback`, `stabilizer`, `circuit distance`, `error`, `initialization`,
  `patch alignment`, `low-weight logical error`, `matchable`, `hypergraph or
  flag-aware decoder`.
- **Avoid:** `two-dimensional`, `three-dimensional`, `in-place`, `planar
  surface code`, `correlation-surface`, `round 0` / `round d-1`, `slot`,
  `seam` / `seam checks` / `seam factors`, `cap`, `X-hosting boundary`,
  `vacated`, `portion`, `branch map`, `Hermitian Pauli` (just `Pauli`),
  `controls` (in benchmark plot labels), `check` (when `stabilizer` is the
  chosen paper term), `fault distance` (when `circuit distance` is chosen),
  `stabilizer pattern convention`, `BP+OSD` vs `BPOSD` drift (lock one spelling
  per paper).

---

## 3. Terminology, Notation & Abstraction Discipline

- **Maintain a paper-local `notation_ledger.md`** for multi-section papers so
  every symbol, macro, and term stays unique and defined before first use
  (never reuse a matrix symbol like $L_Z$ as a scalar bit, and never use
  undefined shorthand like `nnz` or `logical MAP` without defining it).
- **Physical vs. logical separation:**
  - Use **stabilizer flow** strictly at the **physical circuit** level
    ($A \xrightarrow{M} B$, with `1` for empty support and no arrow label when
    no measurements enter).
  - Use **correlation surface** strictly at the **logical block-graph** level.
- **Measurement symbols:** Prefer $m$ for measurement outcomes (avoid mixing
  $y$, $o$, and $m$ across sections).
- **Default assumptions stay brief:** Standard assumptions (uniform circuit-level
  depolarizing noise, CNOT/CZ entangling gates, split single-qubit reset and
  readout, `Stim` simulation + `PyMatching` decoding) need only 1–2 direct
  sentences citing the standard reference (e.g., Gidney's inplace-$Y$ paper).
- **Never over-explain established QEC mechanics** (e.g., basic surface-code
  hook propagation or obvious sign conventions already standard in the field)
  and never expose software/compiler implementation scaffolding unless the
  section is explicitly about software architecture.

---

## 4. Human-in-the-Loop PDF Review & Voice-Dictation Conventions

The author typically reviews compiled PDFs side-by-side and sends short,
voice-dictated region comments (`"delete this"`, `"too long"`, `"simplify"`,
`"revert back to previous version"`).

- **Honor scope strictly:** Edit only the targeted passage or figure. Never
  refactor adjacent paragraphs that were not commented on.
- **Common voice-transcription QEC mappings to decode automatically:**
  - *hard-mod / Hartmann / hardware pipe* -> Hadamard / spatial Hadamard pipe
  - *white block / wire block / spatial wide* -> $Y$ block / spatial $Y$-basis block
  - *poly / Poley* -> Pauli
  - *steam* -> Stim
  - *pair-matching / pin matching* -> PyMatching
  - *trophy-dist* -> TropiDist
  - *working block* -> walking block
  - *fixed block / fix box* -> fixed-bulk (patch alignment)
  - *flat tracks* -> flag checks
  - *coronations surface* -> correlation surface
  - *resolvable* -> observable
  - *Craig / Crack / Greg / CRISPR* -> Craig Gidney
  - *Girault / Gilad* -> Gilad Kishony
  - *Tesla / tessearct* -> Tesseract
  - *block / blog* -> Bloq
  - *insect* -> inset

---

## 5. Cover Letters, Criteria Statements & PRX Quantum Appeals

Learned directly from the author's PRX Quantum submission and appeal passes:

- **Punctuation hygiene:** Strictly zero `—`, `;`, `:`, or dash clutter in cover
  letters, criteria statements, and editorial emails.
- **Editorial altitude (not a benchmark table):** Keep cover letters sharper and
  higher-level than the Results section. Replace dense concrete decimals
  (`~8.3x`) with clean order-of-magnitude phrasing (`up to an order of
  magnitude`). Do not attach arXiv numbers in a new submission cover letter, and
  skip boilerplate *"original and not under consideration elsewhere"* sentences.
- **Four-beat cover letter arc:**
  1. Broad significance of the problem and conventional baseline trade-off.
  2. Crisp, concrete limitations of existing approaches (without exaggerated
     catchphrases like *"structural dilemma"* when different methods fail for
     different reasons).
  3. High-level innovation of this manuscript (matching the title's key
     qualities, e.g., fast, accurate, decoder-agnostic) and conceptual mechanism.
  4. Broad multidisciplinary appeal across QEC, fault-tolerant architectures,
     experimental quantum computing, and coding theory, followed by a separate
     closing thank-you paragraph.
- **Appealing a PRX Quantum desk rejection (e.g., PRA transfer offer):**
  - Keep the email concise, respectful, and focused on why the work is a
    **conceptual shift / unifying principle**, not an incremental tweak.
  - Anchor journal fit by naming **3–4 comparable recent *PRX Quantum* papers**
    at a similar scope and conceptual level.
  - Cite concrete early community reception (such as SciRate interest) if
    already posted on arXiv.
