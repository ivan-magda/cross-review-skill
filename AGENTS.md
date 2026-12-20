# Cross-review and cross-check

Edit the source files in `skills/` and regenerate with `python3 scripts/sync-plugin.py`. Verify with `python3 scripts/sync-plugin.py --check`. Preserve both snapshot methods and the provider permission checks.

Keep the plugin manifest and icon in `plugin/.claude-plugin/` and the marketplace catalog at the repository root. Keep repository instructions and developer tools outside the plugin.

## Release checks

See [RELEASING.md](RELEASING.md) for installation checks, versioning and the Claude Directory path.
