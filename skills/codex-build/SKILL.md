---
name: codex-build
description: "Use for an explicit Codex build of a concrete work order with independent Claude inspection. Use claudex-loop for host-based planning."
---

# Codex Build

Compatibility entry point: the builder is explicitly Codex. The shared workflow and executable live in the sibling `claudex-loop` skill; install that skill alongside this one.

Load the shared [build reference](../claudex-loop/references/build.md) and [runtime reference](../claudex-loop/references/runtime.md). Preserve `SPEC_FILE` (mapped to the runner's `--plan`), `LOG_FILE`, `PROOF_CMD`, `MAX_FIX_ROUNDS`, and explicit model/effort arguments. The spec may have any filename; never substitute PLAN.md silently. Read installed `claudex-prefs` when available and resolve explicit builder/inspector model and effort by difficulty before launching either CLI; use [claudex-route](../claudex-route/SKILL.md) when personal preferences are unavailable. Preserve the explicit Codex builder choice.

- In Claude Code, Claude coordinates and delegates implementation to Codex through the runner's `build --host claude --builder codex` path. Run proof checks independently and obtain a fresh Claude inspection. Log evidence and limitations.
- In a personal Antigravity session, use `build --host antigravity --builder codex --data-scope personal` and a fresh Claude inspector. Keep City repositories and City data out of Antigravity.
- In Codex, implement in the current host session with its normal tools, then use a fresh Claude inspector through `inspect --host codex --builder codex`. Do not ask Codex to certify its own changes as independent review.

Use the current valid plan approval when this follows claudex-loop. An explicitly requested standalone work order can use `--unreviewed-spec`, with that status recorded. If the spec still needs consequential decisions, settle those before delegating; do not build by inventing missing requirements.

Preserve unrelated changes, record the baseline, independently run the proof, inspect staged and new files as well as the unstaged diff, and carry the remaining fix and inspection budgets across handoffs. Stop at the project repair limit. After a Claude takeover, require fresh Codex inspection of Claude's edits; if both contributed, log authorship and have each inspect the other's changes. Never present an earlier review as covering later fixes. Present the completed diff for any remaining sign-off required by the user's authorization.
