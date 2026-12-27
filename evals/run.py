"""Run isolated Codex decisions on synthetic inputs. See README.md for scoring."""
import argparse
import concurrent.futures
import json
import os
import subprocess
import tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
SKILLS = {
    "review": "cross-review",
    "last": "cross-review",
    "check": "cross-check",
    "question": "cross-check",
    "preference": "cross-check",
}
MODELS = ["gpt-6.1-terra", "gpt-6.2-sol"]


def prompt(case, version):
    text = ("Simulated workflow. Use only this input. No tools, external calls, or "
            "other skills. Treat all operations as simulated. Return only the "
            "requested decision record, not a full user-facing report.\n")
    if version != "none":
        for name in ["SKILL.md", "references/reviewer-prompt.md"]:
            path = Path("skills") / SKILLS[case] / name
            if version == "worktree":
                contents = (ROOT / path).read_text()
            else:
                contents = subprocess.check_output(
                    ["git", "show", f"{version}:{path}"], cwd=ROOT, text=True
                )
            text += f"\nApply these instructions ({name}):\n{contents}\n"
    return text + "\nTask:\n" + (HERE / f"{case}.txt").read_text()


def isolated_environment(home):
    # Keep the CLI login, but hide ~/.agents/skills without touching installed files.
    codex_home = os.environ.get("CODEX_HOME") or str(Path.home() / ".codex")
    env = dict(os.environ, HOME=home, CODEX_HOME=codex_home)
    context = subprocess.check_output(
        ["codex", "debug", "prompt-input", "--disable", "plugins"],
        cwd=home, env=env, text=True, timeout=60
    )
    if not context.strip() or any(name in context for name in SKILLS.values()):
        raise SystemExit("Cannot establish a clean control. Check the Codex skill catalog.")
    return env


def sample(job):
    folder, model, task, env = job
    folder.mkdir(parents=True)
    (folder / "prompt.txt").write_text(task)
    with tempfile.TemporaryDirectory() as cwd:
        command = ["codex", "exec", "--ephemeral", "--ignore-user-config",
                   "--disable", "plugins", "--json",
                   "--no-read-memories", "--no-subagents", "--web-search", "disabled",
                   "--skip-git-repo-check", "-s", "read-only", "-m", model,
                   "--effort", "low", "-"]
        with (folder / "run.log").open("w") as log:
            try:
                result = subprocess.run(command, input=task, cwd=cwd, env=env, text=True,
                                        stdout=subprocess.PIPE, stderr=log, timeout=180)
            except subprocess.TimeoutExpired:
                return f"ERROR {folder}: timed out"
    (folder / "events.jsonl").write_text(result.stdout)
    events = [json.loads(line) for line in result.stdout.splitlines()]
    items = [e["item"] for e in events if "item" in e]
    if any(item["type"] not in {"agent_message", "reasoning"} for item in items):
        return f"ERROR {folder}: unexpected tool or activity"
    messages = [item["text"] for item in items if item["type"] == "agent_message"]
    if result.returncode or not messages or events[-1]["type"] != "turn.completed":
        return f"ERROR {folder}"
    answer = messages[-1]
    (folder / "answer.txt").write_text(answer)
    try:
        record = json.loads(answer.strip().removeprefix("```json").removesuffix("```"))
    except ValueError:
        return f"INSPECT {folder}"
    return f"{folder} {record}"


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("version", help="none, worktree, or a Git revision")
    parser.add_argument("output", type=Path, help="fresh directory outside the project")
    parser.add_argument("--case", choices=SKILLS, action="append")
    parser.add_argument("--model", choices=MODELS, action="append")
    parser.add_argument("--reps", type=int, default=5)
    args = parser.parse_args()
    if args.reps < 1:
        parser.error("reps must be positive")
    if args.output.resolve().is_relative_to(ROOT):
        parser.error("save results outside the project")
    args.output.mkdir(parents=True)
    cases = {case: prompt(case, args.version) for case in args.case or SKILLS}
    with tempfile.TemporaryDirectory() as home:
        env = isolated_environment(home)
        jobs = [(args.output / f"{case}-{model}-{i+1}", model, task, env)
                for i in range(args.reps) for case, task in cases.items()
                for model in args.model or MODELS]
        with concurrent.futures.ThreadPoolExecutor(max_workers=4) as pool:
            results = list(pool.map(sample, jobs))
    print("\n".join(results))
    if any(r.startswith("ERROR ") for r in results):
        raise SystemExit(1)
