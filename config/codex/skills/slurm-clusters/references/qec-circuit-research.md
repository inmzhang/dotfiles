# QEC circuit research

## Plan-based sweeps

In the `qec-circuit-research` repo, `scripts/hpc_submit_slurm.py` reads plans using `m6` and `m9` as cluster keys. Existing plans are under `results/hpc_plans/`. Preview the requested plan locally before submitting.

```bash
rtk proxy python3 scripts/hpc_submit_slurm.py submit --plan PLAN.json --tag RUN_TAG --dry-run
```

- Read the current launcher for the remote checkout, interpreter, and resource defaults. The preview shows a task count and up to six commands per cluster. Read the batch header for the array concurrency cap. The preview estimates peak CPU usage using 45 slots for both clusters, while the current m6 header uses 40. Per-job `cpus` values control worker counts, so check them against the per-cluster CPU allocation in the header.
- Live `submit` syncs the local checkout to `~/qec-circuit-research` on each selected cluster with `rsync --delete`. Check that the remote directory is the intended mirror and that the calculated deletions are in scope before using it. Use an isolated run directory when the remote checkout holds other work.
- `pull --tag RUN_TAG` collects JSON into `results/hpc_sweeps/RUN_TAG/`. Check that all expected shards arrived and use disjoint job tags for work split across clusters, since the pull command combines their directory trees. Use `scripts/hpc_merge_shards.py` for these shards.

## Clifft sweeps

- Use `scripts/hpc_clifft_worker.py` and `scripts/hpc_clifft_merge.py`. For a known m9 example, read `research/m3/sample.sh` and its experiment log. That run uses `~/workspace/bsd-paper-sampling/.venv/bin/python` with a checkout-local `m9_site_clifft14` overlay. Verify the required versions and imports for the chosen experiment on its target cluster.
- Match `--workers` to `SLURM_CPUS_PER_TASK` and use single-threaded BLAS and OpenMP with multiprocessing. Check the worker's seed arithmetic when assigning disjoint seed ranges. Record run settings and the shard-to-seed mapping, and merge each statistical shard once.
- Read the submitted batch script and arguments to resolve the worker's `--out` path. Copy the expected shards directly from that run directory. The M3 wrapper writes `data/TAG-ARRAY_INDEX.json`.
