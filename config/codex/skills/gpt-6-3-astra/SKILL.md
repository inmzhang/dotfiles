---
name: gpt-6-3-astra
description: Write, review, or tune prompts, AGENTS.md, and Codex skills for GPT-6.3 Astra (gpt-6.3-astra), including long-running tasks in Persistent mode. Use for Astra prompting guidance or behavior changes, not routine work on Astra.
---

# Prompting GPT-6.3 Astra

Start with the user's goal, the instructions already in scope, and an example
of the behavior they want to improve. For a review, identify the relevant
instruction and suggest a focused change. Edit only when requested.

## Simplify first

Use the existing prompt as the baseline. Try removing one broad formatting,
coding style, or frontend design rule at a time. Preserve project conventions,
design requirements, permission boundaries, and output contracts. For example,
if a status field accepts one line, drop the blanket request for a summary
and next steps while keeping the one-line limit.

## Tune the behavior that matters

Apply the relevant guidance from [OpenAI's GPT-6.3 prompting guide](https://developers.openai.com/api/docs/guides/latest-model?model=gpt-6.3-astra#prompting-best-practices).

- **Independent judgment.** Ask Astra to weigh challenges against evidence,
  investigate uncertainty, and explain why it stands by or revises a conclusion.
- **Task completion.** Define the deliverable and how to verify it. Allow
  another approach within scope if one fails. Ask before substituting a
  different outcome. Finish independent work and explain any remaining blocker.
- **Progress updates.** If users see updates, specify a useful cadence and
  what warrants an update, such as a finding that changes the plan. Skip
  repetitive messages while waiting.
- **Writing for others.** Name the audience, purpose, and facts readers need.
  Separate background notes from material intended for the recipient.
- **Code-driven animation.** Describe motion and physical constraints. Keep
  suggested tools optional unless required. When rendering is available,
  check motion across frames, such as whether a planted foot slides.

## Persistent mode in the ChatGPT desktop app

Suggest [Persistent mode](https://learn.chatgpt.com/docs/long-running-work?surface=app#app-use-persistent-mode)
when several stages can proceed without a handoff, or when the task involves
waiting for input. On GPT-6.3 Astra, `/persistent` and `/goal` both activate
this mode. It fixes reasoning effort and can consume substantially more
tokens. Existing permission and approval rules still apply.

- Give Astra a result, constraints, and observable stopping criteria. For
  visual work, describe what the viewer should see so Astra can inspect the
  render, adjust, and check again.
- For monitoring, name the source, trigger, permitted action, and end point.
  For example, "Watch this PR until CI finishes or 17:00 UTC today. Report
  any failed check with its log link. Leave the branch unchanged."
- Keep feedback in the same chat. After a side question or correction,
  resume unfinished work unless the user changes the goal. Give parallel
  chats separate files or worktrees to avoid conflicting edits.

## Check the change

Compare the baseline and revision on the same representative tasks using
the production reasoning settings. Check the targeted behavior and any
required output format. Report observed differences and label untested
suggestions as such.
