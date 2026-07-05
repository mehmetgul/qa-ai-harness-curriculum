# 🧪 QA AI Harness Bootcamp — Student Portal

An interactive web portal for the bootcamp. Students set up a local profile and work
through all 9 phases: they see their progress, know exactly **what to read, what to
solve, and what to write**, earn XP, keep a streak, and take notes — all in the browser.

## Highlights

- **Zero-infrastructure login** — a local profile stored in the browser (`localStorage`).
  No server, no database, no cost. Export/import a JSON file to move between devices.
- **Reads the real curriculum** — a build step parses the `phase-*.md` files in the repo
  root into structured JSON. Edit the markdown, rebuild, and the portal updates. Nothing
  is hand-duplicated.
- **Progress tracking** — every module (read), lab (build), quiz (check), and capstone
  (ship) is a checkable task. 321 trackable tasks across the bootcamp.
- **Gamified** — XP per task, a level curve, and a GitHub-style activity streak heatmap.
- **In-portal reading** — full markdown rendering with syntax-highlighted, copyable code.
- **Per-task notes**, dark/light themes, fully responsive, animated.

## How the content pipeline works

```
../phase-00-foundations.md ─┐
../phase-01-…              ─┤   scripts/build-curriculum.mjs
        …                   ├─────────────────────────────────►  public/curriculum/
../phase-08-…              ─┘   (parse H2 modules, ### labs/         index.json   (manifest)
                                 quizzes, 🏆 capstones, ✅ lists)     phase-00.json … phase-08.json
```

The React app loads `index.json` at startup and lazy-loads each `phase-XX.json` when opened.
`npm run dev` and `npm run build` run the parser first automatically.

## Run it

```bash
cd portal
npm install
npm run dev        # http://localhost:5173  (or pass --port 5180)
```

Build a static site (deployable to GitHub Pages / any static host):

```bash
npm run build      # outputs to portal/dist
npm run preview    # serve the production build locally
```

`vite.config.js` uses a relative `base`, so the build works on a subpath (GitHub Pages).

## Verify it works

```bash
npm run preview &                 # serve on :4173
node scripts/smoke.mjs            # drives onboarding → dashboard → phase → module → settings
                                  # in headless Chrome, asserts render + progress, fails on any console error
```

## Stack

React 18 · Vite 5 · Tailwind 3 · Zustand (persisted store) · React Router (hash) ·
marked + highlight.js + DOMPurify · Framer Motion · lucide-react.

## Project layout

```
portal/
├── scripts/
│   ├── build-curriculum.mjs   parse phase-*.md → JSON
│   └── smoke.mjs              headless browser smoke test
├── public/curriculum/        generated (git-ignored)
└── src/
    ├── store/useProgress.js  profile, completion, XP, streak, notes, export/import
    ├── lib/curriculum.js     loaders, accents, flattenTasks
    ├── components/           Sidebar, Topbar, ProgressRing, TaskRow, Markdown, …
    └── pages/                Onboarding, Dashboard, PhaseView, ModuleView, Settings
```
