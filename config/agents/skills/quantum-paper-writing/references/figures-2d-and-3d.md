# 2D & 3D Figure System (Gemini 2D vs. GPT 3D)

Visual design contract shared between **Gemini** (2D plots, lattice/circuit/ZX
schematics, Stim detector slices, final panel assembly) and **GPT-6.3 Astra**
(3D spacetime modeling and rendering). Every figure in a manuscript must read as
one cohesive visual language modeled on **Craig Gidney's papers**
(`arXiv:2302.07395`, `arXiv:2409.17595`), **Bloq**, and the author's published
benchmarks (`arXiv:2612.01694`, `arXiv:2612.26673`).

---

## 1. Universal Figure Rules (Both 2D & 3D)

- **Radical de-cluttering:** Remove redundant subfigure title banners, axis
  arrows (`+x`, `-z`, `T`), `"left patch"/"right patch"/"seam"`, tick-number
  headers, and repeated legends. Put concise descriptions in the caption or one
  shared compact legend.
- **Color-meaning consistency:** Never reuse the same color palette to mean
  code distance in one panel and decoder/method in another panel.
- **True-size print typography:** Size fonts for final single-column (~3.35–3.45
  in) or full-width (~7.0–7.15 in) print dimensions with no post-scaling
  distortion. Avoid illegible micro-legends (`>= 6.5 pt` in PRX two-column,
  `~7.3 pt` in Quantum single-column).
- **Reproducible, verified generators:** Every figure comes from a tracked
  script under `scripts/` (`scripts/plots/` or `scripts/2d/` for Gemini;
  `scripts/3d/` or `scripts/threejs/` for GPT) that reads frozen data or
  compiled circuit JSON and asserts invariants before exporting.
- **Mandatory visual QA:** Inspect every generated `.png` AND a `pdftoppm`
  rasterization (`180–300 dpi`) of the exported `.pdf` to catch label overlaps,
  clipping, washed-out text, hidden-line artifacts, or missing colors before
  delivery.

---

## 2. 3D Modeling & Rendering Contract (GPT-6.3 Astra)

### Tooling
- **Use code-driven Three.js** (Playwright headless Chromium WebGL rendered at
  `deviceScaleFactor: 4` / `setPixelRatio(4)` on `#ffffff` background,
  composited with crisp vector SVG labels/schematics into print-exact PDF + PNG)
  or **Sculta** (via the `sculta` skill for watertight CAD/polyhedral cutaways).
- **Never** use heavy GUI tools like Blender or SketchUp.

### Canonical Bloq / Gidney 3D Palette
| Element | Hex | Rendering Rule |
| :--- | :--- | :--- |
| $X$ boundary / stabilizer | `#FF7F7F` | Matte face (`MeshLambertMaterial`), crisp black edges |
| $Z$ boundary / stabilizer | `#7396FF` | Matte face (`MeshLambertMaterial`), crisp black edges |
| Hadamard domain wall | `#FFFF65` (dark accent `#854D0E`) | Always outline in `#000000` / `#854D0E` with dark text so yellow never washes out on white |
| $Y$-basis block | `#63C676` | Temporal $Y$ = half-height `[1, 0.5, 1]`; Spatial $Y$ = full `[1, 1, 1]` cube |
| External ports / idle cubes | `#DDDDDD` | Neutral light gray (translucent `alpha ~ 0.28–0.35` when showing internals) |
| Twist defect lines | `#9333EA` *(purple, Craig style)* | 3D cylinders + spherical joints (`r ~ 0.038–0.041`), layered cleanly with `EqualDepth` visibility over translucent walls |
| Internal correlation surfaces | `#F4262B` ($X$), `#1455EF` ($Z$) | Vivid opaque slabs (`thickness ~ 0.026`) inside cutaway hulls |
| Edge outlines / wireframes | `#000000` (active), `#6B7280` (dashed bbox) | Use 3D cylinder rods (`r ~ 0.28 * span/height`) on small insets so 1-px WebGL edges survive downscaling |

*(For cultivation papers distinguishing 3-color seed + collar + decision plane,
align to a shared project `FIGURE_SPEC.md` with `#1D364E` ink, `#C1D4E2`
inactive grid, `#EF7861` $X$, `#69AFE3` $Z$, `#246AB6`/`#008F88`/`#844EB1`
color-code faces, `#F69D21` $|T\rangle$ / $t_{\mathrm{post}}$ plane, `#DC493B`
veto/fault witness, and `#52B583` accepted state.)*

### Geometry, Camera & Realism Rules
- **Coordinate system:** World coordinates `(x, t, -y)` so **time $t$ always
  runs vertically upward**; `+x` pipes angle toward **bottom-right**.
- **Consistent Bloq proportions:** Unit cubes `[1, 1, 1]`, **`stride = 3.0`**,
  **`pipe_length = 2.0`** (pipes flush `1×1` with cubes — zero skinny necks or
  protruding collars; open pipe ends left unfilled; Hadamard band = 11% of pipe
  length, `0.22` wide).
- **Orthographic camera & locked scale:** Always use `THREE.OrthographicCamera`.
  For paired comparisons (e.g., temporal vs. spatial layouts), project both
  scenes onto the camera plane and lock a single `sharedSpan` (`* 1.04`) so
  sizes compare 1:1. Enforce an automated NDC crop-guard (`max(|x|,|y|,|z|) < 1`).
- **True hidden-line occlusion:** Never bleed rear wireframes through opaque
  front faces, and eliminate stray interior diagonal lines.
- **Showing internal correlation surfaces:** Do **not** wash out boundary colors
  with global high transparency. Instead, **remove one front-facing outer face**
  (`-y` face on vertical cubes, `+z` face on spatial cubes) while keeping
  remaining faces moderately opaque and internal correlation surfaces vivid.
- **Twist lines & error chains:**
  - Draw twist lines only where relevant (all four corners on $Y$-block fusion
    diagrams; omit twist lines on plain spatial Hadamard diagrams unless
    explicitly comparing). Verify both diagonal fusion paths geometrically
    against the actual circuit before rendering.
  - Plot dangerous 3D logical error chains together in **one single 3D
    rendering** as clean strings (not scattered per-error circles), matching
    Craig Gidney's style.
- **Chromium PDF normalization:** When exporting hybrid Three.js + SVG figures
  via Playwright `page.pdf`, strip `/Title`, `/CreationDate`, `/ModDate`,
  `/MarkInfo`, and `/StructTreeRoot` (byte-length-preserving scrub) and snap
  `/MediaBox` so Tectonic/`xdvipdfmx` emits zero PDF inclusion warnings.

---

## 3. 2D Data Plots (Gemini — Matplotlib)

Match the exact benchmark aesthetic of `bsd-paper` (`arXiv:2612.01694`) and
`surface-code-spatial-y-paper` (`arXiv:2612.26673`):

### Base `rcParams`
```python
matplotlib.use("Agg")
plt.rcParams.update({
    "font.family": "serif",          # Use "DejaVu Sans" for conceptual schematics
    "mathtext.fontset": "stix",
    "font.size": 8.2,
    "axes.titlesize": 8.8,
    "axes.labelsize": 8.2,
    "xtick.labelsize": 7.3,
    "ytick.labelsize": 7.3,
    "legend.fontsize": 6.5,          # 7.3 with frameon=False in Quantum 1-col
    "axes.linewidth": 0.78,
    "pdf.fonttype": 42,
    "ps.fonttype": 42,
    "savefig.dpi": 300,              # 450 when embedding 3D block insets
})
```
Always pass `metadata={"CreationDate": None, "ModDate": None}` (where supported)
for deterministic PDF output.

### Palette, Curves & Factored Legends
- **Tol Bright distance palette (canonical):**
  - `d=3`: `#4477AA` | `d=5`: `#228833` | `d=7`: `#CCAA22` | `d=9`: `#EE6677`
    | `d=11`: `#AA3377` | `d=13`: `#332288`
  - BB codes: `bb72: #4477AA`, `bb144: #228833`, `bb288: #AA3377`.
- **Method / decoder encoding (orthogonal to color):**
  - Proposed method: solid line `ls="-"`, filled square `marker="s"`,
    `lw=1.35–1.45`, `ms=2.8–4.1` (white edge `0.45 pt` on crowded plots).
  - Primary baseline: dashed `ls="--"`, open circle `marker="o"`
    (`markerfacecolor="white"`).
  - Additional baselines: `":"` / `"-."` with distinct markers (`"^"`, `"D"`,
    `"x"`). Keep markers clearly distinguishable at print size.
- **Factored dual legends:** Encode code distance by color and method/decoder by
  neutral `#333333` linestyle+marker dummy handles. Avoid repeating redundant
  legends in every panel.

### Uncertainty, Axes, Insets & Metrics
- **Uncertainty bands (not whiskers):** Plot **shaded binomial likelihood-ratio
  regions at $\mathrm{MLF}=1000$** (likelihood within $10^{-3}\times$ max,
  solved via `scipy.optimize.brentq`; assert `lo <= rate <= hi` before plotting)
  using `fill_between(..., alpha=0.18–0.46, linewidth=0)`. For zero-error cells,
  either omit clutter or mark upper bound with a clean downward arrow
  (`marker=r"$\downarrow$"`).
- **Grids & ticks:** Major grid `lw=0.45, color="#CCCCCC", alpha=0.75`; minor
  log grid `ls=":", lw=0.35, color="#DDDDDD", alpha=0.55`. Use canonical
  physical error rates (`5e-4`, `1e-3`, `2e-3`, `5e-3`, `1e-2`, never awkward
  values like `0.0015`) formatted compactly (`r"$2\!\times\!10^{-3}$"`).
- **Mandatory 3D block-graph insets on LER plots:** Embed the matching 3D
  block-graph rendering **showing the measured internal correlation surface**
  in the bottom-right corner (or left margin) of LER benchmark panels; place
  side-by-side insets when comparing two block geometries.
- **Domain-specific plotting choices:**
  - Compare competing constructions on the **same axes**; split $X$ vs. $Z$
    observables or separate decoders across panels; skip redundant ratio panels.
  - Include matched-layer (`padded`) baselines when a construction requires
    more two-qubit gate layers per round than the standard 4-layer bulk cycle.
  - Fit Clifford error-suppression factor $\Lambda$ over **$d \ge 5$** (exclude
    $d = 3$ boundary effects) while still plotting $d = 3$.
  - For magic-state cultivation, plot **infidelity vs. expected attempts per
    kept shot (`apk`)** rather than misleading expected spacetime volume.
  - Avoid cluttered insets: if data points overlap inside an inset or color
    semantics clash with the main axes, redesign or drop the inset.

---

## 4. 2D Schematics, Stim Detslices, Circuits & ZX Diagrams (Gemini)

- **Raw Stim `detslice-with-ops`:** Use Stim's native `detslice-with-ops-svg`
  directly (after `with_inlined_feedback()` for paper figures) without custom
  re-drawing. Preserve raw `RX`/`RZ`/`MX`/`MZ` labels (never collapse to `X`/`Z`).
  Tile a **full round (e.g., 8 slices)** in a clean uniform grid (e.g., 3×3
  with 9th slot empty) with `#767676` borders, sized generously across a full
  page (`\slicepage`) with no per-slice title headers. Prefer `d = 5` when
  `d = 7` becomes unreadable.
- **2D patch & gate-schedule diagrams:**
  - Show CNOT/CZ interaction order using **arrows** (and small corner step
    numbers directly inside plaquettes when tracing evolving schedules), without
    measurement ancilla dots or opaque white boxes behind arrows.
  - Draw logical operators along the **patch midline** by default (or bottom-$X$
    + right-$Z$ when simplifying a two-patch $Y$-evolution walkthrough). Mark
    stabilizers multiplied into observables with **tile hatching**, not opaque
    squares.
  - Mixed-basis stabilizers use **half-red, half-blue** fills consistent with
    the fixed-bulk patch alignment (top-left bulk stabilizer = $Z$).
  - Time flows **bottom-to-top** consistently. Show walking patches as
    partially overlapping translucent snapshots in one combined figure.
- **Circuit & ZX diagrams:**
  - Use standard meter icons for measurements (not boxed `MZ`) and direct
    vertical classical control wires for inline Pauli feedback.
  - Draw ZX diagrams with **Red ($X$)** and **Blue ($Z$)** spiders (never PyZX
    green/red), **Green** for $Y$, **Purple** for $T$, split-color for selective
    nodes. Omit zero phases and omit `"H"` inside yellow Hadamard boxes. Keep
    spider radii compact and proportionate.
