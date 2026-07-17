// Loaders for the generated curriculum JSON (served from /public/curriculum).
const BASE = import.meta.env.BASE_URL || '/';
const url = (p) => `${BASE}curriculum/${p}`.replace(/\/{2,}/g, '/').replace(':/', '://');

let _indexPromise = null;
const _phaseCache = new Map();

export function loadIndex() {
  if (!_indexPromise) {
    _indexPromise = fetch(url('index.json')).then((r) => {
      if (!r.ok) throw new Error(`Failed to load curriculum index (${r.status})`);
      return r.json();
    });
  }
  return _indexPromise;
}

let _glossaryPromise = null;
let _careerPromise = null;
let _downloadsPromise = null;

// Starter-code / reference-solution zip manifest (built by scripts/build-starter-zips.mjs).
// On a missing manifest we return an empty set tagged `_missing` so the UI can tell
// "zips not built yet" (show a hint to run `npm run zips`) apart from "this phase has
// no entry" (stay silent). Normal dev/build runs the zips via the predev/prebuild hook,
// so _missing only appears when someone bypasses it (e.g. bare `vite`).
export function loadDownloads() {
  if (!_downloadsPromise) {
    _downloadsPromise = fetch(`${BASE}downloads/manifest.json`.replace(/\/{2,}/g, '/').replace(':/', '://'))
      .then((r) => (r.ok ? r.json() : { phases: {}, addons: {}, _missing: true }))
      .catch(() => ({ phases: {}, addons: {}, _missing: true }));
  }
  return _downloadsPromise;
}

// URL for a generated zip in public/downloads.
export const downloadUrl = (file) =>
  `${BASE}downloads/${file}`.replace(/\/{2,}/g, '/').replace(':/', '://');

export function loadGlossary() {
  if (!_glossaryPromise) {
    _glossaryPromise = fetch(url('glossary.json')).then((r) => {
      if (!r.ok) throw new Error(`Failed to load glossary (${r.status})`);
      return r.json();
    });
  }
  return _glossaryPromise;
}

export function loadCareer() {
  if (!_careerPromise) {
    _careerPromise = fetch(url('career.json')).then((r) => {
      if (!r.ok) throw new Error(`Failed to load career data (${r.status})`);
      return r.json();
    });
  }
  return _careerPromise;
}

export function loadPhase(num) {
  const key = String(num).padStart(2, '0');
  if (!_phaseCache.has(key)) {
    _phaseCache.set(
      key,
      fetch(url(`phase-${key}.json`)).then((r) => {
        if (!r.ok) throw new Error(`Failed to load phase ${num} (${r.status})`);
        return r.json();
      }),
    );
  }
  return _phaseCache.get(key);
}

// All trackable task ids for a phase (from the lightweight manifest entry).
export function phaseTaskIds(phase) {
  const ids = [];
  for (const m of phase.modules) {
    ids.push(`${m.id}:read`);
    for (const t of m.tasks) ids.push(t.id);
  }
  if (phase.hasCapstone) ids.push(`p${phase.num}:capstone`);
  return ids;
}

export function moduleTaskIds(mod) {
  return [`${mod.id}:read`, ...mod.tasks.map((t) => t.id)];
}

// Tailwind-safe accent class maps (must be literal for the JIT compiler).
export const ACCENT = {
  sky: { text: 'text-sky-400', ring: 'stroke-sky-400', bg: 'bg-sky-500', grad: 'from-sky-500 to-cyan-400', soft: 'bg-sky-500/10 text-sky-300', dot: 'bg-sky-400' },
  violet: { text: 'text-violet-400', ring: 'stroke-violet-400', bg: 'bg-violet-500', grad: 'from-violet-500 to-purple-400', soft: 'bg-violet-500/10 text-violet-300', dot: 'bg-violet-400' },
  emerald: { text: 'text-emerald-400', ring: 'stroke-emerald-400', bg: 'bg-emerald-500', grad: 'from-emerald-500 to-teal-400', soft: 'bg-emerald-500/10 text-emerald-300', dot: 'bg-emerald-400' },
  amber: { text: 'text-amber-400', ring: 'stroke-amber-400', bg: 'bg-amber-500', grad: 'from-amber-500 to-yellow-400', soft: 'bg-amber-500/10 text-amber-300', dot: 'bg-amber-400' },
  rose: { text: 'text-rose-400', ring: 'stroke-rose-400', bg: 'bg-rose-500', grad: 'from-rose-500 to-pink-400', soft: 'bg-rose-500/10 text-rose-300', dot: 'bg-rose-400' },
  orange: { text: 'text-orange-400', ring: 'stroke-orange-400', bg: 'bg-orange-500', grad: 'from-orange-500 to-amber-400', soft: 'bg-orange-500/10 text-orange-300', dot: 'bg-orange-400' },
  cyan: { text: 'text-cyan-400', ring: 'stroke-cyan-400', bg: 'bg-cyan-500', grad: 'from-cyan-500 to-sky-400', soft: 'bg-cyan-500/10 text-cyan-300', dot: 'bg-cyan-400' },
  fuchsia: { text: 'text-fuchsia-400', ring: 'stroke-fuchsia-400', bg: 'bg-fuchsia-500', grad: 'from-fuchsia-500 to-pink-400', soft: 'bg-fuchsia-500/10 text-fuchsia-300', dot: 'bg-fuchsia-400' },
  lime: { text: 'text-lime-400', ring: 'stroke-lime-400', bg: 'bg-lime-500', grad: 'from-lime-500 to-green-400', soft: 'bg-lime-500/10 text-lime-300', dot: 'bg-lime-400' },
  slate: { text: 'text-slate-400', ring: 'stroke-slate-400', bg: 'bg-slate-500', grad: 'from-slate-500 to-slate-400', soft: 'bg-slate-500/10 text-slate-300', dot: 'bg-slate-400' },
};

export const accentOf = (name) => ACCENT[name] || ACCENT.slate;

// The file a task's notebook writes to. Labs carry an explicit one from the
// parser; the rest get a sensible generated name.
export function resolveSavePath(task, phaseNum, moduleNumber) {
  if (task.savePath) return task.savePath;
  if (task.type === 'capstone') return `phase-${phaseNum}/capstone-notes.md`;
  if (task.type === 'quiz') return `phase-${phaseNum}/module-${moduleNumber}-quiz.md`;
  return `phase-${phaseNum}/module-${moduleNumber}-notes.md`;
}

// Ordered, flattened list of every trackable task across the whole curriculum.
// Each entry carries enough context to render a "next up" row and route to it.
export function flattenTasks(index) {
  const out = [];
  for (const p of index.phases) {
    for (const m of p.modules) {
      const mid = m.id.split(':')[1];
      out.push({
        id: `${m.id}:read`,
        type: 'read',
        title: m.title,
        phaseNum: p.num,
        phaseShort: p.short,
        emoji: p.emoji,
        accent: p.accent,
        moduleId: mid,
        moduleTitle: m.title,
        moduleNumber: m.number,
        savePath: resolveSavePath({ type: 'read' }, p.num, m.number),
        to: `/phase/${p.num}/module/${mid}`,
      });
      for (const t of m.tasks) {
        out.push({
          id: t.id,
          type: t.type,
          title: t.title,
          phaseNum: p.num,
          phaseShort: p.short,
          emoji: p.emoji,
          accent: p.accent,
          moduleId: mid,
          moduleTitle: m.title,
          moduleNumber: m.number,
          savePath: resolveSavePath(t, p.num, m.number),
          to: `/phase/${p.num}/module/${mid}`,
        });
      }
    }
    if (p.hasCapstone) {
      out.push({
        id: `p${p.num}:capstone`,
        type: 'capstone',
        title: p.capstoneTitle || 'Capstone',
        phaseNum: p.num,
        phaseShort: p.short,
        emoji: p.emoji,
        accent: p.accent,
        savePath: `phase-${p.num}/capstone-notes.md`,
        to: `/phase/${p.num}/capstone`,
      });
    }
  }
  return out;
}

export function fmtHours(h) {
  if (h == null) return '—';
  // Integers show bare ("32h"); fractional hours keep one decimal ("26.5h").
  return Number.isInteger(h) ? `${h}h` : `${h.toFixed(1)}h`;
}
