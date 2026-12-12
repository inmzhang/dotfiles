---
name: slurm-clusters
description: Use for Slurm jobs on m6cluster or m9cluster, including choosing a partition, staging a run, submitting or diagnosing jobs and arrays, and retrieving outputs.
---

# Slurm clusters

Connect from the local machine with the configured SSH alias. Use the cluster the user requests or the project's existing job configuration.

| SSH alias | Partition |
| --- | --- |
| `m6cluster` | `amd_512q` |
| `m9cluster` | `amd_m9_768` |

For a new run, check partition availability and limits. These commands are read-only.

```bash
rtk proxy ssh -T -o BatchMode=yes -o ConnectTimeout=10 m6cluster 'sinfo -h -p amd_512q -o "%P %a %l %c %m"'
rtk proxy ssh -T -o BatchMode=yes -o ConnectTimeout=10 m9cluster 'sinfo -h -p amd_m9_768 -o "%P %a %l %c %m"'
```

If the managed workspace rejects the system SSH keepalive include because of its ownership, retry with `ssh -F ~/.ssh/config` to load the user alias directly.

- Use login nodes for staging, submission, and status. Run compute-heavy commands in a Slurm allocation. Match worker and thread counts to the allocated CPUs, and size memory, time, and array concurrency for the workload and current limits.
- Stage the needed files into a dedicated remote run directory. Use an explicit working directory and verify the selected interpreter, imports, and input paths there. Create the log directory before submission. Use `%A_%a` in array log names and give each task its own output path.
- Submit with `sbatch --parsable` and record the alias and job ID. Use `squeue -j JOB_ID` for active or pending work. When jobs leave the queue, check `sacct -j JOB_ID --format=JobID,State,ExitCode,Elapsed,MaxRSS` and inspect the task logs and expected outputs. If the submission response was lost, check the queue and accounting for the original job name before retrying.
- Retrieve results from the run directory and check them against the expected output list. For arrays, retry only failed or missing tasks after diagnosing the failure.

For sharded sweeps and Clifft workflows in the `qec-circuit-research` repo, read [QEC circuit research](references/qec-circuit-research.md).
