---
name: ux-usability-review
description: Evaluate a web page or user flow for first-time-user usability. Drafts the test flows from the codebase and docs, lets the user record or refine them with clicks, then judges every screen in the context of the journey (where the user came from, what they clicked, what they already entered, what this screen asks of them, what they need to answer it) and scores context, wording clarity, screen complexity, next-step obviousness and flow coherence with confidence ratings, assuming the user knows nothing about the app beyond what the flow has shown them. Use when asked to review UX, usability, copy clarity, onboarding, or whether a page or flow is self-describing.
---

# UX Usability Review

Assume a **first-time user who knows nothing about the app, but knows everything this flow has shown them so far**: the screens they passed, the label they clicked, and what they typed. Judge each screen as one step in that trip, never on its own. Every screen must answer:
*Where am I, and how did I get here? What is this screen asking of me? Do I have what I need to answer? What happens next, and how do I get back?*

**Design rule: the user should type almost nothing.** You (Claude) run every command, draft every file, and use `AskUserQuestion` with choices. The only human actions are: say which app, sign in once in a browser window, and optionally click through a task.

All commands run from the **root of the project being audited**:
`node <skill-dir>/scripts/cli.mjs <login|record|audit> ...` (first run installs the tool automatically and git-ignores `.ux-auth/` and `ux-audit-out/`).

## Step 0: Get the app URL

Use the URL the user gave. Otherwise look for a dev script, README, or docs (`vite.config`, `package.json`, `.env.example`) to find the local URL, start the dev server if it is not running, and confirm with `AskUserQuestion` (choices: the detected URL / a deployed URL). Do not make the user type what you can detect.

## Step 1: Sign in once, if the app needs it

Detect auth (MSAL/Entra, login routes, guards). If present, run `cli.mjs login <url>`. A browser opens; tell the user: "Sign in, wait for the app to load, then close the window." The session (including sessionStorage tokens) is saved locally and reused by recording and auditing. Tokens expire; if an audit reports `auth-expired`, re-run login.

## Step 2: Draft flows from the codebase and docs

If `ux-flows/` has no flows (or the user asked for new ones), **you write the first draft**; do not ask the user to author JSON.

1. Gather: route definitions (router config, pages folder), navigation/menu components, page titles and headings, role/permission gating, README and `docs/` (user guides, onboarding, personas).
2. Pick the 3-6 most important first-time tasks (what a new user came to do), e.g. "find something", "create something", "complete a pending task". Include the signed-out landing page if it exists.
3. For each, write `ux-flows/<task>.flow.json`:
   ```json
   { "name": "...", "baseUrl": "<url>", "goal": "<one sentence, from the user's view>",
     "auth": ".ux-auth/<host>.json or null", "steps": [
       { "name": "Landing", "goto": "/" },
       { "name": "Open Registry", "click": "a:text-is(\"Registry\")" },
       { "name": "Enter name", "fill": { "selector": "input[name=\"title\"]", "value": "Test" }, "snapshot": false } ] }
   ```
   Step actions: `goto`, `click`, `fill`, `press` ({selector,key}); `"snapshot": false` skips scoring for plumbing steps. Prefer visible-text selectors (`a:text-is("X")`, `button:text-is("X")`) or `[data-testid]`/`#id`; use `>> nth=N` for duplicates. Use only fixed, safe test values; never real data, never destructive actions (delete/submit-for-real) unless the user says so.
4. Show a one-line-per-flow summary, then `AskUserQuestion` with choices: "Run these now (Recommended)", "I'll record one myself", "Drop some flows".

## Step 3: Let the user record or correct a flow (clicks only)

When the user wants to do it themselves, or a drafted flow fails (`step-failed`), run
`cli.mjs record <url> --name <task> --goal "<goal>"`. A browser opens with a red REC badge; the user clicks through the task like a newcomer and **closes the window**. Clicks, typed text and Enter are saved as steps (passwords are masked as `<password>`, so rely on saved login). The result replaces/creates `ux-flows/<task>.flow.json`. Re-run audit to confirm.

## Step 4: Capture evidence

`cli.mjs audit` runs every flow in `ux-flows/` (or pass files; `--min-score N` makes it fail below N). For each flow it writes `ux-audit-out/<flow>/`: `evidence.json` (text, headings, controls), `heuristics.json` (metrics and flags), and one screenshot per step. A `step-failed` blocker usually means the drafted selector is wrong: fix the flow or re-record that task; do not score a flow that did not complete.

## Step 5: Judge and report

1. **Write a context card for every scored step before scoring it.** Each result in `heuristics.json` has a `journey` block: `goal`, `stepsSoFar`, `fromUrl`, `via` (the visible label clicked to get here), `previousHeading` and `entered` (fields and values typed so far). Use it, the screenshot and the previous screenshot to fill in:
   - **Came from:** the previous screen and the exact label that brought them here.
   - **Already knows:** what earlier screens showed them and what they chose or typed.
   - **The ask:** the one thing this screen wants from them, in a plain sentence. If you can't say it in one sentence, that is a finding.
   - **Needs to answer it:** the information required, and whether it is on this screen, was on an earlier screen (they must remember it), or lives outside the app (they must go find it).
   - **Missing:** what should be here and isn't. Examples: which record they're acting on, a hint for a field, the label they clicked, the reason a choice matters, what happens after they submit. Also flag what is here but shouldn't be: a question they already answered.
   - **Next:** what happens after they answer, and whether the screen says so.
   The card drives the scoring, the suggested rewording and layout fixes: wording should echo what they clicked and name what they're working on; layout should put the ask and what's needed to answer it together, first.
2. Read each `heuristics.json`, open every screenshot, and score with `references/rubric.md`. Heuristics are inputs, not verdicts; override them when the screenshot says otherwise and say so.
3. Score each dimension 0-100 with **confidence** 0.0-1.0: >=0.8 only when backed by captured text/screenshot AND a heuristic signal; 0.5-0.79 for visual/subjective judgment; <0.5 when state was not seen (auth, empty data, hover-only UI, error states).
4. Never score what was not captured; list it under "Not assessed".
5. Every finding cites the step, quotes the exact on-screen text, and gives a concrete rewrite or fix.
6. Overall = weighted mean (context & ask 20, wording 20, complexity 15, next-step 15, flow 15, feedback 10, a11y 5); overall confidence is capped by the weakest heavily-weighted dimension.
7. Compare flow length to the minimum reasonable steps to the goal. The `weak-scent` flag marks a page whose heading and title don't echo the label clicked to reach it; confirm it on the screenshot.
8. Save `ux-audit-out/report.md`:

```
# UX Usability Report: <app / flow>
Overall: <score>/100 (confidence <x>)
| Dimension | Score | Confidence | Top issue |
Per step:
  Step N <url>
  Context: came from <screen> via "<label>" · already knows <...> · asked to <the ask> · needs <...> (here / earlier / outside the app)
  Missing on this screen: <...>
  Findings: [severity] "<quoted text>" - why a newcomer is confused, given how they got here - suggested rewrite or layout change
Flow findings: dead ends, unclear next action, backtracking, steps vs. minimum
Strengths
Not assessed: ...
Top 5 fixes ranked by impact/effort
```

Finish with `AskUserQuestion`: "Fix the top issues now" / "Re-run after changes" / "Done".

## Step 6: Hand visual fixes to info-design

Some findings are not fixed by rewording; the screen needs a picture instead of text. Mark these in the report with `→ info-design` and, when the user chooses to fix, use the `info-design` skill for them:
- a wall of text or a help paragraph explaining how something works ("the lowest priority number wins")
- a dense table whose rows repeat the same words, or a list of rules, permissions or settings
- equal-weight number boxes where one of them is the real problem
- a screen whose ask can't be said in one sentence because the information has no visible structure

After the redesign, re-run the audit on the same flow and report the before and after scores side by side.

## Typical prompts that should trigger this skill
"UX review this app", "is this page clear to a first-time user?", "audit the onboarding flow", "check the wording on the registry page".
