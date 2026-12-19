# Rubric (first-time user: no prior knowledge of the app, full knowledge of the flow so far)

## Context & the ask
Judge from the step's context card (came from, already knows, the ask, needs, missing, next).
- The screen's one ask can be said in a plain sentence, and the heading or first line says it.
- It names what the user is working on (which order, which person, which file), carried over from the screen before.
- It echoes the label that led here, so the user knows they landed where they meant to.
- Everything needed to answer is on this screen, or offered as a default or picker. Deduct when the user must remember it from an earlier screen or leave the app to find it.
- It doesn't re-ask for anything they already gave; it shows it back instead.
- It says what happens after they answer (what the button does, what comes next, whether it can be undone).
- Layout puts the ask and what's needed to answer it together and first; reference info sits beside it, not above it.

## Wording clarity
- Plain, task-oriented verbs ("Create report"), not internal jargon, unexplained acronyms, or generic text ("Submit", "Click here", "OK").
- A heading states the page's purpose; a newcomer understands it in 5 seconds.
- Instructional copy at grade <= 8 (Flesch-Kincaid heuristic).
- Buttons say what will happen; destructive actions name what is destroyed.
- Same thing, same name everywhere.
- Deduct: icon-only controls without names, placeholder used as label.

## Screen complexity
- One clear primary action; <= ~7 competing choices per group.
- <=15 visible interactive elements is comfortable; >30 is heavy.
- Dense tables/forms chunked with headings, defaults, inline help.
- Deduct: walls of text, many equal-weight buttons, essential actions hidden.

## Next-step obviousness
- Primary action visually dominant, above the fold.
- Empty states say what to do first.
- Required fields marked; multi-step tasks show progress.

## Flow coherence
- Steps/clicks to goal vs. a reasonable minimum.
- Information scent: the next page's heading matches the label that led there (`weak-scent` flag).
- No dead ends; back/cancel always possible; context (title, breadcrumbs) persists.
- Deduct: surprise navigation, lost data, unexplained redirects.

## Feedback & errors
- Actions confirm visibly; loading states exist.
- Errors say what happened and how to fix it, beside the field.

## Accessibility basics
- Inputs labelled; icon buttons and images named; heading order sane; contrast judged from screenshot (low confidence).

## Severity
Blocker: newcomer cannot finish the goal. Major: likely hesitation or error. Minor: polish.
