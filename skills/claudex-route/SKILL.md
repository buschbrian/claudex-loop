---
name: claudex-route
description: "Recommend a model and a scoped handoff for a task in Claude Code, Codex, or Antigravity. Use for model selection, a second opinion, a paste-ready handoff to a fresh session, or one delegated task. Launch only on request."
---

# Claudex Route

Choose a useful next step for the task: keep it with the current agent, obtain a second opinion, investigate a blocker, or delegate a bounded piece of work. Give a brief recommendation before any requested execution. Recommendations and briefs are self-contained. A single handoff can use the shared runner without starting a full development loop.

## Understand the job

Use the current conversation and just enough relevant project context to identify the host, current model when known, desired outcome, and constraints. Consider ambiguity, code dependencies, verification difficulty, context size, and cost or speed preferences. A short prompt can describe a difficult task. Preserve explicit model and provider choices; do not silently replace them with your preferred pairing.

Treat a request for advice as recommendation-only. A request to route and perform work authorizes the scoped handoff within the user's existing permissions. The skill invocation by itself does not authorize implementation. Ask a question only when a missing fact materially changes the recommendation or authorized work; otherwise state your assumption.

## Choose the role before the model

| Situation | Useful next step |
|---|---|
| Straightforward task, sufficient context, no reason to delegate | Stay with the current agent; avoid handoff overhead |
| A consequential or ambiguous plan is ready | Ask another provider to challenge requirements, assumptions, and acceptance criteria before building |
| An implementation is ready | Ask another provider to inspect relevant changes against requirements, including test validity |
| A blocker needs another perspective | Share the reproduction and failed approaches within the remaining repair budget. At the project limit, stop and ask for direction. |
| A separable task has clear inputs and acceptance checks | Delegate that piece to a suitable smaller model and inspect its result |
| The user wants repeated planning, revision, building, and independent inspection | Recommend Claudex Loop; load that separate skill only if the user requests that workflow |

The current agent retains the requirements, checks the evidence and coordinates the work.

## Select a practical candidate

1. Preserve the host model. Honor explicit selections within data and provider restrictions. Grok and Antigravity are personal-only. Exclude City repositories, City data and mixed vault material from both. Use Antigravity for implementation only in its own interactive host. Grok can review or inspect only.
2. Read installed `claudex-prefs` and follow its global difficulty ladder. Without preferences, choose among verified options by scope, failure cost and difficulty of verification. Prefer a bounded assignment for mechanical work and independent scrutiny for consequential decisions.
3. Resolve the delegated model and supported effort explicitly. Fable requires explicit selection and established access. Never spawn Fable subagents. Failed calls never authorize substitution. Same-provider feedback cannot certify cross-provider approval.

Use local model listings and CLI status/help when accessible without launching a model task. Distinguish listed, authenticated, and proven runnable: none alone establishes the others. If access or the active model is unknown, make the recommendation conditional and explain what needs checking. Do not launch paid comparison calls just to choose a model.

For price-sensitive choices or comparative claims, consult current official [OpenAI model information](https://developers.openai.com/api/docs/models) and [Anthropic model information](https://platform.claude.com/docs/en/models/overview). Check [Codex usage guidance](https://learn.chatgpt.com/docs/pricing) when using subscription allowances. API token prices are different from subscription usage; task costs also include context transfer, reasoning, retries, and host verification. If sources cannot be checked, omit numeric claims and label the cost assumption.

## Return a short routing brief

Normally use fewer than 200 words:

- **Recommendation:** stay here or use a named provider/model for a specific role.
- **Why:** one or two reasons tied to this task, plus a material uncertainty if present.
- **Handoff:** the bounded assignment, relevant context/files, expected result, permitted actions, and how to check success. If staying here, give the immediate next step instead.

Offer at most one alternative when it helps a real tradeoff. Do not interview the user, generate a catalog of models, or start a plan-review loop. Do not claim to have changed the current session's model; a child CLI invocation is a separate session.

## Prepare a handoff

For a paste prompt or a handoff to another session without execution, return the brief and stop. Write a file only when requested, using the project's handoff location and data policy. Never include secrets or private source material that the destination cannot receive.

Use the installed `claudex-prefs` handoff brief when available. Otherwise include the goal and acceptance checks, repository and baseline, existing work, permitted actions, decisions, evidence, failed attempts, proof command and expected result. Always give the next action, remaining repair budget and requested output. Separate evidence already verified from checks the recipient must rerun. The receiving session should verify the revision and working tree before editing.

## Execute one handoff when requested

When Grok or Antigravity participates in any role, use the [shared runner](../claudex-loop/references/runtime.md#personal-data-gate) for a single supported turn. Verify the project and all inputs before passing `--data-scope personal`. If the runner is unavailable, refuses the scope or cannot express the task, stop at a safe brief. Never retry via a direct CLI.

For a Claude and Codex handoff, use the selected provider's CLI from the correct project directory, explicitly selecting the recommended or requested model and supported effort for that call. Check the actual binary's version and help; consult the relevant official [Codex non-interactive guide](https://learn.chatgpt.com/docs/non-interactive-mode) or [Claude programmatic guide](https://code.claude.com/docs/en/headless) if needed. Avoid changing global defaults, installing software, or switching models silently to make a call succeed.

Send the same brief through stdin or a safely handled file. Never interpolate arbitrary prompts into shell commands. For inspection include the comparison baseline and committed, staged, unstaged and untracked changes. Use one writer per task.

For review or diagnosis, use supported read-only project tools and restrict external write-capable tools too; a prompt saying "read-only" is not enforcement. If those restrictions cannot be established, return the prepared handoff and explain the limitation. For authorized edits, use scoped write permissions and preserve existing user changes; use an isolated worktree when concurrent edits would conflict. Never bypass permissions. The host pauses edits to the delegate's files while it works.

Use a fresh session for the one-off handoff, a bounded timeout, and separate stdout/stderr artifacts in a unique temporary directory outside the project. Keep the user informed during long calls. Read the completed result and exit status; an empty response, timeout, or permission failure is not success. Stop and report a failed handoff rather than automatically retrying, escalating to a larger model, or starting another round. If a timed-out process may still run, resolve its status before restarting work on the same files.

Assess findings against evidence, inspect any edits, and run appropriate checks within existing authorization. Report the outcome, checks actually run, and remaining uncertainty. Distinguish the model requested from the model observed; do not invent an observed identity. If a correction is outside the requested work, recommend it without expanding scope. Finish after this handoff and host verification; further delegation follows the user's request.
