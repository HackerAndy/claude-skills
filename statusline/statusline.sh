#!/bin/bash
# Status line: folder · branch · model · skills used this session.
# Claude Code pipes session JSON on stdin.
# "Skills used" counts only the user's own skills: plugins loaded from
# CLAUDE_CODE_PLUGIN_DIRS, ~/.claude/skills (and the project's .claude/skills),
# and plugins installed from non-Anthropic marketplaces. Built-ins and
# claude-plugins-official / anthropic-skills are left out.
input=$(cat)
IFS=$'\t' read -r dir model skills < <(echo "$input" | python3 -c '
import json, os, re, sys
d = json.load(sys.stdin)
cwd = d["workspace"]["current_dir"]
home = os.path.expanduser("~")

mine_plugins, mine_bare = set(), set()
try:
    env = json.load(open(f"{home}/.claude/settings.json")).get("env", {})
    for p in env.get("CLAUDE_CODE_PLUGIN_DIRS", "").split(":"):
        try: mine_plugins.add(json.load(open(f"{p}/.claude-plugin/plugin.json"))["name"])
        except Exception: pass
except Exception: pass
try:
    inst = json.load(open(f"{home}/.claude/plugins/installed_plugins.json"))
    for key in inst.get("plugins", inst):
        name, _, market = key.partition("@")
        if market not in ("claude-plugins-official", "anthropic-skills"):
            mine_plugins.add(name)
except Exception: pass
for sd in (f"{home}/.claude/skills", f"{cwd}/.claude/skills"):
    if os.path.isdir(sd): mine_bare.update(os.listdir(sd))

counts = {}
try:
    text = open(d.get("transcript_path") or "", errors="ignore").read()
    used = re.findall(r"\"name\":\"Skill\",\"input\":\{\"skill\":\"([^\"]+)\"", text)
    # Only a real typed slash command, not one quoted inside other text
    used += re.findall(r"[{,]\"(?:content|text)\":\"<command-name>/([^<\s]+)</command-name>", text)
    for s in used:
        plugin, _, skill = s.partition(":")
        if (skill and plugin in mine_plugins) or (not skill and s in mine_bare):
            label = plugin if skill in ("", plugin) else s
            counts[label] = counts.get(label, 0) + 1
except Exception: pass
skills = ", ".join(k + (f" ×{n}" if n > 1 else "") for k, n in counts.items())
print(cwd, d["model"]["display_name"], skills or "-", sep="\t")
')
branch=$(git -C "$dir" --no-optional-locks branch --show-current 2>/dev/null)

sep=$'\e[2m · \e[0m'
line=$'\e[1m'"${dir##*/}"$'\e[0m'
[ -n "$branch" ] && line+="${sep}"$'\e[38;5;75m'"${branch}"$'\e[0m'
line+="${sep}"$'\e[38;5;177m'"${model}"$'\e[0m'
[ "$skills" != "-" ] && line+="${sep}"$'\e[38;5;114m'"skills: ${skills}"$'\e[0m'
printf '%s' "$line"
