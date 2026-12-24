#!/usr/bin/env python3
"""Keep this repo's plugins loaded, listed and versioned.

  plugins.py load          Point CLAUDE_CODE_PLUGIN_DIRS in ~/.claude/settings.json at every
                           plugin in plugins/ (drops repo entries whose folder is gone) and warn
                           about older copies of the same plugin loaded from elsewhere.
                           Also puts the shared settings (personal/settings.json) into that file.
  plugins.py pull          Bring this clone up to date with GitHub. Quiet when offline; never
                           overwrites local work, and says so when it can't update.
  plugins.py setup         Once per computer: link ~/.claude/CLAUDE.md to personal/instructions.md,
                           then load.
  plugins.py bump-staged   Pre-commit: for each plugin with staged changes whose version still
                           matches HEAD, bump the patch version and stage plugin.json.
  plugins.py check [BASE]  CI: every plugin has a valid plugin.json and a marketplace entry, and
                           every plugin changed since BASE has a new version. The shared settings
                           hold only what is safe to publish.
"""
import json, os, subprocess, sys
from glob import glob
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent
PLUGINS = REPO / "plugins"
MARKET = REPO / ".claude-plugin" / "marketplace.json"
HOME = Path.home() / ".claude"
PULL_SECONDS = 8
INSTRUCTIONS = REPO / "personal" / "instructions.md"
SHARED = REPO / "personal" / "settings.json"
# This repo is public: anything else (env holds tokens, permissions, model) stays on each computer.
SHAREABLE = {"hooks", "statusLine", "enabledPlugins", "extraKnownMarketplaces"}


def git(*args, check=True):
    r = subprocess.run(["git", "-C", str(REPO), *args], capture_output=True, text=True)
    if check and r.returncode:
        sys.exit(r.stderr.strip())
    return r.stdout if r.returncode == 0 else None


def repo_plugins():
    return sorted(p.parent.parent for p in PLUGINS.glob("*/.claude-plugin/plugin.json"))


def version_at(rev, name):
    text = git("show", f"{rev}:plugins/{name}/.claude-plugin/plugin.json", check=False)
    return json.loads(text).get("version") if text else None


def bump_patch(v):
    head, _, patch = (v or "0.0.0").rpartition(".")
    return f"{head}.{int(patch) + 1}"


def changed_plugins(*diff_args):
    out = git("diff", "--name-only", *diff_args, "--", "plugins/") or ""
    return sorted({line.split("/")[1] for line in out.splitlines() if line.count("/") >= 2})


def pull():
    if (git("branch", "--show-current", check=False) or "").strip() != "main":
        return
    # Never wait for a password or a slow network: this runs while a session starts.
    env = {**os.environ, "GIT_TERMINAL_PROMPT": "0", "GIT_SSH_COMMAND": "ssh -o BatchMode=yes"}
    try:
        fetched = subprocess.run(["git", "-C", str(REPO), "fetch", "-q", "origin", "main"],
                                 capture_output=True, env=env, timeout=PULL_SECONDS)
    except subprocess.TimeoutExpired:
        return
    if fetched.returncode:
        return
    before = git("rev-parse", "HEAD")
    if git("merge", "-q", "--ff-only", "origin/main", check=False) is None:
        print(f"claude-skills: GitHub has newer changes that clash with work in {REPO}; "
              "commit or merge it there to get them.")
    elif git("rev-parse", "HEAD") != before:
        print("claude-skills: updated to the latest from GitHub.")


def share_settings(conf):
    """Put the shared settings into conf. They win for what they name; the rest is left alone."""
    shared = json.loads(SHARED.read_text().replace("{repo}", str(REPO)))
    for event, groups in shared.get("hooks", {}).items():
        mine = conf.setdefault("hooks", {}).setdefault(event, [])
        have = {h.get("command") for group in mine for h in group["hooks"]}
        mine += [g for g in groups if not all(h["command"] in have for h in g["hooks"])]
    for key in SHAREABLE - {"hooks"}:
        if isinstance(shared.get(key), dict):
            conf.setdefault(key, {}).update(shared[key])


def setup():
    link = HOME / "CLAUDE.md"
    HOME.mkdir(exist_ok=True)
    if link.resolve() != INSTRUCTIONS:
        if link.exists() or link.is_symlink():
            kept = HOME / "CLAUDE.md.before-claude-skills"
            if kept.exists():
                sys.exit(f"{kept} already exists; move it away first.")
            link.rename(kept)
            print(f"claude-skills: kept your old instructions as {kept}")
        link.symlink_to(INSTRUCTIONS)
        print(f"claude-skills: {link} now links to {INSTRUCTIONS}")
    load()


def load():
    settings_path = Path(os.environ.get("CLAUDE_SETTINGS") or HOME / "settings.json")
    before = settings_path.read_text() if settings_path.exists() else "{}"
    conf = json.loads(before)
    share_settings(conf)
    if conf != json.loads(before):
        settings_path.write_text(json.dumps(conf, indent=2, ensure_ascii=False) + "\n")
        print("claude-skills: put the shared settings into settings.json (new sessions).")
    env = conf.setdefault("env", {})
    current = [d for d in env.get("CLAUDE_CODE_PLUGIN_DIRS", "").split(":") if d]
    prefix = str(PLUGINS) + os.sep
    others = [d for d in current if not d.startswith(prefix)]
    wanted = others + [str(p) for p in repo_plugins()]
    if wanted != current:
        added = [d for d in wanted if d not in current]
        removed = [d for d in current if d not in wanted]
        env["CLAUDE_CODE_PLUGIN_DIRS"] = ":".join(wanted)
        env["CLAUDE_CODE_PLUGIN_DIR_WATCH"] = "1"
        settings_path.write_text(json.dumps(conf, indent=2, ensure_ascii=False) + "\n")
        for d in added:
            print(f"claude-skills: now loading {Path(d).name} from the repo (new sessions).")
        for d in removed:
            print(f"claude-skills: stopped loading {Path(d).name} (no longer in the repo).")

    # The same plugin loaded from somewhere else is an older copy that shadows the repo one.
    names = {p.name for p in repo_plugins()}
    installed = json.loads((HOME / "plugins" / "installed_plugins.json").read_text()).get("plugins", {}) \
        if (HOME / "plugins" / "installed_plugins.json").exists() else {}
    dupes = [f"{n} (installed from {key.split('@')[1]})" for key in installed
             if (n := key.split("@")[0]) in names]
    for n in sorted(names):
        if glob(str(HOME / "plugins" / "synced" / "*" / n)) + glob(str(HOME / "plugins" / "synced" / "*" / f"{n}~*")) \
                + glob(str(HOME / "skills" / "synced" / "*" / n)):
            dupes.append(f"{n} (synced from claude.ai)")
    if dupes:
        print("claude-skills: older copies of repo plugins are also loaded; remove them so only the repo copy runs:")
        for d in dupes:
            print(f"  {d}")

    # Make the version-bump hook active in this clone.
    if (git("config", "core.hooksPath", check=False) or "").strip() != ".githooks":
        git("config", "core.hooksPath", ".githooks")


def bump_staged():
    for name in changed_plugins("--cached"):
        manifest = PLUGINS / name / ".claude-plugin" / "plugin.json"
        old = version_at("HEAD", name)
        if not manifest.exists() or old is None:
            continue  # deleted or brand new
        data = json.loads(manifest.read_text())
        if data.get("version") != old:
            continue  # already bumped by hand
        data["version"] = bump_patch(old)
        manifest.write_text(json.dumps(data, indent=2, ensure_ascii=False) + "\n")
        git("add", str(manifest))
        print(f"claude-skills: bumped {name} {old} -> {data['version']}")


def check(base=None):
    errors = []
    market = json.loads(MARKET.read_text())
    listed = {p["name"]: p["source"] for p in market["plugins"]}
    for p in repo_plugins():
        try:
            data = json.loads((p / ".claude-plugin" / "plugin.json").read_text())
        except json.JSONDecodeError as e:
            errors.append(f"{p.name}: plugin.json is not valid JSON ({e})")
            continue
        if data.get("name") != p.name:
            errors.append(f"{p.name}: plugin.json name is {data.get('name')!r}")
        if not data.get("version"):
            errors.append(f"{p.name}: plugin.json has no version")
        if listed.get(p.name) != f"./plugins/{p.name}":
            errors.append(f"{p.name}: missing from .claude-plugin/marketplace.json")
    for name, source in listed.items():
        if not (REPO / source / ".claude-plugin" / "plugin.json").exists():
            errors.append(f"marketplace lists {name} but {source} has no plugin")
    for key in sorted(json.loads(SHARED.read_text()).keys() - SHAREABLE):
        errors.append(f"personal/settings.json: {key} must stay on each computer, this repo is public")
    if base:
        for name in changed_plugins(base, "HEAD"):
            old, new = version_at(base, name), version_at("HEAD", name)
            if old and new and old == new:
                errors.append(f"{name}: changed since {base[:7]} but version is still {old}")
    for e in errors:
        print(f"error: {e}")
    sys.exit(1 if errors else 0)


if __name__ == "__main__":
    cmd, *rest = sys.argv[1:] or ["help"]
    if cmd == "load":
        load()
    elif cmd == "pull":
        pull()
    elif cmd == "setup":
        setup()
    elif cmd == "bump-staged":
        bump_staged()
    elif cmd == "check":
        check(*rest[:1])
    else:
        sys.exit(__doc__)
