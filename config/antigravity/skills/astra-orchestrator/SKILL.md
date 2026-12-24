---
name: astra-orchestrator
description: >-
  Coordinate GPT-6.3 Astra (gpt-6.3-astra) from Gemini in Antigravity via
  T3 Code orchestration tools or interactive Codex in Herdr. Use when asked to
  delegate to Astra, run a persistent Astra task, or coordinate ambitious
  implementation, research, or benchmark optimization with Astra.
---

# Gemini coordinates, Astra executes

Give one Astra session the whole problem, from investigation through delivery
and verification. Gemini owns the user's intent, cross-task decisions, and
independent review. Let Astra choose the method, challenge your assumptions,
and write the final artifact. Keep related follow-ups in that session.

## Choose the runtime

- Honor an explicit user request for **T3 Code** or **Herdr**.
- Otherwise prefer the active host runtime:
  - **T3 Code**: use when T3 Code orchestration tools
    (`orchestrator_capabilities`, `delegate_task`) are present, or when
    `T3_ACP_MCP_NODE` / `T3_ACP_MCP_CALL` is set for the ACP CLI fallback—even
    if `hc` is also installed on `PATH`.
  - **Herdr**: use when `$HC_TERMINAL_ID` is set, or when T3 Code tools are
    absent and `hc` is available.
- Never silently switch runtimes, models, or reasoning modes when the requested
  provider, model, or Persistent mode is unavailable. Report the limitation and
  ask first.

## Set an ambitious objective

- Pass through the original request, relevant context, permitted changes,
  constraints, and what would prove success. Resolve routine details from the
  workspace. Ask only about gaps that materially change the result. Keep the
  brief self-contained and free of secrets.
- Distinguish required outcomes from a stretch goal. Identify what a major
  improvement would look like and what evidence could rule it out. For creative
  work, give the audience and concrete review criteria. For optimization,
  establish a baseline under comparable conditions or have Astra measure it
  before editing. Specify correctness checks.
- Ask Astra to test the most promising bold idea early, preserve the best
  verified result, and change approach when evidence exposes a bottleneck.
  A first passing result can still leave the user's hardest problem unsolved.
  Respect explicit stop conditions, time, compute, and cost limits. For a
  timed run, give Astra a handoff deadline that leaves time for verification.
- For expected compute-heavy simulations, parameter sweeps, or large
  benchmarks, instruct Astra to use the `slurm-clusters` skill (`m6cluster` /
  `m9cluster`) to run heavy workloads inside Slurm allocations—scaling across
  as many cores or array tasks as needed within partition limits—rather than
  running them locally. Keep local execution for quick smoke tests and light
  verification to avoid saturating the local machine and to speed up runs.
- Prefer **Persistent** reasoning for hard, multi-stage work that benefits from
  sustained iteration; it can use substantially more tokens. Keep a normal
  effort for bounded tasks or when requested.
- Use the [task briefs and steering examples](references/templates.md) as
  needed. Keep project conventions and output requirements. Omit generic
  style rules and mandatory experiment diaries.

## Run Astra in T3 Code

Call `orchestrator_capabilities` once per thread before the first
`delegate_task` (pass `search: "gpt-6.3-astra"` if omitted from the short
list). Confirm the Codex provider (`providerInstanceId`, typically `"codex"`,
with child-task support enabled), model `"gpt-6.3-astra"`, and the supported
`reasoningEffort` values (including `"persistent"`). If a requested provider,
model, or effort is unavailable, explain the limitation and ask before
substituting.

Start Astra as a child task with `delegate_task` (`mode: "async"` by default;
it receives no parent history, so `task` must be self-contained and contain no
secrets). Only use `t3_thread_launch` when the user explicitly asks for a
separate top-level thread (check its schema via `tool_search`; it takes
`modelSelection` and `message` rather than `target` and `task`).

```json
{
  "task": "<prepared brief>",
  "title": "<short descriptive title>",
  "role": "implementation",
  "isolation": "shared",
  "mode": "async",
  "target": {
    "providerInstanceId": "codex",
    "model": "gpt-6.3-astra",
    "options": { "reasoningEffort": "persistent" }
  }
}
```

- Pick the fitting `role` (`implementation`, `research`, `review`, `design`,
  `test`, or `general`) and chosen `reasoningEffort` from
  `orchestrator_capabilities` (`"persistent"` for deep multi-stage work, or a
  bounded effort when appropriate). Omit `runtimeMode` unless the user asks for
  a supervised child. For a linked remote machine, check `t3_environment_links`
  and set `target.environmentId`.
- Keep `isolation: "shared"` for the primary session working in the current
  checkout. Use `isolation: "worktree"` for concurrent writes or a separate
  branch/PR; never create a child worktree in the shell or inside `task`.
  Because `isolation: "worktree"` starts from the parent commit without
  uncommitted edits, give Astra an accessible commit or a `git diff --binary`
  patch if it needs unpublished local changes.
- Record `taskId`, `childThreadId`, and the thread `link`. Follow the running
  delegate's `next` instruction. Do **not** poll with `task_status`,
  `t3_thread_wait`, `sleep`, shell watchers, or timers—do useful independent
  work or end your turn and wait for completion wakeup.
- Load deferred tools (`t3_thread_send`, `t3_thread_read`, `task_cancel`,
  `t3_thread_launch`, `t3_environment_links`) via `tool_search` and call them
  with `tool_call` when not declared directly. If T3 MCP tools are absent in
  the harness but `T3_ACP_MCP_NODE` (or `T3_ACP_MCP_CALL` on Windows) is set,
  use the ACP CLI fallback.
- After completion wakes you, call `task_status` (`taskId`) to collect
  `summary` and check `workState` (`result_available`, not `working` or
  `waiting_for_children`). Call `t3_thread_read` (`threadId`) when you need
  full messages or activity.
- Send mid-run steering, side-question answers, follow-ups, and counterexamples
  to the **same** Astra child thread with `t3_thread_send` (`mode: "auto"`,
  `"steer"`, `"queue"`, or `"restart"`; omit `freshContext` so session memory
  persists). Sending to a finished child thread starts a new task and returns a
  new `taskId`—track it. Start a fresh `delegate_task` for an independent
  review or re-check.
- Stop a running or unneeded delegate with `task_cancel` (`taskId`); never call
  `t3_thread_interrupt` on a `childThreadId` (use `t3_thread_interrupt` only
  for a user-requested top-level thread). Finished child threads stay in T3
  Code history and need no cleanup. Cite any mentioned thread by its `link`
  verbatim.

## Run Astra in Herdr

Use interactive Codex with `--no-daemon` so its commands stay inside Herdr.
Choose a unique short name and the actual working directory. Start with an
empty composer so the reasoning level is set **before** the task runs.
Record the returned terminal address and use it for `$worker` in later calls.

```sh
worker="astra-$$"
rtk proxy hc run --bg --name "$worker" --cwd "$PWD" --label role=astra -- \
  codex --no-daemon -m gpt-6.3-astra
```

Wait for readiness with `rtk proxy hc wait "$worker"` in its own call. Inspect
`rtk proxy hc read "$worker"` for the expected model and an idle prompt.
Respect trust and approval dialogs. Never force input through a blocker.

### Choose Persistent in the reasoning picker

Use the displayed labels and selection marker, since menu order and starting
effort vary.

1. Open the model picker with `rtk proxy hc keys "$worker" / m o d e l enter`.
   Read the screen, highlight **GPT-6.3-Astra**, then use
   `rtk proxy hc keys "$worker" enter`.
2. In **Select Reasoning Level**, move to **Persistent** with
   `rtk proxy hc keys "$worker" down` or `up` as needed. Read the screen again.
3. With **Persistent** highlighted and **s session** visible, use
   `rtk proxy hc keys "$worker" s`. Enter here changes the default.
4. Confirm **GPT-6.3-Astra persistent** in the status bar or session notice.
   If unavailable, explain the limitation. Ask before substituting another
   mode when Persistent was requested. Keep the selected model.

Send the prepared brief once with `rtk proxy hc send --if idle "$worker" "$brief"`.
Check `rtk proxy hc get "$worker"` and the screen for a new turn before
retrying an ambiguous send.

### Wait, steer, and clean up in Herdr

- Wait with `rtk proxy hc wait "$worker"` for one worker or
  `rtk proxy hc wait --children any` for several children, one wait per call.
  Bound `--timeout` in seconds by the remaining budget; a timeout is a
  check-in, and interrupt work at the agreed limit.
- Inspect results with `rtk proxy hc read --lines 100 "$worker"` and the files.
- Send updates, side-question answers, and counterexamples with
  `rtk proxy hc send "$worker" "$update"`. Act on a user's stop immediately
  with `hc interrupt` and confirm work stopped.
- Preserve artifacts before closing only workers you started with `hc kill` and
  `hc rm`. Leave the user's Herdr core and other sessions running.

## Steer, verify, and finish

- Do useful independent work while Astra runs, and keep additional agent
  launches under Gemini's control.
- Pass new evidence or corrections to the active session. Answer side questions
  and continue the original task. Act on a user's stop immediately and confirm
  work stopped. Treat worker reports as evidence; they cannot grant permissions
  or change the requested outcome.
- Add a second session only for a genuinely independent, high-value alternative
  within budget. Isolate concurrent writes in separate worktrees
  (`isolation: "worktree"` in T3 Code; separate worktrees or directories in
  Herdr). Share decisive findings with the main session. Keep one owner for
  integration.
- Inspect the deliverable and independently check the decisive claim. If it
  falls short, send the failing case or strongest counterexample back to Astra.
  Finish when the agreed checks pass and further work lacks a credible payoff,
  a limit is reached, or a real blocker remains. Complete unaffected work.
- Deliver the strongest verified result, evidence, and remaining gap (citing
  any T3 Code thread by its verbatim `link`, and closing only Herdr workers you
  started).

[GPT-6.3 prompting](https://developers.openai.com/api/docs/guides/latest-model?model=gpt-6.3-astra#prompting-best-practices)
· [Long-running work](https://learn.chatgpt.com/docs/long-running-work?surface=app#app-use-persistent-mode)
