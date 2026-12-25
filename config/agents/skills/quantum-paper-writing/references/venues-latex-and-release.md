# Venues, LaTeX/Tectonic Setup, Audits & Release Hygiene

Reference for scaffolding paper repositories, choosing *Quantum* vs. *PRX
Quantum* templates, enforcing zero-warning Tectonic builds, running citation and
mock-referee audits, and packaging public repositories and arXiv submissions.

---

## 1. Venue Profiles (Always LaTeX + Tectonic, Never Typst)

Choose the venue profile before writing prose:

| Dimension | *Quantum* (Gidney Single-Column) | *PRX Quantum* / APS (Two-Column) |
| :--- | :--- | :--- |
| **Best fit** | Focused QEC circuit constructions, cultivation protocols, lattice-surgery primitives (`arXiv:2612.26673`) | Broad conceptual frameworks, decoders, compilers spanning multiple code families (`arXiv:2612.01694`) |
| **Document class** | `\documentclass[a4paper,onecolumn,unpublished]{quantumarticle}` | `\documentclass[aps,prx,twocolumn,10pt,superscriptaddress,longbibliography,floatfix]{revtex4-2}` (or `reprint`) |
| **Tone** | Crisp, slightly more direct/conversational technical prose (Craig Gidney style) | Formal, concise academic physics prose |
| **Section layout** | Flat numbered sections (often **no subsections** for 10–15 page papers) | Numbered Roman sections + concise subsections where needed |
| **Cross-references** | `Section~\ref{}` always spelled out; `Fig.~\ref{}A` mid-sentence, `Figure~\ref{}A` at start | `Sec.`, `Fig.`, `Figs.`, `Eq.~\eqref{}` mid-sentence; spelled out at sentence start; lowercase `Fig.~\ref{}(a)` |
| **Captions** | Short (1–2 sentences), **no bold lead-in**, uppercase `(A)` panels | Self-contained, lowercase `(a)` panels |
| **Data availability** | Uncolonized `\begin{quote}\textbf{Data availability}\enspace\emph{...}\end{quote}` **immediately below the Abstract** | Standard section before Acknowledgments/References |
| **Tool names vs. decoders** | `\code{Bloq}`, `\code{Stim}`, `\code{PyMatching}` (`\texttt`); `MWPM` plain Roman | `\textsc{BSD}`, `\textsc{MWPM}`, `\textsc{Chromobius}`, `\textsc{Tesseract}`, `\textsc{Relay-BP}`, `\textsc{BP+OSD}` |

### *Quantum* (`quantumarticle`) Gidney-Style Preamble Essentials
- Add `\pdfoutput=1`, `\usepackage[T1]{fontenc}`, and `\DeclareFontSeriesDefault[rm]{bf}{b}` (non-extended CM bold).
- Strip `quantumarticle`'s default caption font override (`\makeatletter\let\@makecaption\@undefined\makeatother`) and use `\captionsetup{hypcap=false}` for anchored `\captionof{figure}` inside `minipage`.
- Switch body prose after `\maketitle` to `\fontfamily{cmr}\selectfont` (keeping Quantum's Latin Modern headings/math), and switch back with `\normalfont\RaggedRight` before `\bibliographystyle{unsrtnat}\bibliography{references}`.
- Use custom plum links (`\definecolor{plum}{HTML}{69238A}` with `colorlinks=true`), page-break hygiene (`\emergencystretch=1.5em`, `\clubpenalty=10000`, `\widowpenalty=10000`, `\brokenpenalty=10000`), and `\texorpdfstring{$Y$}{Y}` in math headings.
- Define clean non-floating / full-page helpers in `src/macros.tex`:
  - `\spread{#1}`: `\begin{minipage}{\linewidth}#1\end{minipage}` to keep figures anchored to their reading context.
  - `\diagram[width]{file}{label}{caption}`: centered inline PDF + `\captionof{figure}`.
  - `\slicepage{opts}{file}{label}{caption}`: `\begin{figure}[p]` with `\makebox[\linewidth]{\includegraphics[#1]{#2.pdf}}` so full-page detslices (`width=.86\paperwidth` to `.91\paperwidth`) sit cleanly across margins.

### *PRX Quantum* (`revtex4-2`) Preamble Essentials
- Never pass nonexistent `prxquantum`/`prxq` class options (use `aps,prx`), never load `caption`/`subcaption`, and never use `eqnarray`, `$$...$$`, or `\begin{figure}[H]`.
- Silence `apsrev4-2.bst` `jnrlst` warnings cleanly via a BibTeX control entry in `refs.bib`:
  ```bibtex
  @CONTROL{bibControl, author = {48}, title = {0}}
  ```
  triggered with `\AtEndDocument{\immediate\write\@auxout{\string\citation{bibControl}}}` and `\AddToHook{env/thebibliography/begin}{\raggedright}` (or redefine `\bibfont` + `\UrlBreaks`) to prevent bibliography overfull hboxes.
- Add `\allowbreak` after `+` in compound decoder names (`\bsd{}+\allowbreak\textsc{MWPM}`) to avoid two-column overfull lines.
- **Float placement rule (both venues):** Keep every figure within 1–2 pages of its first callout, and ensure **References appear strictly after all figures and appendices** (`\clearpage` / float barriers before bibliography when needed).

---

## 2. Tectonic V2 & Zero-Warning `justfile` Gate

Pin Tectonic V2 via `Tectonic.toml` (`default_bundles` / `src/main.tex` -> `build/main/main.pdf`) and enforce a **hard zero-warning `just build`** target:

```makefile
export SOURCE_DATE_EPOCH := "946684800"

build:
    mkdir -p build/main
    bash -o pipefail -c 'env -u SOURCE_DATE_EPOCH tectonic -X build --keep-logs 2>&1 | tee build/main/build.log'
    ! grep -Ein '^warning:|warnings were issued' build/main/build.log
    ! grep -Ein 'warning:|warning--|warning \(|overfull|underfull|missing character|undefined references' build/main/main.log build/main/main.blg
```

Treat **every** TeX/BibTeX warning, overfull/underfull box, missing character,
or undefined reference as a build failure. Never mask layout bugs with global
`\sloppy`.

---

## 3. Citations, Audits & Multi-Round Review Playbook

### Three-Part Citation Audit (Run Multiple Rounds Before Release)
1. **Key & build integrity:** Every `\cite{...}` resolves in `.bib`/`.bbl` with
   zero BibTeX warnings. Strip internal review `note = {...}` fields via a
   build-time filtered `.bib` copy rather than modifying source notes.
2. **Metadata accuracy:** Verify authors, title, year, venue, and DOI/arXiv ID
   against the primary record. Cite published/arXiv papers rather than raw
   GitHub URLs (cite GitHub repos only when identifying a specific open-source
   baseline implementation in numerical setup).
3. **Claim support & pruning:** Verify the cited work genuinely supports the
   specific sentence, avoid repeating the same citation across consecutive
   paragraphs, and **actively prune tangential or excessive citations** to keep
   the bibliography sharp and distraction-free.

### Structured Review & Mock-Referee Protocol
- **Draft evaluation loop (GPT reviewer, read-only):** Reviewer emits a strict
  first-line verdict (`ACCEPT`, `REVISE`, or `REGRESSED` — stopping if a
  revision degrades a stronger earlier draft) separating required factual fixes
  from optional suggestions.
- **Skeptical claim/data audit (Mode D):** Independent read-only GPT pass
  reconciling every prose number, equation, distance certificate, and plot
  against frozen `data/` files and rasterized PDF pages, ranked `Critical` /
  `Major` / `Minor`.
- **Multi-round blind referee panel (pre-submission):** For flagship
  submissions, run isolated independent reviewers across distinct model families
  (each forbidden from reading sibling reports), triage all comments through
  the lead editor to discard low-value nitpicks, present a concise action list
  for author approval, apply fixes cleanly while preserving the prose voice,
  and run follow-up verification rounds.

### Acknowledgments & AI Disclosure
Include a concise, transparent AI-use statement inside Acknowledgments naming
the exact models used for assistance (e.g., circuit search, optimization, or
drafting) followed by a clear statement that the human author(s) conceived the
core ideas, directed the work, and take full responsibility for all content.

---

## 4. Companion Paper Repo & arXiv Release Hygiene

### Standalone Companion Repo Layout
When separating a paper from active R&D repositories, build a minimal,
self-contained repository (`just reproduce` -> `audit` -> `figures` -> `build`):
```text
<paper-repo>/
├── src/ (or paper/)     # main.tex, macros.tex, sections/, references.bib
├── circuits/            # Self-contained circuit builders + SHA-256 verification
├── data/                # Frozen CSV/JSON stats + PROVENANCE.md
├── figures/             # Generated vector PDFs (PNG previews untracked or clean)
├── scripts/             # 2D plots, 3D renderers, audit & verify_table.py
├── justfile             # build, circuits, audit, figures, reproduce
├── Tectonic.toml
└── README.md            # 1-line PDF link, overview, reproduce steps, BibTeX Citation block
```

### Pre-Public & arXiv Checklist
1. **Scrub private/internal artifacts:** Remove Slurm/cluster scripts,
   `assessment/` review folders, scratch `tmp/` logs, local paths, credentials,
   and internal repo codenames. Keep the repo **private** until authorized.
2. **Never leak unpublished papers upstream:** Never reference an ongoing paper
   inside compiler PR descriptions, source comments, or public codebases before
   release.
3. **Clean public history:** When the author authorizes going public, squash
   noisy draft commits into a single clean commit (e.g., `"Upload paper
   artifacts"`) if requested, and add the standard arXiv BibTeX `Citation`
   section to `README.md` once the arXiv ID is issued.
4. **arXiv `.tar.gz` bundle:** Package only LaTeX sources, `.bbl` (generated so
   arXiv's `pdflatex` compiles identically without BibTeX drift), macros, and
   referenced figure PDFs — **exclude raw simulation/code directories** since
   code availability points to the public GitHub repository. Verify compilation
   with standard `pdflatex` if available.
