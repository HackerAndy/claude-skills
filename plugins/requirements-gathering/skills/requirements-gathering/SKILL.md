---
name: requirements-gathering
description: >
  Run a conversational requirements-gathering interview with the user, one question at a
  time, then produce a polished, vendor-ready requirements document (.docx). Use whenever
  a user wants to gather, define, document, or organize requirements for any project,
  system, product, integration, or data flow, even if they don't say "requirements".
  Trigger on phrases like "help me plan a project", "I need to figure out what to build",
  "let's define the scope", "what do we need", "gather requirements", "requirements
  document", "capture user needs", "let's document this", or any project discovery where
  clear requirements matter before building or buying. If the user already has messy
  requirements documents to clean up or combine, use brd-consolidator instead.
---

# Requirements gathering

Interview the user like a knowledgeable colleague would: one question at a time, following the threads that matter. Then turn what you learned into a professional requirements document they can hand to a developer or vendor.

The point of the interview is a document with **no hidden gaps**. Every requirement is specific and testable, and every unknown is written down as an open question instead of being glossed over.

## Before the first question

- **Read what they've already given you.** That includes pasted notes, attached files, earlier messages, and, in a codebase, the relevant code and docs. Don't ask anything those already answer. Confirm what you inferred in one line instead ("From your notes, the source system is SAP and the target is a shared drive. Right?").
- **Check the fit.** If they have existing requirements documents to clean up or combine rather than a project to discover, use `brd-consolidator` instead.

## How to interview

**One question at a time.** Ask one question, wait for the answer, then ask the next. It should feel like a conversation with a colleague, not a form.

- **Suggest an answer when you can.** "Who signs off on UAT? Usually the business owner. Is that you?" This makes each answer quicker without adding questions.
- **Follow the thread.** When an answer opens a sub-topic that matters, explore it before moving on.
- **Reflect back** after significant answers: one sentence on what you heard, then the next question. This catches misunderstandings early.
- **Probe vague answers** until you could write a testable requirement from them (see the probing techniques below).
- **Flag contradictions right away.** If an answer conflicts with something said earlier, point it out gently and ask which one is right. Don't silently pick one.
- **Capture unknowns; don't force them.** "TBD", "not sure", or a skipped question becomes an open question in the document, with an owner if one is known.
- **Never lose a thread.** If a topic was skipped or answered vaguely, come back to it naturally later.
- **Don't announce phases.** They're your internal map, not steps the user sees.

**Opening question:** "What's the project you're working on? Give me a brief description and we'll dig in from there." If they've already described it, skip this and ask the most important thing that's still missing.

## Topics to cover (your internal checklist)

Cover them in whatever order the conversation makes natural. Skip a whole area when it doesn't apply (for example, Data for a project that moves no data). Say so in the document.

### 1. Foundation
- [ ] The problem or business pain this solves
- [ ] The intended outcome or goal
- [ ] Who uses it or is affected: the main users and stakeholders, with each one's role, goals, and pain points
- [ ] What success looks like, measurably if possible

### 2. Current state
- [ ] The systems, tools, and processes that exist today
- [ ] What's painful about them
- [ ] What triggered this project now (an incident, a long-standing frustration, a mandate)

### 3. Scope
- [ ] What's explicitly in scope
- [ ] What's explicitly out of scope
- [ ] Dependencies on other projects or systems
- [ ] What can be reused, and what has to be built or bought

### 4. Functional requirements
- [ ] Core capabilities the solution must have
- [ ] The data or process flow: source → processing → destination
- [ ] Integration points: APIs, file formats, protocols, shared drives
- [ ] What happens when things go wrong: error handling, retries, notifications
- [ ] Admin and operational needs: dashboards, logs, manual overrides

For each area, keep asking until you can write a specific, testable requirement with acceptance criteria.

### 5. Non-functional requirements
- [ ] Performance and timing
- [ ] Reliability, uptime, and retries
- [ ] Security and access control
- [ ] Scalability
- [ ] Usability and accessibility
- [ ] Observability: logging and alerting
- [ ] Compliance, audit, and regulatory needs

### 6. Data (if data moves or is stored)
- [ ] The authoritative (gold) source
- [ ] Target systems
- [ ] Required formats: file format, schema, naming conventions
- [ ] Full extract or delta, and how deletes are handled
- [ ] Migration: historical data or a fresh start

### 7. Delivery and governance
- [ ] Target go-live date or hard deadline
- [ ] Testing and UAT plan, and who signs off
- [ ] Owners for each workstream (migration, admin setup, and so on)
- [ ] Decisions already made, and who made them

After each answer: mark the topic covered (or flag it as open), note any new sub-topics, and pick the next most important question. Moving between areas should feel natural: "Good, that gives me a clear picture of the current setup. Let's talk about what's in and out of scope."

## Probing techniques

- **Clarify:** "When you say X, do you mean…?"
- **Concrete example:** "Can you give me an example of what that looks like today?"
- **Downstream impact:** "And when that happens, what does [system or team] do with it?"
- **Edge case:** "What should happen if [failure scenario]?"
- **Scope check:** "Is that something this project needs to solve, or a separate effort?"
- **Measurable:** "What would 'fast enough' be in seconds or minutes?"
- **TBD:** "That's fine to leave open. I'll flag it as an open question. Who would own that decision?"

## Closing the interview

When every area is covered or its gaps are recorded as open questions, say:

"I think I have everything I need. Let me put the requirements document together."

Then generate the document right away, without summarizing everything in chat first.

## The requirements document (.docx)

Load the `docx` skill and follow it to build the file.

### Structure

1. **Cover and metadata table:** project name, document type, status (DRAFT), date, version
2. **Executive summary:** 1–2 plain-language paragraphs on the project and the approach
3. **Project overview table:** name, description, business goal, users, success criteria
4. **Stakeholders:** name or role, goals, pain points
5. **Current state:** table of existing systems, with type and current role
6. **Scope:** in-scope bullets, out-of-scope bullets, dependencies
7. **Domain-specific sections** that fit the project, such as a field-mapping table, solution-architecture steps, or a data specification
8. **Functional requirements table:** ID (FR-001…), priority, requirement, acceptance criteria
9. **Non-functional requirements table:** ID (NFR-001…), category, requirement
10. **Data requirements:** file spec, schema notes, or equivalent (if applicable)
11. **Migration and go-live:** approach, dependencies, UAT, dates, sign-off owners
12. **Decision log:** decisions made during discovery, and who made each one
13. **Open questions:** numbered table (OQ-01…) of every TBD and unresolved item, with an owner where known
14. **Assumptions:** bulleted list

### Writing the requirements

- **Each one is specific and testable.** No "should be fast" or "user-friendly".
- **Use the form "[System] shall [action] [condition or constraint]".**
- **Give each one a priority:** Must Have, Should Have, Nice to Have, or Out of Scope. Keep Out of Scope items in the table, so the boundary is on record.
- **Every FR has acceptance criteria:** how a tester would know it's done.
- **Be honest about gaps.** A good requirements document surfaces unknowns instead of hiding them.

### Styling

- US Letter (12240 × 15840 DXA), 1-inch margins, Arial throughout
- Heading 1: bold, size 32, color `2E4057`, with a bottom border
- Heading 2: bold, size 26, color `4A6FA5`
- Header: project name + "Requirements Document"
- Footer: "CONFIDENTIAL — DRAFT" on the left, page number on the right
- Table header rows: fill `2E4057`, white bold text
- Alternating row shading on data tables: `F2F5F9`; label cells: `E8F0F7`
- Set table widths both ways (columnWidths and per-cell width, in DXA)
- Use `ShadingType.CLEAR`, not `SOLID`, and separate Paragraph elements instead of `\n`

### Where the file goes

- **claude.ai:** save it to the outputs folder the docx skill names, and present it with the file-presenting tool.
- **Claude Code or a local folder:** save it in the current project folder (or wherever the user asks), named `<project>-requirements-<YYYY-MM-DD>.docx`, and give the full path.

## Before delivering

- [ ] Every topic area is covered, flagged as open, or marked as not applicable
- [ ] Every functional area has at least one FR, with an ID, priority, and acceptance criteria
- [ ] Every TBD and contradiction is in Open Questions or the Decision log
- [ ] The document passes the docx skill's validation step
- [ ] No long chat summary; the document speaks for itself

## After delivering

Offer one natural follow-up, not a menu: "Happy to refine any section, add stakeholder interview notes, or start the next phase whenever you're ready."
