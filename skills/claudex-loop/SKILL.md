---
name: claudex-loop
description: "Harden a plan with independent Claude/Codex review, then optionally build and cross-inspect it. Start in Claude Code, Codex or Antigravity. The host plans and another provider reviews. Use for claudex this plan, claudex-loop, or the legacy crucible trigger; not for trivial edits."
---

# Claudex Loop

The current conversation owns requirements, planning and coordination. Another provider reviews the plan. After implementation, a fresh session with a different provider from the builder inspects the final code.

## Resolve roles once

Identify the actual host from your runtime, not PATH, installed skills, model-name guesses, or the repository. Multiple CLIs may be installed. Use `host=claude` in Claude Code, `host=codex` in Codex, and `host=antigravity` in Antigravity. If the runtime identity is unavailable, ask which host the user is using once.

| Host | Requirements and plan | Plan reviewer | Default builder | Final inspector |
|---|---|---|---|---|
| Claude Code | Current Claude session | Codex | Claude | Fresh Codex session |
| Codex | Current Codex session | Claude | Codex | Fresh Claude session |
| Antigravity | Current Antigravity session | Explicit `--provider claude\|codex\|grok` | Current Antigravity session | Explicit `--provider claude\|codex\|grok` (or opposite of delegated builder) |

Honor `builder=claude|codex` (or `builder=antigravity` when Antigravity is the host and implements directly). The inspector is always another provider. The host remains coordinator even when another provider builds. To swap the planner, start the conversation in the other host; do not pretend a CLI reviewer is the user's planning conversation.

Check the repository, plan and data before any handoff. Exclude City work and mixed vault material from Grok and Antigravity. Whenever either participates, verify personal scope for the repository and all inputs before adding `--data-scope personal` to every runner turn, including resumes. Stop on a scope refusal. Read installed `claudex-prefs` before selecting models or budgets. Follow its pointer to the global difficulty ladder. Keep the current host model and honor explicit requests within provider and data restrictions. Without preferences, use [Claudex Route](../claudex-route/SKILL.md#select-a-practical-candidate) for selection only.

Resolve each delegated role's model and supported effort before launch. Verify the executable, version and access. Pass `--model` and `--effort` explicitly and preserve both on resume. Report requested, client-effective and provider-observed values separately when available. A failed call gives no verdict and never authorizes substitution. Fable requires explicit selection and established access. Never spawn Fable subagents.

Read [the runtime reference](references/runtime.md) before launching a CLI. Resolve its runner relative to this installed SKILL.md, never relative to the project being reviewed. Use absolute paths when launching it.

If the user supplies `codex_cli`, `claude_cli`, `grok_cli` or `agy_cli`, map the selected provider's executable path to `--cli`. A host app can have a newer working binary than the CLI on PATH; verify the path and version without silently changing global installation or configuration.

Grok is an opt-in third reviewer, never a host or builder. Honor `reviewer=grok` or `inspector=grok` by passing `--provider grok` to that `review` or `inspect` call; otherwise follow the host table. Grok runs outside the approved vendors for city work: use it only on personal repositories and personal data, and refuse it for a city repository. Grok reviews read-only, without MCP servers, web search, subagents, memory or Claude/Cursor compatibility sources. The runner refuses a repo Grok trusts, because its own rules, skills and hooks would load; use claude or codex there.

Antigravity (`agy`) is also supported as a personal-only host (`--host antigravity`, calling `claude`, `codex`, or `grok`) and as an opt-in reviewer or inspector (`reviewer=antigravity` or `inspector=antigravity`, passing `--provider antigravity` to `review` or `inspect`). Antigravity runs Google models outside the city's approved vendors: use it only on personal repositories and personal data, and refuse it for a city repository. Delegated `build` via `agy` is refused; build in the host Antigravity session or delegate builds to `claude` or `codex`.

## Tunables

Use the user's explicit limits, then installed preferences, then the fallback values below. Track plan reviews, fix attempts and inspections separately. A project's repair limit applies across agents and workarounds. At that limit stop and ask for direction before further repairs.

| Argument | Fallback | Meaning |
|---|---|---|
| `PLAN_FILE` / `plan` | `PLAN.md` | Plan path used throughout, including the build handoff |
| `LOG_FILE` / `log` | `PLAN-REVIEW-LOG.md` | Append-only transcript |
| `rounds` / `MAX_ROUNDS` | `2` | Maximum completed plan-review rounds |
| `builder` | host | Provider implementing the plan |
| `research` | proportionate to task | `none`, `web`, or explicit opt-in `deep` |
| `mode` | `full` | `full` includes recon/interview; `review` starts from an existing plan |
| `inspect` | `on` | `off` only when the user explicitly opts out; record it |
| `MAX_FIX_ROUNDS` | `2` | Maximum build-fix attempts across all writers |
| `MAX_INSPECTION_ROUNDS` | `2` | Initial inspection plus one after fixes |

Echo roles, paths, round limits, requested models and inspection opt-out before starting. Preserve existing authorization: a request to plan does not authorize building; a request to plan and implement does. Do authorized preparation before seeking any remaining sign-off.

## Phase 0 — Recon

For existing projects, inspect relevant code, dependencies, callers and writers of shared state. Read existing `CONTEXT.md` / `CONTEXT-MAP.md` and relevant ADRs. For greenfield work, research prior art, a reasonable stack and concrete failure modes when useful. Respect an explicit research depth. Deep multi-agent research requires explicit opt-in and an available tool; otherwise use supported targeted research, and report the limitation. Do not require a proprietary Workflow tool or hard-code a research-agent model.

Discover relevant skills through the host's available catalog and the other provider's documented skill locations when accessible. Record only relevant proposed dependencies. Do not assume host MCP, browser, credentials or skills transfer to the other CLI. Verify required build capabilities before relying on them.

Present one assumptions ledger with source paths or research links. Ask for corrections to material uncertainties as a batch. Resolve routine reversible choices yourself when the user has authorized the work; silence is not approval of an action requiring approval.

## Phase 1 — Settle requirements

Maintain a short visible decision map. Ask only about unresolved decisions that change the outcome. For each consequential question, give the recommendation, why it matters, and the cost of guessing wrong. Batch independent questions; ask dependent ones sequentially. If the code can answer, inspect it instead. Offer “accept all remaining recommendations” when a long decision list would slow the user down.

Respect existing glossary definitions; resolve ambiguous domain language. Maintain glossary-only context lazily using [CONTEXT-FORMAT.md](CONTEXT-FORMAT.md). Record an ADR only for expensive-to-reverse, non-obvious trade-offs using [ADR-FORMAT.md](ADR-FORMAT.md).

Write the resolved `PLAN_FILE` with:
- Goal and observable acceptance criteria.
- Concrete approach, key decisions, trade-offs and non-goals.
- Confirmed assumptions with sources and remaining risks.
- Relevant toolchain requirements per provider, if any.
- Verification: exact proof command(s), expected results, and manual/visual checks when needed. Prove the change on the real output of the program that produces its input, not only on hand-written samples. When code is replaced, run the old and new code on the same inputs and compare.

Derive proof commands from the repository when possible. Ask only when what counts as success remains unclear. Start the append-only `LOG_FILE` with roles, model requests, scope, authorization and round limits. Keep run diagnostics outside the checkout.

With `mode=review`, load the supplied plan, fill only material gaps with the user as needed, and proceed directly to review; do not restart a requirements interview.

## Phase 2 — Independent plan review

Use the shared runner in `review` mode with the actual `--host`, resolved `--plan` and the resolved `--model` and `--effort`. Read the full result before logging the verdict. Use the adjacent `evidence.json` for the revision, model and timing fields. Log actual host checks separately. First round creates a session. Further rounds use `--resume <previous-successful-result.json>` with the same provider/model/effort and a host-authored `--feedback` file containing dispositions. Never use a guessed session id, `--last`, or a build session as a reviewer.

Each successful response contains a verdict, evidence-backed findings, actual coverage and limitations. Preserve the entire response and runner result path in `LOG_FILE`.

- **APPROVED:** no unresolved material defects. Approval is bound to the exact plan path and SHA256. Present remaining low-priority advice and limitations; zero findings is valid and is not proof of exhaustive correctness.
- **REVISE:** the host arbitrates each finding. Implement warranted plan changes; reject unsupported suggestions with reasons. When a change replaces a behaviour, search the whole plan for the replaced condition and change or mark every passage that still states the old behaviour, acceptance criteria included. Record dispositions and send the revised plan to the same reviewer. Avoid relitigating resolved points without new evidence.
- **BLOCKED / failed process / malformed result:** never count this as approval. Explain the actual missing evidence or operational failure. Do not burn remaining rounds on blind retries or switch providers silently. If the reviewing provider is out of quota, there is no cross-model fallback: wait for the quota to reset, or let the user choose the recorded unreviewed path below.

Stop at `MAX_ROUNDS`. Present unresolved findings and the host's position instead of manufacturing convergence. A changed plan requires another review. Before building, run the approval check on the final plan. If the user explicitly chooses to proceed without independent approval, record that override and use the standalone unreviewed-spec path; never label it approved.

## Phase 3 — Build and inspect

Present the reviewed plan, improvements and remaining limits. If implementation is not already authorized, ask for that final decision. Use the selected builder, defaulting to the host. Read [the build reference](references/build.md).

The host can implement directly with its normal tools. For a different builder, use the shared runner's `build` mode. Keep one writer per task. Carry the resolved plan and the installed preferences' handoff brief into the build. Include the pre-build commit, existing changes, allowed edits, proof command, previous failures and remaining repair budget. Preserve unrelated work.

Run the agreed proof checks, inspect all changed files and review the result through the other provider in a **fresh** `inspect` session. Supply the pre-build commit and builder identity. Reinspection after accepted fixes also uses a fresh session. Log findings and dispositions; rerun affected proof checks after fixes.

If the coordinator takes over coding, it has become a builder. Require a fresh other-provider inspection of its changes; never describe the earlier inspection as covering later edits. If both providers contributed code, record authorship and have each inspect the other's changes; do not claim any model independently reviewed code it authored. If the inspection budget is exhausted, report remaining findings and unreviewed edits explicitly for the user's decision.

Present the final diff, proof results, inspection coverage, unresolved findings, deviations and rounds used. Honor existing commit/push authorization; otherwise leave the concrete diff ready for sign-off. External publication is never implied merely by running the loop.
