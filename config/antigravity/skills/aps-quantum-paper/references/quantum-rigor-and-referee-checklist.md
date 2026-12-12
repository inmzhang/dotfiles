# Quantum Computation Technical Rigor & Referee Checklist

Apply **only** the verification card(s) matching the manuscript's actual claims, plus the cross-cutting metric and provenance checks in Section 2. Every check below targets a concrete failure mode that invalidates headline claims under *PRX Quantum* / APS peer review.

---

## 1. Conditional Subfield Verification Cards

### Card A: Quantum Error Correction (QEC) & Decoding
- **Threshold vs. Crossing vs. Pseudothreshold**: Distinguish an asymptotic family threshold ($d \to \infty$), a finite-size two-distance crossing, and a single-code pseudothreshold ($P_L(p) = p$). Check sensitivity of fitted thresholds to the fit window and to dropping the smallest distance.
- **Noise Model & Circuit Schedule Completeness**: Specify state-prep, idle, 1Q/2Q gate, and measurement fault channels (and whether bias, leakage, erasure, crosstalk, or correlated/analog syndrome records are modeled). Verify CNOT check schedules for hook faults that reduce circuit fault distance $d_{\mathrm{eff}} < d$.
- **Even/Odd Fault-Distance Parity Check**: Under independent rate-$p$ faults with circuit fault distance $d_{\mathrm{eff}}$, verify that failure exponents use $\lceil d_{\mathrm{eff}}/2 \rceil = \lfloor (d_{\mathrm{eff}}+1)/2 \rfloor$—at even $d_{\mathrm{eff}} = 4$, a weight-4 logical fault splits into two weight-2 halves sharing a syndrome, so minimum-weight decoding can fail at $\mathcal{O}(p^2)$, **not** $\mathcal{O}(p^3 = p^{\lceil(4+1)/2\rceil})$ unless postselection or specialized hypotheses hold!
- **Shot Counts, Zero-Failure Bounds & Postselection**: Report both failure counts and total trials $N$ (and logical observable convention: per round, per $d$ rounds, or per gadget; single logical qubit vs. all $k$ qubits). With $0$ failures in $N$ IID trials, the one-sided $95\%$ upper confidence bound is $1 - 0.05^{1/N} \approx 3/N$—a Monte Carlo plot of $10^5$ shots **cannot** claim a measured $10^{-12}$ rate (label sub-threshold projections explicitly as *extrapolated*). For postselected/cultivation protocols, report acceptance probability *and* conditional logical error rate together.
- **Decoder Latency Distribution**: Report worst-case/tail decoding latency alongside mean throughput when claiming real-time backlog-free fault tolerance.

### Card B: Fault-Tolerant Compilation & Architecture Co-Design
- **Logical-to-Physical Spacetime Path**: Trace the full compilation pipeline from abstract logical gates to a physical spacetime schedule: native operations, qubit connectivity/routing graph, code distances per stage, routing/lattice-surgery workspace ancillas, measurement/reset durations, and classical feed-forward latency.
- **$T$-Count vs. Sequential Adaptive $T$-Depth**: Separate total non-Clifford ($T$ / Toffoli / CCZ) count, sequential $T$-depth (critical path under adaptive Pauli-frame measurements), factory/cultivation throughput, magic-state buffer qubits, and distillation/cultivation retry overhead. Equal $T$-counts can have drastically different wall-clock runtimes!
- **Matched Total Error Budget**: Compare competing compilation schemes at matched **total** logical failure budget $\varepsilon_{\mathrm{tot}}$ and synthesis precision—summing Clifford/routing synthesis error, idle memory error during routing/feed-forward, active logical-gate error, and magic-state injection error.
- **Small-Instance Semantic Verification**: Where compiler transformations or rewrite rules are introduced, check equivalence on small circuits up to declared global phase, clean ancilla disposal, and measurement-dependent Pauli-frame updates.

### Card C: Quantum Algorithms & Complexity Theory
- **End-to-End Parameter Tracking**: Carry instance size, bit precision, spectral gap or promise, block-encoding subnormalization $\alpha$, initial state overlap $\abs{\braket{\psi_0}{\psi_{\star}}}$, target error $\varepsilon$, and failure probability $\delta$ explicitly through theorem statements and resource tables.
- **Access & Uncomputation Accounting**: Separate classical preprocessing, state-preparation cost, controlled-$U$ and $U^\dagger$ oracle calls, garbage uncomputation, adaptive rounds, total queries, coherent circuit depth, two-qubit/non-Clifford gate counts, and classical output size.
- **Readout Regime Precision**: Do not write generic $\mathcal{O}(1/\varepsilon^2)$ or $\mathcal{O}(1/\varepsilon)$ readout factors without stating hypotheses:
  - *Bounded single observable*: IID shots at confidence $1-\delta$ scale as $\mathcal{O}(\varepsilon^{-2}\log(1/\delta))$.
  - *Classical shadows ($M$ observables)*: Specify the random unitary ensemble (local Clifford vs. global Clifford vs. fermionic Gaussian), the observable-dependent shadow norm $\norm{O}_{\mathrm{shadow}}^2$, $\log(M/\delta)$, and median-of-means / postprocessing cost.
  - *Coherent amplitude / phase estimation*: State required controlled/reflected state-prep calls and maximum coherent circuit depth.
- **Matched Classical Comparator**: Benchmark speedups against the strongest classical algorithm under **matched input access and output guarantee** (e.g., sample/query dequantization, sparse Krylov, tensor networks, or randomized linear algebra—not naive $2^n$ dense diagonalization).

### Card D: Hamiltonian & Many-Body Quantum Simulation
- **Model & Target Specification**: State the Hamiltonian representation (Pauli LCU, sparse, second-quantized/grid), boundary conditions, interaction range, system size $n$, evolution time $t$, and target physical observable vs. full-state target.
- **Explicit Error Budget Allocation**: Partition total error across basis/cutoff/lattice truncation, initial state preparation, time-evolution approximation (product-formula order + commutator bound, or qubitization `PREPARE`/`SELECT` + $\lambda = \sum_j \abs{\alpha_j}$), gate synthesis, observable sampling, and hardware noise. Remember that small local-observable error **never** implies small full-state or channel error.
- **Convergence & Classical Baselines**: Validate small instances against exact diagonalization, sweep time step / cutoff / bond dimension independently, and compare against classical baselines (MPS/DMRG, PEPS, Pauli propagation) evaluated on the *same* observable, time window, and error tolerance.

---

## 2. Cross-Cutting Metric & Numerical Provenance Hygiene

1. **Factor-of-Two & Domain Conventions**:
   - Explicitly distinguish **diamond norm** $\norm{\mathcal{E}-\mathcal{F}}_\diamond$ from **diamond distance** $\frac{1}{2}\norm{\mathcal{E}-\mathcal{F}}_\diamond \in [0,1]$.
   - Use **trace distance** $\frac{1}{2}\norm{\rho-\sigma}_1$ or **infidelity** $1 - F(\rho,\sigma)$ (stating whether $F$ is squared or unsquared!) for quantum *states*; reserve diamond norm/distance for quantum *channels*.
   - State exact depolarizing parameter conventions ($p$ total nonidentity Pauli fault probability vs. $\lambda$ mixing weight with $\id/d^2$ vs. average gate infidelity $1 - \bar{F}$, noting dimension factors and coherent $\sqrt{1-\bar{F}}$ worst-case scaling).
   - For quasiprobability / PEC error mitigation, distinguish single-layer negativity $\gamma_1$, total circuit sampling overhead $\gamma_{\mathrm{tot}}^2$, and measured finite-sample estimator variance.
2. **Numerical Provenance & Claim Tagging**:
   - Link every reported numerical figure/table entry to its exact data file, configuration/seed, analysis script, and uncertainty estimator.
   - Label every claim in the Claim-Evidence Map with its epistemic status: **`proved`**, **`measured`**, **`fit/extrapolated`**, or **`conjectured`**.

---

## 3. Author-Side Mock Referee & Rebuttal Protocol (Mode D)

> **APS Peer-Review Policy Guardrail**: Use this protocol strictly for **author-side self-review** of the user's own manuscript or for drafting responses to referee reports received by the authors—never use generative AI to evaluate another group's confidential peer-review manuscript in violation of APS reviewer confidentiality rules.

### Mock Referee Evaluation Output
1. **Venue Fit & Pillar Verdict**: Test whether a skeptical *PRX Quantum* editor/referee could argue for transfer to *PRA*, and identify how to sharpen the broad framing or missing baseline if so.
2. **Severity-Ranked Technical & Presentation Findings** (each anchored to `file.tex:line` or `Eq. (X)`):
   - `🔴 Blocker`: Invalid proof step (give explicit limiting case or counterexample), overclaim vs. evidence, missing baseline/noise disclosure, or build/citation error.
   - `🟡 Major`: Ambiguous assumption, incomplete error budget, unclear figure/table baseline, or cross-disciplinary readability barrier.
   - `🔵 Minor / Copyediting`: Verified REVTeX/APS style improvements.

### Point-by-Point Referee Rebuttal Workflow
1. Number every distinct editor and referee comment (`E.1`, `R1.1`, `R1.2`, ...).
2. **Generate responses ONLY for completed manuscript edits**; if an additional run or proof is still pending, mark it explicitly as `[PLANNED / TODO]` rather than claiming the revision is already in the text.
3. For each point: quote the referee comment, give a direct non-defensive technical answer (or justified rebuttal backed by equations/data), and cite exact revised locations (`Sec. III.B, Eq. (12)`).
4. When requested and `latexdiff` is available, generate a marked diff against the submitted `.tex`, compile **both** clean and diff PDFs with `tectonic`, and re-verify equation/section numbers afterward.
