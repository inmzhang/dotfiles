---
name: slurm-clusters
description: Use for Slurm jobs, quotas, and proxy setup on BSCC-A (bscccluster1 and bscccluster2), m6cluster, or m9cluster. Covers staging, submission, job and array diagnostics, and output retrieval.
---

# Slurm clusters

Connect from the local machine with the configured SSH alias. Use the cluster the user requests or the project's existing job configuration.

| SSH alias | Usual partition | Login node HTTP proxy |
| --- | --- | --- |
| `bscccluster1` | `amd_256` | `http://172.16.21.209:8888` |
| `bscccluster2` | `amd_256` | `http://172.16.21.209:8888` |
| `m6cluster` | `amd_512q` | `http://172.16.2.15:8888` |
| `m9cluster` | `amd_m9_768` | `http://172.18.1.1:8888` |

For a new run, check partition availability and limits. These commands are read-only.

```bash
rtk proxy ssh -T -o BatchMode=yes -o ConnectTimeout=10 bscccluster1 'sinfo -h -p amd_256 -o "%P %a %l %c %m"'
rtk proxy ssh -T -o BatchMode=yes -o ConnectTimeout=10 bscccluster2 'sinfo -h -p amd_256 -o "%P %a %l %c %m"'
rtk proxy ssh -T -o BatchMode=yes -o ConnectTimeout=10 m6cluster 'sinfo -h -p amd_512q -o "%P %a %l %c %m"'
rtk proxy ssh -T -o BatchMode=yes -o ConnectTimeout=10 m9cluster 'sinfo -h -p amd_m9_768 -o "%P %a %l %c %m"'
```

If the managed workspace rejects the system SSH keepalive include because of its ownership, retry with `ssh -F ~/.ssh/config` to load the user alias directly.

## BSCC-A accounts and limits

Both aliases reach the same Slurm cluster (`newbscc-a`) with separate users, home directories and quotas. Stage files and track jobs separately for each alias. Use disjoint shards and output paths when splitting a run.

| SSH alias | User | Concurrent nodes | Cores at 64 per node | Pending + running jobs |
| --- | --- | ---: | ---: | ---: |
| `bscccluster1` | `a0s001947` | 50 | 3,200 | 20 |
| `bscccluster2` | `a0s003460` | 20 | 1,280 | 50 |

Use `-p amd_256` explicitly. The first user also has `amd_512`, `amd_1T`, `amd_2T` and `amd_fast`. Recheck limits and current usage for each selected user before sizing a run.

```bash
rtk proxy ssh bscccluster1 'sacctmgr -P show assoc where user=$USER format=Cluster,Account,User,GrpTRES,MaxSubmit; squeue -r -u "$USER" -o "%i %T %D %C"'
```

BSCC-A schedules whole nodes. Each array element counts toward `MaxSubmit` even with a concurrency cap. With one node per job, the first user can occupy only 20 nodes. To use all 50, distribute work across nodes with `srun`, for example 10 jobs of 5 nodes each. Both users together can request up to 70 nodes (4,480 cores) subject to availability and account credits.

## Downloads

On a BSCC-A login node, set the proxy in the current shell before downloading dependencies. Compute nodes are offline, so install into shared storage before submission. For M6 or M9 substitute the corresponding URL above.

```bash
export http_proxy=http://172.16.21.209:8888
export https_proxy="$http_proxy" ftp_proxy="$http_proxy" HTTP_PROXY="$http_proxy" HTTPS_PROXY="$http_proxy"
curl -fsSL --max-time 20 https://pypi.org/pypi/pip/json -o /dev/null
```

PyPI downloads worked on `ln23`, `ln25` and `ln26`. No switch to `ln25` was needed. The alternative `http://10.255.128.100:3128` timed out there for both users. GitHub access was intermittent. If needed, download locally and transfer with `rsync`.

## Running jobs

- Use login nodes for staging, submission, and status. Run compute-heavy commands in a Slurm allocation. Match worker and thread counts to the allocated CPUs, and size memory, time, and array concurrency for the workload and current limits.
- Stage the needed files into a dedicated remote run directory. Use an explicit working directory and verify the selected interpreter, imports, and input paths there. Create the log directory before submission. Use `%A_%a` in array log names and give each task its own output path.
- Submit with `sbatch --parsable` and record the alias and job ID. Use `squeue -j JOB_ID` for active or pending work. When jobs leave the queue, check `sacct -j JOB_ID --format=JobID,State,ExitCode,Elapsed,MaxRSS` and inspect the task logs and expected outputs. If the submission response was lost, check the queue and accounting for the original job name before retrying.
- Retrieve results from the run directory and check them against the expected output list. For arrays, retry only failed or missing tasks after diagnosing the failure.

For sharded sweeps and Clifft workflows in the `qec-circuit-research` repo, read [QEC circuit research](references/qec-circuit-research.md).
