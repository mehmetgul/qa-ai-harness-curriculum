# Portal Build — QA AI Harness Bootcamp

Goal: a state-of-the-art, interactive student web portal. Local profile (localStorage),
React + Vite + Tailwind, static-deployable. Students log in, see progress, know what to
read / solve / write, and work through the curriculum interactively.

## Plan

- [x] 1. Scaffold `portal/` — Vite + React + Tailwind, deps, config
- [x] 2. Curriculum parser (`scripts/build-curriculum.mjs`) — 9 phases → JSON (321 tasks)
- [x] 3. Validate parser output against real content
- [x] 4. Progress store (zustand + localStorage persist) — profile, completion, XP, streak
- [x] 5. Onboarding / login screen (name + avatar + pace, local profile)
- [x] 6. Dashboard — overall ring, level/XP, streak heatmap, continue, up-next, phase grid
- [x] 7. Phase view — module list w/ progress, capstone, ready-for-next-phase checklist
- [x] 8. Module view — rendered markdown, copyable code, task rail
- [x] 9. Interactivity — mark read/solve/write done, per-task notes
- [x] 10. Settings — export/import progress, reset, theme, profile edit
- [x] 11. Polish — animations, responsive, dark/light mode
- [x] 12. Build + verify (headless browser smoke test, 0 errors) + READMEs

## Status: DONE — dev server running on http://localhost:5180
Verified: build passes, smoke test drives onboarding→dashboard→phase→module→settings
with 0 console errors; task-toggle updates progress. Screenshots reviewed.

## Added after review (round 2)
- [x] "Inside the bootcamp" stats band (phases/modules/labs/demos/quizzes/capstones + hours)
      on dashboard; same breakdown on onboarding. Parser now counts demos + aggregate totals.
- [x] Interactive quizzes — parser splits Q/A; answers hidden behind per-question "Show answer"
      (+ Reveal all). No more spoilers in the reading pane.
- [x] Notebook — each lab carries its target filename (e.g. phase-0/lab-1.1-notes.md, parsed
      from the text). Inline editor in task rail + full-screen editor w/ live markdown preview.
      Download individual .md/.py files. New "My Notebook" page lists all written work,
      grouped by phase, with "Download all (.zip)" preserving the phase-N/ folder structure.
- Verified: build clean; 9/9 smoke steps pass incl. quiz-reveal + notebook-save + notebook-page; 0 errors.

## Added after review (round 3) — learning-depth upgrade
- [x] Lab "Save to …" line stripped from instructions (workspace/My Notebook own saving).
- [x] Get Started page (interactive prereqs: software/accounts/keys/budget) + Anaconda optional.
- [x] Explicit Save button + save-status on the notebook (autosave was unclear).
- [x] My Notebook clarifier: it's for writing/saving, not a code runner.
- [x] "The Harness" concept page (/harness) — 6-layer architecture, web→AI analogy,
      "Trace is the contract", phase→layer map, "why hireable". THE mental-model anchor.
- [x] Interactive Glossary (/glossary) — parses glossary-template.md; write-your-own-def,
      search, "Got it" progress (0/61), example reveal.
- [x] Career & Portfolio hub (/career) — 9 capstones as portfolio tracker w/ URL fields,
      artifact map, interview drills (reveal-hint), all parsed from interview-prep + curriculum.
- Verified: build clean; 14/14 smoke checks pass (incl. harness/glossary/career render+save); 0 errors.

## Possible next iterations
- Real accounts/cloud sync (if moving to a cohort) — swap the zustand persist layer.
- Search across modules; keyboard shortcuts; per-phase certificate on completion.
- Deploy to GitHub Pages (add a workflow; base path already relative).

## Notes / progress
- Structure confirmed: Modules `## Module N — Title (~Nh)`; items `### 🧪 LAB`,
  `### ❓ QUIZ`, `### 🎥 DEMO`, `### 🧠 DEEP DIVE`; capstone `## 🏆`; checklist `## ✅`.
- Trackable tasks = module-read + each LAB + each QUIZ + capstone. Demos/deep-dives are read-only.
