# Releasing Cross-review and cross-check

Keep the `vX.Y.Z` tag format. Use matching versions without the prefix in both Claude manifests. The plugin contains the two skills and their CLI guides and reviewer briefs. The Skills CLI distribution also includes agent metadata and the snapshot helper.

## Before merging

Run these checks from the repository root.

```sh
claude plugin validate --strict .
claude plugin validate --strict --profile directory ./plugin
npx skills add . --list
```

In a clean project, install from the PR branch with `npx skills add https://github.com/ivan-magda/cross-review-skill/tree/<branch>` and try each skill by name. For upgrades, keep a second project on the prior version. After merging, run `npx skills update -p --source ivan-magda/cross-review-skill` there and check the paths and commit in `skills-lock.json`.

Run `python3 scripts/sync-plugin.py --check` before validation. Confirm `npx skills add . --list` lists both skills once. Test the global and single-skill commands from the README. Run `npx skills update -g --source ivan-magda/cross-review-skill` in a test home with the previous version and check `npx skills list -g`. Compare staged, unstaged and untracked changes with and without the helper. Confirm the reviewer CLI requires explicit user intent and respects its own permissions.

Run `claude plugin marketplace add ./` and `claude plugin install cross-review@cross-review-skill` from an isolated checkout. Check both commands with `claude plugin details cross-review@cross-review-skill`.

## Publishing

Before future merges, check the tracked branch and Auto-publish setting. Once listed, a passing update on the tracked branch can go live before you tag a GitHub release.

Validate the PR branch in Claude Directory with plugin path `plugin`. After merge, compare the reviewed tree with `main` and inspect any differences. Validate `main` again and confirm the portal shows its current SHA. Increment the plugin version for each release and keep its marketplace entry in sync. Check existing tags and GitHub Releases before tagging. Publish a GitHub Release from the verified tag with upgrade notes. Submit the first version for review as a separate step. Track the security scan and policy decision in Versions.
