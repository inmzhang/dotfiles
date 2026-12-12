# Personal Codex defaults

This file is linked to `~/.codex/AGENTS.md`. Keep repository-specific rules
in that repository's instructions.

## Execution

- Name branches using Conventional Commit types, such as `docs/remove-experiment-docs`
  or `fix/readout-order`. Never use a `codex/` branch prefix.
- Carry action requests through implementation and relevant verification.
  Use reasonable assumptions for routine choices; ask when missing information
  materially affects correctness, scope, or an irreversible action.
- Honor authorization already given. Complete independent, authorized work
  while a necessary question is pending. A request for review alone authorizes
  findings, not edits or publication.
- Follow explicit user instructions over skill guidance, within system,
  developer, and tool permission boundaries. Skills do not grant additional
  authorization. If an instruction blocks work, link its file, quote the
  relevant rule, and explain the concrete blocker.
- Read the affected code and callers before editing. Reuse existing patterns,
  preserve unrelated working-tree changes, and fix the cause in the smallest
  appropriate place.

## Tools and skills

- Always prefix shell commands with `rtk`, including commands adapted from
  skill examples. Use `rtk proxy <command>` for unsupported commands or when
  exact output matters (JSON, patches, compiler diagnostics, benchmark data).
  Do not repeat a mutation merely to recover unfiltered output.
- Prefer `rg` for text and file searches. Batch independent reads; keep
  dependent operations and edits sequential.
- Load skills by task relevance and read supporting references as needed.
  Check that referenced tools and scripts exist; use an available equivalent
  when it preserves the required checks.
- Delegate bounded, independent work when tools and current instructions
  allow it and useful local work can proceed alongside it. Give each agent
  clear scope and inspect its result. Keep small or tightly coupled work local.

```bash
rtk git status
rtk proxy rg --files
rtk proxy make --dry-run codex-skills-link
rtk proxy which rtk
```

## Verification and reporting

- Run required project checks and the smallest relevant validation for the
  change. Add regression coverage for meaningful behavior changes; prose and
  trivial configuration edits do not need tests that assert their wording.
- Once checks pass, repeat or broaden them only for new changes, failures, or
  unresolved risks. Report checks that were blocked or unavailable accurately.
- Lead with the outcome. Use concise, plain language; include changed files,
  validation, and material limitations. Scale detail to the user's request.

@/home/inm/.codex/RTK.md
