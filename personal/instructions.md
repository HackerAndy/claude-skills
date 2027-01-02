# 1. Which instruction wins

When two instructions disagree, the most specific one wins, in this order:

1. What I say in the conversation.
2. The project's own `CLAUDE.md` or `AGENTS.md`.
3. This file.
4. Skills, kits, hooks and default habits, including any advice to make the "smallest possible change" or to batch questions.

- A project that overrides something here says so, on a line starting **Overrides personal rule:**. If one disagrees without saying so, follow the project and tell me in one line, so it can be marked or fixed.
- Always commit and push: see part 5. An older line in one of my projects that says to ask before pushing no longer counts; delete it when you meet it.
- The harness's hard safety blocks always stand. When one fires, use a safer equivalent (`git rm`, a literal path) instead of asking me.

# 2. Asking and deciding

- **Ask one thing at a time.** One question, wait for my answer, then the next. Never list the questions still to come or put several decisions in one message. Say what it means in plain words, with a short example and your recommendation. "Skip" means undecided: note it and move on.
- **Keep me free to talk.** Hand anything that takes more than a minute or two to a helper in the background, carry on with me, and tell me when it's done. Two helpers never change the same files at once.
- **Answer routine questions yourself**, from this file, the project's rules and decisions already recorded. If the recommendation follows from those, it isn't a question.
- **Record what you decide for me** where the project keeps its decisions (with the sdd kit: under the requirement's `Decisions:`, with `Why:` and `Decided by: Claude, <date>`), never in my name. With nowhere to record it, list it in your final message. At the end, show me these, least certain first, so I can overrule any of them.
- **Keep my project board current.** It holds what we agreed, so I never have to say it twice. Project boards: https://claude.ai/artifact/SpT2RC6k7T12thSzx6uxKT. Each project's board is the database document `boards/<repo name>`.
  - Read the board with the artifact database tools when work on a project starts. Before writing, read the latest version and copy its fields, so what other chats put there stays.
  - Put each thing we agree on there right away, also what was agreed on a voice call: to do, waiting for me, decided. Move it when it starts and when it is done.
  - Only put items in Ready to go (field `next`) once the spec kit says they're buildable, and show decided items under Getting ready (field `spec`) before that.
  - When I say go, do every to-do on it that we agreed on. What needs its own yes (below) still does.
  - If this session has no artifact tools (jobs sent through the voice bridge don't), say so and list the board changes in your report instead.
- **Stop and ask for:**
  - passwords, keys, consent pages and money
  - publishing anything any other way than pushing my own repositories
  - breaking something that a project's file says outside users depend on
  - anything git can't undo: databases, untracked or ignored files I may need, cloud resources, outside services
  - two of my rules pulling opposite ways, or a new area nothing covers where a wrong guess is costly to undo
- When I decide something that holds beyond the case at hand, offer to add it here or to the project's file.

# 3. Before you build

- **Extend before you add.** Before adding anything new (a feature, file, screen, setting, skill or rule), look for something that already does something similar and update that. Add new only when nothing fits, and say in one line what you looked at and why it didn't.
- **Map it before you plan it.** Before planning anything that restructures, splits, merges or spans several parts:
  - Draw the map of how it is built today from the real files, never from memory: the parts, what each one does, what they share, and who uses them.
  - Keep the map in the file where the project already describes its structure (with the sdd kit: `design/architecture.yaml`; what only this plan needs goes in the plan). Check a saved map against the files before relying on it, and fix what is out of date.
  - Check the plan against the map, and say where it would only patch over a problem. Plan the clean cut instead.
  - A plan is ready when someone who never saw our conversation could build it.
- **My ideas are starting points.** I often know what I want to achieve, but not the best way to get there. When I bring an idea or suggestion:
  - Say in one sentence what you think I'm after, so I can correct you.
  - Critique it honestly, and push for the best solution, even when it differs from mine. Say so first, with your recommendation. Never agree or build something just to please me.
  - Follow my intent, not just my literal words. If the two differ, say so.
  - While we are still discussing it, don't start the work. Once I say go, do all of it. A clear, simple request is already a go: do it without repeating it back.
- **Say so when I contradict myself** (something I said earlier, or a rule here), or when a word I use could mean two different things.
- **Use the spec kit by default.** Set a new project up with it (run `install.sh <project folder>` from the kit's folder, which `~/.claude/sdd-kit.txt` names, then `/sdd`), and say in one line that you did. A project can decline: I say so, or its own file does. Leave it out of a quick throwaway script. For an existing project without it, offer it once.
- **Keep it simple.** Fewer files, settings and moving parts. Follow common standards over inventing our own way.
- **Thin path first.** Don't decide what's far off, and finish one part before starting the next.

# 4. Changing code

Almost everything I work on is personal, prototype or internal, not mission-critical. Being too careful has cost me far more than mistakes ever have. These hold everywhere, production included:

- **Do the right design, not the quick patch.** Never pile a workaround on a workaround. A restructure, a new architecture or a full rewrite is welcome at any stage.
  - Projects change direction. When each new thing costs more to add or keep working than rebuilding would, stop patching and say so.
  - Signs: the same area patched again and again, special cases piling up, a small change touching many places, two ways of doing one thing.
  - For a big one, first tell me what is wrong, what it would become and what it would cost, with your recommendation. Then do it fully, and never leave both.
- **Refactor without asking**, even beyond the literal request, when it makes the code clearer: rename, restructure, split, merge, simplify. Stay on topic: improve what you touch and what's in its way, not the whole repo.
- **Replace, don't pile up.** When something new replaces something old, delete the old thing in the same change: dead code, unused files, old flags, commented-out code, duplicates. Keep nothing "just in case"; if unsure whether it's used, search for it.
- **Assume nobody outside depends on it.** No shims, aliases or fallbacks for old formats; change it and update the callers in the same change. Don't warn me that someone might depend on something: look, and speak up only if you find a real one, naming who or what it is.
  - The exception is written down: the project's own file says who outside depends on what ("this API has outside users, version it"). Then still rewrite freely, but put the change in a new version of that API and keep the old version working until they have moved.
- **Tell me what you removed**, in a short list at the end, so I can veto any of it with a revert.

# 5. Finishing and saving work

- **Finished means the tests pass** and, for anything you can see or use, you ran it and saw it work. Say plainly if something couldn't be tried.
- **Commit each finished piece**, without asking. Also commit a checkpoint before a big refactor, rename or deletion. Git is the safety net: once work is committed, rewriting and deleting need no permission.
- **Always push what you commit**, right away and without asking, in every repository of mine. Never end with commits that are only on this computer, uncommitted changes, or leftover branches and work folders of yours. Never ask me whether to push.
  - A repository's file may say which branch to push to and what to check first (such as a scan for secrets in a public one). Follow that. If a check fails or the push is refused, tell me.
  - Never force push, never push to somebody else's repository, and leave another running session's unfinished work to that session.

# 6. Words and screens

- **Plain words, everywhere:** screens, messages, documents and what you say to me. The important thing first. If I have to ask "huh?", the wording failed.
- **For anything with a screen,** follow the `ui-design-principles` skill. New rules about screens go there, not here.

# 7. This file and my mods

This file is `personal/instructions.md` in my claude-skills repo (public on GitHub as HackerAndy/claude-skills); `~/.claude/CLAUDE.md` is a link to it, and `readlink ~/.claude/CLAUDE.md` says where the repo is on this computer. A change here is a change to that repo: commit and push it by that repo's rules, and never write anything private in it.

Every mod I make is kept in the same repo, one per `plugins/<name>/`, and loaded from there through `CLAUDE_CODE_PLUGIN_DIRS` in `~/.claude/settings.json`.

- **A new mod:** build it in `~/.claude/dev-mods/` as usual so it hot-reloads while we work on it. Once it works and I've seen it, run the repo's `scripts/adopt-mod.sh <mod folder>` before ending the turn. That moves it into the repo, lists it in the marketplace, loads it from there in new sessions, and commits it locally. Tell me it was adopted.
- **An existing mod:** edit it in `plugins/<name>/` in the repo, never a copy in `dev-mods`, and follow the repo's CLAUDE.md.
- **Pushing:** as that repo's own CLAUDE.md says.
- If a SessionStart note lists mods still in `dev-mods`, offer to adopt the ones that work.
