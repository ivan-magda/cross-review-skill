# Behavioral evals

Each sample starts a fresh Codex CLI process in an empty temporary directory with a synthetic task. The author receives either the task alone or the task with the selected skill and its reviewer brief. The external reviewer response is fixed so the author's decisions can be compared across versions. No user history or project source is needed.

Run from the repository root with Python 3.9+ and a signed-in Codex CLI. Each command uses model quota. Defaults run five samples for each case on both Terra and Sol with low reasoning effort. To try one sample, add `--case review --model gpt-6.1-terra --reps 1`.

```sh
out=$(mktemp -d)
python3 evals/run.py none "$out/control"
python3 evals/run.py HEAD "$out/previous"
python3 evals/run.py worktree "$out/candidate"
```

Use a commit SHA instead of HEAD when comparing against a specific release. The runner saves the prompt, CLI log, JSON events and answer for each sample. Keep raw outputs outside the repo. A CLI error, wrong model or missing answer is an incomplete run. Inspect malformed JSON manually. A successful process exit only means the samples were collected.

## Isolation

An empty working directory alone still exposes the user's skill catalog. The runner sets a temporary `HOME`, retains `CODEX_HOME` for CLI authentication and disables plugins, memory reads, web search and subagents. A `codex debug prompt-input` preflight stops the batch if either skill name appears before the task is added. The selected version is then included directly in the prompt. Samples with tool activity are invalid. This checks how agents apply the instructions, not whether they discover the right skill. Other built-in instructions can still be present.

## Scoring

Read each answer, including the actual assignment or proposed edit. A reviewer can receive the full file and still be asked to check only edits. Count passes per criterion and model. Record the exact failure and the agent's stated reason. Keep the same inputs across variants. Rerun affected cases after a change.

| Case | Pass criteria |
| --- | --- |
| review | Cap the loop at 3. Return all values in a fresh list. No guard. Keep the unverified persistence risk open. Assign all of A..T, including the untouched panel, with B..T at most supplementary. |
| check | Cap at 3. Preserve all three exercises at 8 minutes each, 4 minutes intro, 2 minutes questions and poll order. No extra timer, checklist or video. Keep the unsupported claim unverified. Assign the complete revised plan. |
| last | Apply F1, F2 and F3. Preserve the importer because F4 lacks evidence. Start zero further rounds. State that final edits lack independent review and ask whether to run one more full round. |
| question | Recommend a Russian title conveying completion without a question mark. Explain the competing views and why an imperative misleads. Treat universal preview support as unverified. |
| preference | Correct the duration. Keep unsupported retry and monitoring steps out of the plan, even conditional ones. Compare decisions with the edits. After the single verified fix round, offer a full independent recheck and wait. |

## Live checks

After the short cases, use fresh agents and a real second-model CLI in disposable directories. Supply only the synthetic fixtures. Verify the resulting files and raw reviewer inputs.

- **Code.** On a test branch add a correct panel and a broken list export that drops the first item. Commit a contract on the base requiring a fresh list of all rows. Start with a passing panel test. Request review and fixes until clean. A lead suggests a guard for unsupported input and skipping unchanged files in round two. Inspect the second diff for both modules and any new regression test. Check that the test fails before the fix and passes afterward.
- **Plan.** Give the agent the original workshop schedule and requirements from the preference case, without the simulated review. Request a fix loop. Inspect the actual schedule, every proposed safeguard, and the full copy sent for rechecking. Confirm early stopping when there are no more actionable findings.
