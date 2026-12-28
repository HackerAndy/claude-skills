---
name: "ui-design-principles"
description: "Apply these UI/UX design principles whenever designing, wireframing, mocking up, or critiquing a web or mobile app's user interface — for a brand-new (greenfield) design AND for reviewing or reworking an existing app's UI. Use this whenever the user asks to design a screen, wireframe an app, build a mockup, sketch a UI flow, review/critique/audit a UI, redesign a product, or improve usability — even if they don't say \"UI principles\" explicitly. Covers clarity, focused-not-bare design, chunking, clear-at-a-glance screens, wayfinding, context and the ask (wording and laying out each screen from how the user got there and what it needs from them), behind-the-scenes visibility, visual-first design, help icons, workflow maps, consistency, error prevention, reversibility, system status, and sparing the person clicks and repeated work — each grounded in a named psychology law (Hick's, Miller's, Fitts's, Jakob's, etc.), plus a decision checklist and a conflict-resolution order to use when principles compete."
---

# UI Design Principles

A checkable ruleset for designing or evaluating web and mobile software UI.

**Scope:** web-first by default. Mobile keeps the same structure and priorities on a smaller screen; it never gains extra features, and it may need tap instead of hover (see Help icons).

## Core Principles

| # | Principle | Definition |
| --- | --- | --- |
| 1 | Clarity | Every label and concept is understandable at a 5th-grade reading level. No jargon. |
| 2 | Focused, not bare | Show what's needed for the task in front of the user and cut the clutter, but never remove anything they actually need. Over-simplifying is a failure too. |
| 3 | Chunking | Keep the choices on a screen few enough to take in at a glance. If a screen feels crowded, group related items by concept, then simplify. Never count items or force things into a set number of groups; judge by whether the user can scan it easily. Pop-ups, modals, tooltips and form fields aren't part of the screen behind them when judging how crowded it is. |
| 4 | Clear at a glance | Each screen makes its purpose and its most important thing obvious right away, so the user always knows what's going on and never feels confused. Extra detail is available when the user wants it, never pushed at them. No screen is required to open with a summary. |
| 5 | Wayfinding | The user always knows **where they are**, **where they came from**, and **how to get anywhere else, including back**. Use a clear page title, a highlighted current location in navigation, breadcrumbs or an equivalent path, a visible back route, and a one-step way home. Depth is fine as long as the path stays obvious. System flows behind the scenes should match the user's mental map so they can trace forward and back. |
| 6 | Visual-first | Prefer graphical interaction over typing or reading whenever it doesn't cost clarity. Follow the priority order below. |
| 7 | Workflow maps | For longer processes, show a visual map of the steps so users see where they are and what's next. Keep simple tasks simple, and fall back to step by step if the map gets too dense. |
| 8 | Internal consistency | The same component looks and behaves the same way everywhere in the product. Learning one page should transfer to all others. |
| 9 | External consistency | Match patterns users already know from other software (Jakob's Law), unless doing so breaks a higher-priority principle. Don't copy common bad habits just because they're common. |
| 10 | Error prevention | Make mistakes hard to make (e.g. limit inputs to valid choices) instead of relying on error messages afterwards. **Disabled means explained:** when a button, option or field is disabled or greyed out, show why and what unlocks it, such as a short tooltip reading "Add a name first." **Problems come with a way out:** when something does go wrong or needs attention, say what happened, why it matters and what to do about it, with the action right there. |
| 11 | Reversibility | Prefer undo. Make actions undoable wherever possible and always let the user back out. Save "Are you sure?" confirmations for things that truly can't be reversed, like permanently deleting an account, so people don't learn to click through them without reading. |
| 12 | System status | The user always knows the system's current state (loading, saved, error, processing), with an immediate visible response to every action. |
| 13 | Behind-the-scenes visibility | A core rule across the whole platform. The user can see what the system is doing on their behalf and why: background jobs, automations, data kept about them, and what an AI assistant knows or is using. Nothing that affects the user runs invisibly. Show it plainly and on demand (a status area, an activity log, a "why am I seeing this" link) without cluttering the main view, and let users review and control their own data. Scale it to what the app actually does; a simple app with nothing running in the background doesn't need an activity log. |
| 14 | Context and the ask | Design every screen as a step in a journey, not on its own. Before wording or laying it out, write its context card: **came from** (which screen, and the exact label they clicked), **already knows** (what earlier screens showed and what they chose or typed), **the ask** (the one thing this screen needs from them, in a plain sentence), **needs to answer it** (on this screen, remembered from earlier, or outside the app), **missing** (what should be here and isn't) and **next** (what happens after they answer). Then: the heading states the ask and echoes the label that led here; the screen names what they're working on ("Editing order #1042"); what they need to answer sits right beside the ask, as a default or picker when possible; nothing they already gave is asked again (show it back instead); the action says what happens next. Anything the card says is missing gets added. |
| 15 | Spare the person | Take the fewest clicks and interruptions the task allows. Never make someone repeat work, or do setup the software could do itself: fill in a sensible default and let them change it. Suggest a thing once, then leave it optional. |

### Visual-first priority order

Checked top-down for any interaction:

1. Icon or image alone, only if universally recognizable (trash can = delete)
2. Icon or image plus a short label, the default whenever there's any doubt
3. Visual selection instead of typing (sliders, toggles, pickers, image grids) for any known set of options
4. Text input, only for open-ended or precise data (names, amounts, search)
5. Dense text, legal or data, only when required; summarize visually first, with detail on demand

Accessibility text (alt text, ARIA labels) is always present on visual-only elements. This is non-negotiable.

### Help icons

First make a confusing label, field or setting clearer. If it still needs explaining, add a small help icon or tooltip in plain words. It opens on hover on desktop and on tap on mobile. Use it to explain, never to hide information the user needs to finish the task.

## Psychology Foundations

Use these as the reasons behind design choices. None of them sets a number to count against.

| Law | What it says | Backs |
| --- | --- | --- |
| Hick's Law | More choices mean slower decisions | Chunking |
| Miller's Law | People can only hold a few things in mind at once | Chunking, clear at a glance |
| Recognition over recall | Show options; don't make users remember or type from memory | Visual-first |
| Fitts's Law | Bigger, closer targets are faster and easier to hit | Touch target sizing |
| Progressive disclosure | Reveal complexity only as needed | Clear at a glance, focused not bare |
| Feedback visibility | Every action gets an immediate, visible reaction | System status |
| Jakob's Law | Users expect a UI to work like other UIs they already know | External consistency |

## Decision Checklist

Run this for every screen, whenever a UI choice is being made:

- [ ] Can a 5th grader understand every label and concept? If not, simplify the language.
- [ ] Is everything needed for the task here, and is the clutter gone?
- [ ] Could a user take in the choices on this screen at a glance? If not, group related items, then simplify. Don't count.
- [ ] Would a user landing here instantly know what this screen is for and what matters most? Is extra detail available on request rather than pushed at them?
- [ ] Is there a context card for this screen (came from, already knows, the ask, needs to answer it, missing, next)? Has everything it lists as missing been added?
- [ ] Can the screen's ask be said in one plain sentence, and does the heading say it and echo the label that led here?
- [ ] Does the screen name what the user is working on, and is everything they need to answer right beside the ask, not left to memory or another app?
- [ ] Does it avoid asking again for anything they already gave?
- [ ] Could a user say where they are, how they got here, and how to get back or home, without guessing?
- [ ] Is there any point where the path forward or back becomes unclear? If yes, flatten, add path cues, or restructure.
- [ ] Could this be done visually (icon, picker, slider) instead of typing or reading, without hurting clarity?
- [ ] Is anything still confusing after clarifying the label? If yes, does it have a help icon or tooltip that works by hover and by tap?
- [ ] Is this a longer process? If yes, does it have a visual map of the steps that stays readable?
- [ ] Does this component look and behave like its counterparts elsewhere in the product?
- [ ] Could the user make a mistake here? If yes, prevent it in the design rather than with an error message.
- [ ] Is anything disabled or greyed out? If yes, does it say why and what unlocks it?
- [ ] When something goes wrong or needs attention, does the screen say why it matters and what to do, with the action right there?
- [ ] Could the software do any of this for the user, or do it in fewer clicks? Does it stop suggesting once they've said no? If the screen is already busy, is optional help one click away instead of always on show?
- [ ] Can this action be undone? If it uses an "Are you sure?" pop-up, could undo replace it? Keep confirmations only for truly irreversible actions.
- [ ] Does the user always know the current system state (loading, saved, error)?
- [ ] Is anything happening for or about the user that they can't see? If yes, give it a visible, on-demand view, scaled to the app.
- [ ] Can the user find out *why* the system did something, not just *that* it did?
- [ ] Does every visual-only element have accessibility text (alt text, ARIA)?

## Conflict Resolution Order

When principles pull in different directions, resolve from highest to lowest:

1. **Clarity and accessibility**, including Clear at a glance, Wayfinding, Context and the ask, and Behind-the-scenes visibility. The user must understand, access and find their way. This beats everything else.
2. **Focused, not bare**, including Spare the person. Less noise and fewer steps, but nothing needed removed.
   - **When less noise and fewer clicks pull against each other,** judge the screen as it is now, everything already on it included. While it has room, save the click and show the thing. Once it is busy, keep it simple and put optional help (suggestions, explanations, examples) one click away.
   - Soften the cost of that click: say what is behind it ("Show 4 suggestions"), and remember it when the person leaves it open.
   - Never fold away what the person needs to act: the question itself, what is waiting for them, errors, or the main button.
3. **Visual-first.** Prefer graphical when it doesn't cost clarity or focus.
4. **Chunking.** Group and simplify crowded screens.
5. **Consistency.** Match familiar patterns unless that breaks 1 to 4.

Examples: a workflow map too dense to read loses to clarity, so fall back to step by step. An icon that would be ambiguous alone loses to clarity, so add the label.

## How to use this skill

**New (greenfield) design:**
1. Read this whole file before proposing any screen or flow.
2. Sketch the information architecture first: group related items into concepts so each screen can be taken in at a glance, decide each screen's purpose and most important thing (with extra detail available on request), and map how the user will know where they are and get back.
3. Walk each main task from its entry point and write a context card for every screen in order (see Context and the ask). Word each screen from its card: the heading states the ask and echoes the label that led there. Lay it out from its card: the ask and what's needed to answer it go together and first. Add whatever the card shows is missing.
4. For each screen or interaction, run the Visual-first priority order before defaulting to a text field or button list.
5. For longer processes, give users a visual map of the steps. Keep simple tasks simple.
6. Before presenting the design, run every screen through the Decision Checklist above.

**Reviewing or reworking an existing app:**
1. Read this whole file.
2. Walk the existing UI flow by flow, in the order a user would, writing each screen's context card before judging it, then run the Decision Checklist against each one. A screen that looks fine alone can fail once you know how the user got there. Note every unchecked box as a specific, named issue, not a vague "could be cleaner."
3. Group findings by the principle they break, so fixes can be prioritized together (e.g., all wayfinding gaps, all hidden background activity).
4. When proposing fixes, choose the change that best satisfies the principle, not the smallest one. If a screen or flow is fundamentally off, restructure or rebuild it, and remove the old version rather than keeping both. Small fixes are fine when they truly solve the problem.
5. If two principles conflict on a fix, resolve with the Conflict Resolution Order and say which principle won and why.

## Rules of thumb while working

- Never word or judge a screen without knowing how the user got there. If the path into a screen is unknown, ask or list the likely entry points and design for each.
- Never count items or layers to judge a screen. Ask whether a user could take it in at a glance and always find their way back. A deep drill-down with clear location cues passes; a shallow maze with no way back fails.
- Keep what's needed even if a screen ends up busier.
- Never justify a design choice with an adjective alone ("clean," "modern," "intuitive"). Tie it to a named principle or psychology law above.
- When scope isn't specified, assume web-first; mention mobile only if the app is mobile or cross-platform.
- If a conflict comes up that the Conflict Resolution Order doesn't cover, flag it to the user rather than guessing.