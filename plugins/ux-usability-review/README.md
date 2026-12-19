# ux-usability-review

A Claude skill that reviews a web page or user flow as a first-time user who knows nothing about the app except what the flow has shown them so far. It judges each screen as a step in that trip: how did I get here, what is this screen asking me, do I have what I need to answer, what's missing, and what happens next?

## Install

```
/plugin install ux-usability-review --marketplace HackerAndy/claude-skills
```

## Use

Ask Claude for a "UX review" of your app. It finds the app URL, signs in once through a browser window if the app needs it, and drafts test flows from your routes, navigation and docs. You can accept them or record a task yourself by clicking through it. Claude then runs each flow, captures text and screenshots at every step, and writes `ux-audit-out/report.md`.

## What you get

A context card for every screen (came from, already knows, the ask, what's needed, what's missing, what's next) and a "Missing on this screen" list. Scores from 0 to 100, each with a confidence rating, for context and the ask, wording clarity, screen complexity, next-step obviousness, flow coherence, feedback and accessibility. Every finding cites the step, quotes the exact on-screen text and suggests a concrete rewrite. Anything that wasn't captured is listed as not assessed. Findings that need a picture rather than new wording (walls of text, dense rule tables, a concept explained in a paragraph) are marked for the `info-design` skill, and the flow is re-scored after the redesign.

## Setup

Requires Node. Playwright installs itself on first run, and it falls back to an installed Edge if the Chromium download is blocked. Flows live in `ux-flows/`; saved logins in `.ux-auth/` stay out of git.

See `skills/ux-usability-review/SKILL.md` for the full workflow and `skills/ux-usability-review/scripts/README.md` for the command-line options.
