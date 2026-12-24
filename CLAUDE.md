# claude-skills

A public plugin marketplace (`.claude-plugin/marketplace.json`) on GitHub at HackerAndy/claude-skills. Each plugin lives in `plugins/<name>/` and has an entry in the marketplace file.

## Mods

`plugins/<name>/` is the only copy of each plugin (mods and skills alike). Edit it here, never in `~/.claude/dev-mods/` or a copy synced from claude.ai. Every plugin folder is loaded through `CLAUDE_CODE_PLUGIN_DIRS` in `~/.claude/settings.json`, so saved edits reload in running sessions.

- `scripts/session-start.sh` (SessionStart hook) runs `scripts/plugins.py pull` (see Personal instructions and settings), then `load`: adds every `plugins/*` folder to `CLAUDE_CODE_PLUGIN_DIRS`, drops ones that were deleted, warns about older copies of a repo plugin loaded from elsewhere (claude.ai sync, another marketplace), and sets `core.hooksPath` to `.githooks`. It then names any mod still in `dev-mods`.
- `scripts/adopt-mod.sh <mod folder>` brings a new mod in from `~/.claude/dev-mods/`: copies it to `plugins/<name>/`, adds the marketplace entry, loads it, validates and tests it, commits, and moves the dev-mods copy to the Trash.
- `.githooks/pre-commit` (`plugins.py bump-staged`) bumps the patch version of every plugin a commit changes, unless its version was already changed. Bump minor or major by hand for bigger changes.
- `.github/workflows/check.yml` (`plugins.py check <base>`) fails a push or PR when a plugin has a bad `plugin.json`, is missing from the marketplace, or changed without a new version.

After changing a plugin:

1. `claude plugin validate plugins/<name>` and `claude plugin test plugins/<name>`
2. Commit (the version bumps itself)
3. Push to `main`, without asking (see Pushing)

## Personal instructions and settings

`personal/` holds what the owner wants the same on every computer. **It is public: never put a token, a company name or anything private in it.**

- `personal/instructions.md` is the owner's personal instructions; `~/.claude/CLAUDE.md` links to it, so an edit to either is the same edit. Commit and push it like any other change.
- `personal/settings.json` holds the shared part of `~/.claude/settings.json` (hooks, status line, plugins, marketplaces; `{repo}` stands for this folder). `plugins.py load` puts it in at every session start: it wins for what it names and leaves the rest. To change or remove a shared setting, change it here; removing one here doesn't remove it from a computer that has it. Tokens, permissions, the model and other tastes stay on each computer (`check` fails on them).
- **A new computer:** clone this repo, run `python3 scripts/plugins.py setup`, and, if the spec kit is there, write its folder into `~/.claude/sdd-kit.txt`.
- **Keeping in step:** every session start pulls `main` first (`plugins.py pull`; fast-forward only, so local work is never overwritten; silent when offline). So whatever is pushed here runs on every computer without asking.

## Pushing

Always push a finished, committed change to `main`. This repo is public and a push can't be fully taken back, so first:

1. The validation and tests above pass.
2. Run the `scan_secrets` tool from the plugin-authoring skill, and read what the push would send (`git diff origin/main..HEAD`) for keys, internal URLs, and anyone's private data.

If either finds something, don't push: say what it found and ask. Never force push. After the push, check that `.github/workflows/check.yml` passed, and fix it if it didn't.

## backend-viz

`plugins/backend-viz/` (skill, analyzer `skills/backend-viz/scripts/backend_map.py` with its Rust scanner `rust_scan.py`, dashboard template, tracer templates in `templates/trace/` and `templates/trace-rust/`, PostToolUse drift hook, CLI in `bin/backend-viz`, demos in `examples/`) and its mod `plugins/backend-viz-live/` (the "Backend map" pane, which reads the `.backend-viz/report.json` the analyzer writes). This repo is their one source; projects install the plugins, they don't copy them. Both are loaded from here through `CLAUDE_CODE_PLUGIN_DIRS`.

Test changes on the demos (from `plugins/backend-viz/`):

- `bin/backend-viz --root examples/fastapi-demo` (expect 1 undocumented endpoint, 2 untraced functions)
- `bin/backend-viz --root examples/axum-demo` (same expectations); the Rust tracer: `cargo test --all-features` in a scratch workspace holding `templates/trace-rust/*`, and `cargo build` + curl in `examples/axum-demo` then `--traces 3` (copy template changes into its `crates/` first)
- hook: `echo '{"cwd":"<demo>","tool_input":{"file_path":"<demo>/app/routers/orders.py"}}' | python3 skills/backend-viz/scripts/backend_map.py --hook` (exit 2 + feedback)
- mod: `claude plugin validate ../backend-viz-live && claude plugin test ../backend-viz-live`
- dashboard: open `examples/fastapi-demo/.backend-viz/dashboard.html` in light and dark; no console errors

Design rules:

- Opt-in per project: nothing happens unless a `design/` folder exists (found by walking up from the edited file, so monorepos work).
- The analyzer has no dependencies but PyYAML; the dashboard is one self-contained HTML file.
- The tracer (`templates/trace/`) is copied into each project by `--init-tracing` because it is imported by app code; keep it dependency-free. The Rust tracer (`templates/trace-rust/`) is copied the same way into `crates/`: its runtime crate has no dependencies (axum only behind its `axum` feature); the macro crate needs `syn`/`quote`.
- Never log secrets: vault modules and secret-looking args are redacted.

## statusline

`statusline/statusline.sh` (folder · branch · model · the user's own skills used this session, read from the transcript; built-ins and Anthropic-official plugins are left out) is the status line `~/.claude/settings.json` runs (`statusLine.command` points here, so edits apply at once). Not a plugin: plugins can't set the status line.
