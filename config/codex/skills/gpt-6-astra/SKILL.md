---
name: gpt-6-astra
description: Tune prompts, AGENTS.md, and skills for GPT-6 Astra when requested. Use for Astra autonomy, instruction conflicts, writing, delegation, and verification behavior; not merely because Astra is the current model.
---

# GPT-6 Astra prompt tuning

Improve the requested instruction surface. Loading this skill does not change
the model, reasoning effort, permissions, or unrelated configuration.

## Review and edit

Read the target instructions, their scope, and referenced workflows before
changing them. Check current [official Astra guidance](https://developers.openai.com/api/docs/guides/latest-model#prompting-best-practices)
for model-specific recommendations; confirm the page still describes Astra.
If it is unavailable, disclose that the review uses local guidance.

Look for concrete sources of unwanted behavior:

- **Premature stops:** redundant approvals, forced one-pass limits, and offers
  to continue work the user already requested. Preserve actual permission gates
  and ask early for information that changes the result.
- **Instruction conflicts:** distinguish user choices, requirements, and
  defaults. Keep preferences in global instructions and domain constraints
  in skills; remove duplicate rules that can drift apart.
- **Excessive output:** specify concise outcomes and relevant evidence without
  forcing a template on every answer or suppressing requested explanations.
- **Unhelpful delegation:** define independent scopes and result ownership;
  delegate when available and useful, without forcing it for small tasks.
- **Excessive verification:** retain required checks and meaningful regression
  coverage; remove repeated or unrelated checks after sufficient validation.
- **Unavailable workflows:** verify local references and tool availability;
  provide a working fallback instead of requiring absent plugins or commands.

Make focused changes that preserve task scope and domain invariants. For a
review-only request, report findings without editing. For skill changes,
validate frontmatter and links and check realistic requests against the
revised routing, approval, and stopping rules. Report what was actually checked.
