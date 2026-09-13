---
name: linux-perf
description: Profile Linux applications with perf and analyze CPU hotspots, call graphs, and syscall overhead. Use for perf collection or interpretation and measured optimization; existing profiles can be analyzed without recording or changing system permissions.
---

# Linux perf

Use the supplied profile or collect the smallest representative recording needed
for the requested diagnosis. A diagnosis request does not authorize code changes.
Resolve command placeholders to the actual workload, PID, and artifact paths.

## Access and build setup

When collecting new data, inspect the installed `perf`, target ownership, and
current permissions first:

```bash
perf --version
cat /proc/sys/kernel/perf_event_paranoid
cat /proc/sys/kernel/kptr_restrict
```

Try process-scoped user events (`cycles:u`) under the existing policy. Access
depends on kernel/distribution restrictions, credentials, and container settings;
user-space profiling is not guaranteed to work without privileges. Filtering a
report with `--dsos` changes displayed data, not collection permissions.

If access fails, report the exact error and use supplied data or another available
profiler where appropriate. Request only the permission needed for the blocked
collection. Do not automatically grant capabilities or write sysctl files.
Persistent setup is a separate, explicitly authorized system change. For that
work, consult [kernel perf security](https://www.kernel.org/doc/html/latest/admin-guide/perf-security.html):
`CAP_PERFMON` is preferred over broad `CAP_SYS_ADMIN`; kernel symbol visibility
is a separate access concern.

Profile a representative optimized build with debug symbols and usable stacks.
Use frame pointers or `--call-graph dwarf` as appropriate. Avoid sanitizer overhead
in performance comparisons unless the sanitized workload is the subject. Keep
sanitizers available for correctness checks. Preserve build flags between runs.

## Collect and inspect

Use unique output paths so earlier evidence is retained. Adjust the example's
30-second duration to workload and budget; record during actual load.

```bash
perf record -p <PID> -e cycles:u -F 99 --call-graph dwarf -o <profile.data> -- sleep 30
perf report --stdio -i <profile.data> --no-children --sort symbol
perf report --stdio -i <profile.data> -g graph --max-stack 20
perf annotate --stdio -i <profile.data> --symbol <hotspot>
```

Prefer `--stdio` in agent sessions; use the interactive report when the user
wants it. Inspect sample counts, lost samples, and stack quality before drawing
conclusions. Use Self% for direct cost and Children%/call graphs to attribute
callee costs to callers. Percentages alone do not establish elapsed-time gains.

Trace expensive library or kernel work to callers without hiding it prematurely.
High kernel activity is a clue, not proof of a user-code bug. On-CPU sampling
cannot by itself explain off-CPU waits; choose tracing appropriate to that symptom.

## Follow the evidence

Read only the relevant reference and sections:

- [CPU hotspots](references/topics/cpu-hotspots.md): expensive functions,
  call chains, instruction and cache investigation.
- [Syscalls](references/topics/syscalls.md): syscall-heavy workloads, contention,
  I/O and batching candidates.

Treat pattern tables as hypotheses. Confirm the workload and semantics before
selecting a change; reuse an existing implementation where appropriate.

## Validate and report

For requested optimizations, compare baseline and candidate under the same input,
flags, concurrency, and measurement conditions. Measure the user-facing metric
(latency, throughput, or runtime) as well as the affected hotspot. Run relevant
correctness checks, then repeat measurements only as needed to resolve noise.
Stop when the requested target/budget is met or evidence supports no further
useful experiment. Report measured results, uncertainty, and any unmet target.
For diagnosis-only work, deliver the evidence and proposed next step.
