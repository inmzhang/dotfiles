# REVTeX 4.2, Tectonic Compilation & APS Style Reference

## 1. REVTeX 4.2 Setup & Tectonic Build Workflow

### Document Class Declaration
Preserve valid existing author setups. When creating a new **_PRX Quantum_** (or *Physical Review X*) manuscript, use the tested `revtex4-2` preview class:
```latex
\documentclass[aps,prx,reprint,superscriptaddress,floatfix]{revtex4-2}
```
- **Never pass `prxquantum` or `prxq`**: In `revtex4-2` (`4.2e`/`4.2f`), neither option exists—both emit `LaTeX Warning: Unused global option(s)` and silently fall back to `pra` styling while still exiting `0`! `prx` provides the closest two-column PRX-family layout preview; APS production applies the final journal stylesheet after acceptance.
- `reprint` previews two-column journal column widths (~8.6 cm single column, ~17.8 cm two-column span); `superscriptaddress` and `floatfix` are standard optional layout choices. Swap `prx` $\to$ `prl` or `pra` for sister venues.

### Compiling with Tectonic (`/usr/sbin/tectonic`)
Use **Tectonic** as the default build engine:
```bash
# Standard multipass build (runs XeTeX + BibTeX + reruns automatically; writes .log, .blg, .bbl, .aux)
tectonic --keep-logs --keep-intermediates main.tex

# Offline cached build (inside network-restricted sandboxes when packages are cached in ~/.cache/tectonic)
tectonic -C --keep-logs --keep-intermediates main.tex
```
**Post-Build Verification Checklist**:
1. Check `main.log` from the **final** pass for: `Unused global option(s)`, `Undefined control sequence`, `LaTeX Warning: Reference ... undefined`, `Citation ... undefined`, multiply-defined labels, missing glyphs, and `Overfull \hbox` warnings.
2. Check `main.blg` for missing `.bib` databases, empty entries, or syntax errors. *(Note: `Warning--jnrlst (dependency: not reversed) set 1` is an expected internal `apsrev4-2.bst` control message on every REVTeX 4.2 build—ignore that single line.)*
3. Inspect the rendered PDF at two-column width: check theorem numbering, multi-line equation breaks against equation numbers, circuit/figure legibility, table column padding, and the last bibliography item.

---

## 2. Package Compatibility & Macro Load Order in `revtex4-2`

| Package / Task | Status | Exact Rule & Tectonic Notes |
| :--- | :--- | :--- |
| `amsmath`, `amssymb`, `mathtools`, `bm`, `amsthm` | **Safe (Core)** | Cached in standard Tectonic bundles. Load `mathtools` right after `amsmath`; use `\bm{\sigma}` for bold Greek symbols. |
| `caption`, `subcaption` | **FORBIDDEN** | Overwrites `revtex4-2`'s `ltxgrid` caption formatting. Use `\usepackage[caption=false]{subfig}` or composite vector PDFs with `(a)`, `(b)` panel labels. |
| `physics` (legacy) | **AVOID** | Redefines standard TeX internals and clashes with circuit packages. Use `mathtools` `\DeclarePairedDelimiter` macros below. |
| `tikz` (native) | **Safe Offline** | Cached in Tectonic; works with `tectonic -C` for clean circuits and schematics without extra dependencies. |
| `quantikz2` | **Online / Bundled** | Requires `tikzlibraryquantikz2.code.tex` **and** `xargs.sty` (fetched automatically by online `tectonic`, or pre-render standalone circuit PDFs for offline/arXiv portability). **Must load AFTER `\DeclarePairedDelimiter{\bra}...`** (see below). |
| `ruledtabular` / `booktabs` | **Safe** | `ruledtabular` is built into `revtex4-2`. If using `booktabs`, restore rule spacing inside `\AtBeginDocument`. |
| `hyperref` | **Recommended** | Load near the end of the preamble: `\usepackage[colorlinks=true,allcolors=blue]{hyperref}`. |
| `cleveref` | **Caution** | Load-order sensitive with `revtex4-2` and newer LaTeX kernels; explicit `Eq.~\eqref{...}`, `Fig.~\ref{...}`, `Sec.~\ref{...}` is safest for APS XML production. |

### Conflict-Free Quantum Macros (CRITICAL Load Order Before `quantikz2`)
`quantikz2` defines `\bra`, `\ket`, and `\braket` using `\providecommand`. If you load `quantikz2` *before* `\DeclarePairedDelimiter{\bra}`, LaTeX halts with `Command \bra already defined`. Always declare your `mathtools` delimiters **first**:

```latex
\usepackage{amsmath,amssymb,mathtools,bm,amsthm}
\usepackage{tikz}

% 1. Define paired delimiters FIRST so quantikz2's \providecommand yields cleanly
\DeclarePairedDelimiter{\bra}{\langle}{\rvert}
\DeclarePairedDelimiter{\ket}{\lvert}{\rangle}
\DeclarePairedDelimiterX{\braket}[2]{\langle}{\rangle}{#1\,\delimsize\vert\,\mathopen{}#2}
\DeclarePairedDelimiterX{\ketbra}[2]{\lvert}{\rvert}{#1\rangle\langle#2}
\DeclarePairedDelimiterX{\mel}[3]{\langle}{\rangle}{#1\,\delimsize\vert\,\mathopen{}#2\,\delimsize\vert\,\mathopen{}#3}
\DeclarePairedDelimiter{\abs}{\lvert}{\rvert}
\DeclarePairedDelimiter{\norm}{\lVert}{\rVert}

% Distinguish diamond norm ||.||_\diamond from diamond distance (1/2)||.||_\diamond
\newcommand{\dnorm}[1]{\norm{#1}_{\diamond}}
\newcommand{\ddist}[2]{\frac{1}{2}\norm{#1 - #2}_{\diamond}}

\DeclareMathOperator{\Tr}{Tr}
\DeclareMathOperator{\poly}{poly}
\DeclareMathOperator{\polylog}{polylog}
\DeclareMathOperator{\supp}{supp}
\newcommand{\id}{\mathbb{I}}
\newcommand{\dd}{\mathrm{d}}

% 2. Load quantikz2 AFTER the delimiters above (when online Tectonic or local files provide it)
% \usetikzlibrary{quantikz2}
```

---

## 3. *Physical Review Style and Notation Guide* Essentials

### A. Cross-References & Abbreviations
| Sentence Position | Equations | Figures | Sections | Tables / Appendices | Citations |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **Sentence start** | `Equation~\eqref{eq:ham}` | `Figure~\ref{fig:arch}` | `Section~\ref{sec:model}` | `Table~\ref{tab:res}`, `Appendix~\ref{app:proof}` | `Reference~\cite{kitaev2003}` |
| **Mid-sentence** | `Eq.~\eqref{eq:ham}` / `Eqs.~\eqref{eq:a} and~\eqref{eq:b}` | `Fig.~\ref{fig:1}(a)` / `Figs.~\ref{fig:1}(a) and~\ref{fig:1}(b)` | `Sec.~\ref{sec:2}` / `Secs.~\ref{sec:2} and~\ref{sec:3}` | `Table~\ref{tab:1}`, `Appendix~\ref{app:a}` | `Ref.~\cite{kitaev2003}` or `~\cite{kitaev2003}` |

- Always join designators (`Eq.`, `Fig.`, `Sec.`, `Table`, `Appendix`, `Theorem`, `Proposition`, `Ref.`) to their number with a non-breaking space `~`.
-REVTeX 4.2 supports starred citation merging `\cite{refA,*refB}` to combine two entries under one bibliography number when appropriate.

### B. Displayed Equations & Two-Column Layout
1. **Sentence Punctuation**: Treat displayed equations as grammatical parts of surrounding prose, ending with `,`, `;`, or `.` where appropriate.
2. **Nesting Brackets**: Follow APS outward nesting order $\{ [ ( \dots ) ] \}$ using explicit `\bigl/\bigr`, `\Bigl/\Bigr`, `\biggl/\biggr` rather than `\left/\right` across line breaks.
3. **Preventing Column Overflows**: Break wide multi-term equations with `align` + `\MoveEqLeft` or `multline`, and inspect the compiled PDF rather than guessing from character count:
   ```latex
   \begin{align}
     \MoveEqLeft \ddist{\mathcal{E}_{L} \circ \dots \circ \mathcal{E}_{1}}{\mathcal{U}_{L} \circ \dots \circ \mathcal{U}_{1}} \nonumber \\
     &\le \sum_{t=1}^{L} \ddist{\mathcal{E}_t}{\mathcal{U}_t}.
     \label{eq:subadditivity}
   \end{align}
   ```
   *(Subadditivity of diamond distance holds directly without any synthetic higher-order remainder term.)*

### C. Upright Roman vs. Italic Subscripts
- **Upright Roman (`\mathrm{...}`)**: Words, abbreviations, and labels—e.g., $H_{\mathrm{eff}}$, $p_{\mathrm{th}}$, $d_{\mathrm{eff}}$, $\varepsilon_{\mathrm{log}}$, $\mathcal{H}_{\mathrm{phys}}$, $T_{\mathrm{coh}}$, $\Tr$, $\poly$.
- **Italic**: Mathematical variables and running indices—e.g., $H_i$, $\sigma_j^z$, $A_{t,h}$ (verify context before changing multi-letter subscripts like `_{th}` in tensor expressions!).

---

## 4. Quantum Circuits, Figures & Tables

### Quantum Circuits (`tikzpicture` vs. `quantikz2`)
- **Ampersand Catcode Trap**: Never wrap `\begin{quantikz} ... \end{quantikz}` directly inside `\resizebox{\columnwidth}{!}{...}` with standard `&` separators—macro arguments freeze `&` catcodes and trigger TikZ matrix errors! Either adjust `row sep` / `column sep` / `scale`, promote wide circuits to `\begin{figure*}[t] ... \end{figure*}`, pass `[ampersand replacement=\&]` inside `quantikz`, or compile the circuit as a standalone vector PDF (`\includegraphics[width=\columnwidth]{circuit.pdf}`).
- **Physical Accuracy in Captions**: Match gate sequences to measurement bases (e.g., $H$ before a computational-basis meter implements an effective $X$-basis measurement, and any post-measurement data ket depends on the measurement outcome $m$).

### Figures & Tables
- **Captions**: Do **not** include legacy `(Color online)` prefixes. Make captions self-contained with explicit definitions of markers, error bars, and parameters.
- **Tables**: Use `ruledtabular` + `tabular` with concise column headers so `reprint` single-column tables do not overflow (or use `table*` for wide multi-parameter resource tables). Ensure the distance metric in table captions matches the mathematical object (e.g., **trace distance** or **infidelity** for state preparation; **diamond distance** for quantum channels).

---

## 5. BibTeX, Journal Macros & Submission Packaging

1. **Article Titles & Capitalization**: REVTeX 4.2 enables article titles by default for **all** APS journal options, and APS production requires source titles for *PRX Quantum* and *PRX*. Protect proper nouns and quantum acronyms in `.bib` titles with braces (`{Pauli}`, `{Clifford}`, `{QLDPC}`, `{Floquet}`, `{QSVT}`, `{Hamiltonian}`).
2. **Literal Journal Strings Warning**: While REVTeX defines `\prl`, `\pra`, `\prb`, and `\rmp`, **`\prx` is NOT defined** in REVTeX 4.2e (`Undefined control sequence`)! Always write literal journal names `PRX Quantum` (unabbreviated) and `Phys. Rev. X` in `.bib` files.
3. **Verified BibTeX Examples (Published & arXiv Preprint)**:
   ```bibtex
   @article{breuckmann2021,
     author  = {Breuckmann, Nikolas P. and Eberhardt, Jens Niklas},
     title   = {Quantum Low-Density Parity-Check Codes},
     journal = {PRX Quantum},
     volume  = {2},
     pages   = {040101},
     year    = {2021},
     doi     = {10.1103/PRXQuantum.2.040101},
   }

   @misc{huang2020shadows,
     author        = {Huang, Hsin-Yuan and Kueng, Richard and Preskill, John},
     title         = {Predicting Many Properties of a Quantum System from Very Few Measurements},
     year          = {2020},
     eprint        = {2002.08953},
     archivePrefix = {arXiv},
     primaryClass  = {quant-ph},
   }
   ```
4. **Submission Packaging (*PRX Quantum* & arXiv)**:
   - **Initial *PRX Quantum* peer review**: Only a compiled PDF is required.
   - **arXiv & APS production uploads**: Current arXiv accepts either `.bib` files or a prebuilt `.bbl` whose filename matches the main `.tex` jobname (`main.tex` $\leftrightarrow$ `main.bbl`). Always test-compile the exact staged upload folder in a clean directory (checking case-sensitive figure paths and any local `.sty`/`.code.tex` dependencies such as `tikzlibraryquantikz2.code.tex` + `xargs.sty`, or substitute standalone vector PDFs for circuits).
