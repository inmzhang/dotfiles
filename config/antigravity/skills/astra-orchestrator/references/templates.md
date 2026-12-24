# Briefs for GPT-6.3 Astra

Adapt one brief to the actual request. Include the user's constraints and
authorized scope. Replace placeholders, omit irrelevant lines, and pass the
text literally without secrets.

## Delivery by runtime

- **T3 Code**: Pass the prepared brief directly as `task` in `delegate_task`
  (or as `message` in `t3_thread_send` for steering and follow-ups).
- **Herdr**: Capture the brief in a single-quoted heredoc so shell expressions
  stay inert, then send it:

```sh
brief=$(rtk proxy cat <<'TASK'
<prepared brief>
TASK
)
rtk proxy hc send --if idle "$worker" "$brief"
```

For live steering or follow-ups in Herdr, send `$update` with
`rtk proxy hc send "$worker" "$update"`.

## End-to-end task

```text
Deliver <outcome> for <audience or use case> in <workspace>. The original
request is <request>. Preserve <constraints>. You may change <scope>.

Prove it works with <acceptance checks>. An exceptional result would also
<stretch outcome>. Identify the hardest assumption and test it early. Challenge
my proposed approach if you see a stronger one. Follow the evidence through
implementation and verification. Before finishing, try to break the result
on <realistic failure case> and fix material gaps within scope.

Work within <limits>. If simulations or sweeps are compute-heavy, use the
`slurm-clusters` skill (`m6cluster` / `m9cluster`) to run them in Slurm
allocations across as many cores or array tasks as needed instead of running
heavy jobs locally; keep local runs for fast smoke tests and small checks.
Flag decisions that require me, continue unaffected work, and ask before
changing the deliverable. Return the artifact, decisive evidence, and any
unresolved limitation. Leave additional agent launches to Gemini.
```

## Benchmark or competition

```text
Optimize <metric and direction> under <correctness and resource constraints>.
The baseline is <result and conditions>. The target is <target>. What change
could move the practical limit? Test that idea against the simplest credible
alternative. If local tuning stalls, reconsider the algorithm, representation,
or problem formulation. Preserve the strongest reproducible candidate.

Use <command and inputs> for comparison. Keep scoring code, fixtures, and
held-out data untouched. Use a fast proxy for exploration if useful. Verify
the winner on the full workload under comparable conditions, repeating noisy
measurements. Report the absolute results, delta, trade-offs, and how to
reproduce them. Stop at <agreed endpoint or budget>.
```

Gemini checks the baseline and scoring assumptions, inspects the diff for
shortcuts or leakage, and reproduces the winning result independently.
For an all-input guarantee, explain why the change preserves the invariant
and test adversarial cases. Passing a sample alone cannot prove equivalence.

## Steering a live run

```text
The current change helps small inputs, but the full run still spends 80% of
its time rebuilding the index. Check that measurement. Could we remove the
rebuild entirely? Keep the current best available and compare on the same
workload, including updates that invalidate the index. Continue toward the
original goal within the remaining budget.
```

For monitoring, specify the source, change to watch for, permitted response,
and deadline or terminal event. Keep progress updates for meaningful findings,
changes of direction, and decisions the user can still influence.
