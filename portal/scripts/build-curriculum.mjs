// Parses the bootcamp's phase-*.md files into structured JSON the portal consumes.
// Output:
//   public/curriculum/index.json      — lightweight manifest (phases, modules, tasks; no big content)
//   public/curriculum/phase-XX.json   — full markdown content per phase (lazy-loaded by the app)
//
// Run: node scripts/build-curriculum.mjs
import { readFileSync, writeFileSync, mkdirSync, readdirSync } from 'node:fs';
import { fileURLToPath } from 'node:url';
import { dirname, join, resolve } from 'node:path';

const __dirname = dirname(fileURLToPath(import.meta.url));
const REPO_ROOT = resolve(__dirname, '..', '..');
const OUT_DIR = resolve(__dirname, '..', 'public', 'curriculum');

const PHASE_META = {
  0: { emoji: '🧬', short: 'Foundations', accent: 'sky' },
  1: { emoji: '🛠️', short: 'Agentic Toolchain', accent: 'violet' },
  2: { emoji: '🔬', short: 'Manual Eval Craft', accent: 'emerald' },
  3: { emoji: '⚙️', short: 'Eval Automation', accent: 'amber' },
  4: { emoji: '🎥', short: 'Driver & Capture', accent: 'rose' },
  5: { emoji: '🏗️', short: 'Full Harness', accent: 'orange' },
  6: { emoji: '🏭', short: 'Production Infra', accent: 'cyan' },
  7: { emoji: '🧪', short: 'Build to Test', accent: 'fuchsia' },
  8: { emoji: '🚀', short: 'Portfolio & Job', accent: 'lime' },
};

const slug = (s) =>
  s.toLowerCase().replace(/[^a-z0-9]+/g, '-').replace(/(^-|-$)/g, '').slice(0, 60);

// Pull a rough minute estimate from a "(~1.5 h)" / "(~45 min)" / "(~13 h)" marker.
function parseEstMinutes(text) {
  if (!text) return null;
  const h = text.match(/~?\s*([\d.]+)\s*h/i);
  if (h) return Math.round(parseFloat(h[1]) * 60);
  const m = text.match(/~?\s*([\d.]+)\s*min/i);
  if (m) return Math.round(parseFloat(m[1]));
  return null;
}

function classifyHeading(title) {
  const t = title.trim();
  if (/🧪\s*LAB/i.test(t)) return 'lab';
  if (/❓\s*QUIZ/i.test(t)) return 'quiz';
  if (/🎥\s*DEMO/i.test(t)) return 'demo';
  if (/🧠\s*DEEP DIVE/i.test(t)) return 'deepdive';
  return 'section';
}

// Split markdown into H2 sections, keeping heading + body together.
function splitByH2(md) {
  const lines = md.split('\n');
  const sections = [];
  let cur = null;
  for (const line of lines) {
    const m = /^##\s+(.*)$/.exec(line);
    if (m && !line.startsWith('###')) {
      cur = { heading: m[1].trim(), body: [] };
      sections.push(cur);
    } else if (cur) {
      cur.body.push(line);
    } else {
      // preamble before first H2 (the H1 + intro) — ignore for module parsing
    }
  }
  return sections.map((s) => ({ heading: s.heading, body: s.body.join('\n').trim() }));
}

// Split a module body into its ### sections, keeping any preamble text.
function splitH3Sections(body) {
  const re = /^###\s+(.*)$/gm;
  const marks = [];
  let m;
  while ((m = re.exec(body)) !== null) {
    marks.push({ title: m[1].trim(), start: m.index, contentStart: re.lastIndex });
  }
  const preamble = marks.length ? body.slice(0, marks[0].start).trim() : body.trim();
  const sections = marks.map((mk, i) => {
    const end = i + 1 < marks.length ? marks[i + 1].start : body.length;
    return { title: mk.title, body: body.slice(mk.contentStart, end).trim() };
  });
  return { preamble, sections };
}

// Parse a QUIZ section body into { questions:[{q,a}], footer }.
// Answers are written inline as a trailing italic parenthetical: *(the answer)*.
function parseQuiz(body) {
  const lines = body.split('\n');
  const questions = [];
  const footer = [];
  for (const line of lines) {
    const qm = line.match(/^\s*\d+\.\s+(.*)$/);
    if (qm) {
      let text = qm[1].trim();
      let answer = null;
      const am =
        text.match(/\*\(([\s\S]*?)\)\*\s*$/) ||
        text.match(/\*\*\(([\s\S]*?)\)\*\*\s*$/) ||
        text.match(/_\(([\s\S]*?)\)_\s*$/);
      if (am) {
        answer = am[1].trim();
        text = text.slice(0, am.index).trim();
      }
      questions.push({ q: text, a: answer });
    } else if (line.trim() && !/^-{3,}$/.test(line.trim())) {
      footer.push(line);
    }
  }
  return { questions, footer: footer.join('\n').trim() };
}

const SAVE_EXT = 'md|py|ts|tsx|js|jsx|json|jsonl|ipynb|txt|csv|ya?ml|toml|sh|env';

// Work out where a lab wants its output saved. Prefer an explicit hint in the
// text ("Save to `phase-0/lab-1.1-notes.md`"); otherwise generate a stable name.
function deriveSavePath(kind, title, body, phaseNum, moduleNumber, idx) {
  const explicit = body.match(
    new RegExp('save[^`\\n]{0,60}`([^`]+\\.(?:' + SAVE_EXT + '))`', 'i'),
  );
  if (explicit) return explicit[1].trim();
  const anyPath = body.match(new RegExp('`([\\w./-]+\\.(?:' + SAVE_EXT + '))`'));
  if (kind === 'lab') {
    const num = (title.match(/(\d+\.\d+[a-z]?)/) || [])[1];
    if (num) return `phase-${phaseNum}/lab-${num}-notes.md`;
    if (anyPath) return anyPath[1];
    return `phase-${phaseNum}/module-${moduleNumber}-lab-${idx + 1}-notes.md`;
  }
  return `phase-${phaseNum}/module-${moduleNumber}-quiz.md`;
}

// Remove "Save to `path`." style instructions — the portal's workspace/notebook
// handles saving, so the sentence is redundant noise in the lesson.
function stripSaveInstruction(md) {
  return md
    .split('\n')
    .filter((line) => !/^\s*save\b[^`\n]*`[^`]+`\s*\.?\s*$/i.test(line))
    .join('\n')
    .replace(/\n{3,}/g, '\n\n')
    .trim();
}

// Build a module's ordered render blocks (markdown + interactive quiz) and its tasks.
function buildModule(moduleId, phaseNum, moduleNumber, body) {
  const { preamble, sections } = splitH3Sections(body);
  const blocks = [];
  const tasks = [];
  let demo = 0;
  let idx = 0;
  if (preamble) blocks.push({ kind: 'md', md: preamble });
  for (const s of sections) {
    const kind = classifyHeading(s.title);
    if (kind === 'quiz') {
      const id = `${moduleId}:quiz:${idx}`;
      const { questions, footer } = parseQuiz(s.body);
      blocks.push({
        kind: 'quiz',
        id,
        title: s.title.replace(/^❓\s*QUIZ\s*/i, '').replace(/^—\s*/, '').trim() || 'Quick check',
        questions,
        footer,
      });
      tasks.push({ id, type: 'quiz', title: 'Quiz', raw: s.title });
      idx += 1;
    } else if (kind === 'lab') {
      const id = `${moduleId}:lab:${idx}`;
      const clean =
        s.title.replace(/^🧪\s*LAB\s*/i, '').replace(/^—\s*/, '').trim() || 'Lab';
      const savePath = deriveSavePath('lab', s.title, s.body, phaseNum, moduleNumber, idx);
      tasks.push({ id, type: 'lab', title: clean, raw: s.title, savePath });
      blocks.push({
        kind: 'lab',
        id,
        title: clean,
        raw: s.title,
        md: stripSaveInstruction(s.body),
        savePath,
        estMinutes: parseEstMinutes(s.title),
      });
      idx += 1;
    } else {
      if (kind === 'demo') demo += 1;
      blocks.push({ kind: 'md', md: `### ${s.title}\n\n${s.body}` });
    }
  }
  return { blocks, tasks, demo };
}

function parsePhase(filename, num) {
  const md = readFileSync(join(REPO_ROOT, filename), 'utf8');
  const h1 = (md.match(/^#\s+(.*)$/m) || [])[1] || `Phase ${num}`;
  const title = h1.replace(/^Phase\s*\d+\s*[—-]\s*/i, '').trim();

  const sections = splitByH2(md);

  const modules = [];
  let welcome = null;
  let capstone = null;
  let checklist = null;
  let totalHours = null;

  for (const sec of sections) {
    const h = sec.heading;
    if (/^👋\s*Welcome/i.test(h)) {
      welcome = sec.body;
      // Time budget table "Total | 26.5 h"
      const tot = sec.body.match(/\*\*Total\*\*\s*\|\s*\*\*([\d.]+)\s*h/i);
      if (tot) totalHours = parseFloat(tot[1]);
      continue;
    }
    if (/^🏆/.test(h) || /Capstone/i.test(h)) {
      capstone = {
        id: `p${num}:capstone`,
        title: h.replace(/^🏆\s*/, '').trim(),
        estMinutes: parseEstMinutes(h),
        body: sec.body,
      };
      continue;
    }
    if (/^✅/.test(h) || /Ready for Phase/i.test(h) || /Completion Checklist/i.test(h)) {
      // Extract checkbox / bullet items as checklist entries.
      const items = [];
      const lines = sec.body.split('\n');
      let ci = 0;
      for (const l of lines) {
        const cb = l.match(/^\s*[-*]\s*\[[ xX]?\]\s+(.*)$/) || l.match(/^\s*[-*]\s+(.*)$/);
        if (cb) {
          const text = cb[1].replace(/\*\*/g, '').trim();
          if (text.length > 3) items.push({ id: `p${num}:chk:${ci++}`, text });
        }
      }
      checklist = { id: `p${num}:checklist`, title: h.replace(/^✅\s*/, '').trim(), items, body: sec.body };
      continue;
    }
    const mod = h.match(/^Module\s+(\d+)\s*[—-]\s*(.*)$/i);
    if (mod) {
      const mnum = parseInt(mod[1], 10);
      const rawTitle = mod[2].trim();
      const estMinutes = parseEstMinutes(rawTitle);
      const cleanTitle = rawTitle.replace(/\s*\(~?[^)]*\)\s*$/, '').trim();
      const id = `p${num}:m${mnum}`;
      const { blocks, tasks, demo } = buildModule(id, num, mnum, sec.body);
      modules.push({
        id,
        number: mnum,
        title: cleanTitle,
        estMinutes,
        tasks,
        blocks,
        counts: {
          lab: tasks.filter((t) => t.type === 'lab').length,
          quiz: tasks.filter((t) => t.type === 'quiz').length,
          demo,
        },
      });
    }
  }

  const meta = PHASE_META[num] || { emoji: '📘', short: title, accent: 'slate' };

  return {
    num,
    title,
    ...meta,
    totalHours,
    welcome,
    modules,
    capstone,
    checklist,
  };
}

// Parse glossary-template.md into { phases:[{num,title,terms:[{slug,term,example}]}] }.
function parseGlossary() {
  let md;
  try {
    md = readFileSync(join(REPO_ROOT, 'glossary-template.md'), 'utf8');
  } catch {
    return { phases: [] };
  }
  const phases = [];
  const parts = md.split(/^##\s+/m).filter((s) => /^Phase\s+\d+/.test(s));
  for (const part of parts) {
    const head = part.split('\n')[0];
    const m = head.match(/^Phase\s+(\d+)\s*[—-]\s*(.*)$/);
    if (!m) continue;
    const num = parseInt(m[1], 10);
    const terms = [];
    const lineRe = /^\s*-\s+\*\*(.+?)\*\*\s*(?:[—-]\s*)?(.*)$/gm;
    let lm;
    while ((lm = lineRe.exec(part)) !== null) {
      const term = lm[1].trim();
      let rest = (lm[2] || '').replace(/←\s*\*\([^)]*\)\*/i, '').trim();
      let example = null;
      const italic = rest.match(/^_([\s\S]*?)_\s*$/);
      if (italic && !/your definition/i.test(italic[1])) {
        example = italic[1].replace(/\s+/g, ' ').trim();
      }
      terms.push({ slug: slug(`${term}-${num}`), term, example });
    }
    phases.push({ num, title: m[2].trim(), terms });
  }
  return { phases };
}

// Parse interview-prep/README.md into question groups + the artifact map.
function parseCareer() {
  let md;
  try {
    md = readFileSync(join(REPO_ROOT, 'interview-prep', 'README.md'), 'utf8');
  } catch {
    return { groups: [], artifactMap: [] };
  }
  const qStart = md.search(/^###\s+\d+\.\s+/m);
  const body = qStart >= 0 ? md.slice(qStart) : md;
  const secRe = /^###\s+\d+\.\s+(.*)$/gm;
  const marks = [];
  let m;
  while ((m = secRe.exec(body)) !== null) {
    marks.push({ title: m[1].trim(), start: m.index, cs: secRe.lastIndex });
  }
  const groups = [];
  for (let i = 0; i < marks.length; i++) {
    const end = i + 1 < marks.length ? marks[i + 1].start : body.length;
    const chunk = body.slice(marks[i].cs, end);
    const items = [];
    const qRe = /^\s*\d+\.\s+(.*)$/gm;
    let qm;
    while ((qm = qRe.exec(chunk)) !== null) {
      let q = qm[1].trim();
      let hint = null;
      const hm = q.match(/\*\(([\s\S]*?)\)\*\s*$/);
      if (hm) {
        hint = hm[1].trim();
        q = q.slice(0, hm.index).trim();
      }
      items.push({ q, hint });
    }
    if (items.length) groups.push({ section: marks[i].title, items });
  }
  const artifactMap = [];
  const amIdx = md.search(/artifact map/i);
  if (amIdx >= 0) {
    const rowRe = /^\|\s*(.+?)\s*\|\s*(.+?)\s*\|\s*$/gm;
    let rm;
    while ((rm = rowRe.exec(md.slice(amIdx))) !== null) {
      const theme = rm[1].trim();
      const hint = rm[2].replace(/[_*]/g, '').trim();
      if (/^-+$/.test(theme) || /interview theme/i.test(theme)) continue;
      artifactMap.push({ theme, hint });
    }
  }
  return { groups, artifactMap };
}

function main() {
  mkdirSync(OUT_DIR, { recursive: true });
  const files = readdirSync(REPO_ROOT)
    .filter((f) => /^phase-\d\d-.*\.md$/.test(f))
    .sort();

  const index = { generatedAt: null, phases: [] };
  let totalTasks = 0;

  for (const file of files) {
    const num = parseInt(file.slice(6, 8), 10);
    const phase = parsePhase(file, num);

    // Full content file (per phase).
    writeFileSync(
      join(OUT_DIR, `phase-${String(num).padStart(2, '0')}.json`),
      JSON.stringify(phase),
    );

    // Lightweight manifest entry (no big bodies).
    const modLite = phase.modules.map((m) => ({
      id: m.id,
      number: m.number,
      title: m.title,
      estMinutes: m.estMinutes,
      counts: m.counts,
      tasks: m.tasks.map((t) => ({ id: t.id, type: t.type, title: t.title, savePath: t.savePath })),
    }));
    const phaseTasks =
      modLite.reduce((a, m) => a + m.tasks.length + 1 /* module-read */, 0) +
      (phase.capstone ? 1 : 0);
    totalTasks += phaseTasks;

    index.phases.push({
      num: phase.num,
      title: phase.title,
      emoji: phase.emoji,
      short: phase.short,
      accent: phase.accent,
      totalHours: phase.totalHours,
      moduleCount: phase.modules.length,
      taskCount: phaseTasks,
      hasCapstone: !!phase.capstone,
      capstoneTitle: phase.capstone?.title || null,
      checklistCount: phase.checklist?.items.length || 0,
      modules: modLite,
    });
  }

  // Side artifacts: glossary + career hub.
  const glossary = parseGlossary();
  const career = parseCareer();
  writeFileSync(join(OUT_DIR, 'glossary.json'), JSON.stringify(glossary));
  writeFileSync(join(OUT_DIR, 'career.json'), JSON.stringify(career));
  const glossaryTerms = glossary.phases.reduce((a, p) => a + p.terms.length, 0);
  console.log(`Glossary: ${glossaryTerms} terms · Career: ${career.groups.reduce((a, g) => a + g.items.length, 0)} questions, ${career.artifactMap.length} artifact rows.`);

  index.totalTasks = totalTasks;
  index.totals = index.phases.reduce(
    (acc, p) => {
      acc.modules += p.moduleCount;
      acc.capstones += p.hasCapstone ? 1 : 0;
      acc.hours += p.totalHours || 0;
      for (const m of p.modules) {
        acc.labs += m.counts.lab || 0;
        acc.quizzes += m.counts.quiz || 0;
        acc.demos += m.counts.demo || 0;
      }
      return acc;
    },
    { phases: index.phases.length, modules: 0, labs: 0, quizzes: 0, demos: 0, capstones: 0, hours: 0 },
  );
  writeFileSync(join(OUT_DIR, 'index.json'), JSON.stringify(index));

  // Console summary.
  console.log(`Parsed ${index.phases.length} phases, ${totalTasks} trackable tasks.`);
  for (const p of index.phases) {
    const labs = p.modules.reduce((a, m) => a + m.counts.lab, 0);
    const quiz = p.modules.reduce((a, m) => a + m.counts.quiz, 0);
    console.log(
      `  P${p.num} ${p.emoji} ${p.short.padEnd(20)} ${String(p.moduleCount).padStart(2)} mods · ${String(labs).padStart(2)} labs · ${String(quiz).padStart(2)} quiz · capstone:${p.hasCapstone ? 'Y' : 'N'} · ${p.totalHours ?? '?'}h`,
    );
  }

  validate(index);
}

/**
 * Fail loudly when a phase parses to nothing.
 *
 * This exists because it already happened. A migration script rewrote six phase files
 * from LF to CRLF; every heading regex stopped matching; the parser emitted six EMPTY
 * phases (0 modules, 0 labs, no capstone) — and exited 0. The portal would have shipped
 * six blank phases and told nobody.
 *
 * The parser recognises labs/quizzes/demos by emoji prefix, so a heading that loses its
 * 🧪 marker vanishes silently too. Both failure modes are invisible without this check:
 * the build "succeeds" and the content is just gone.
 *
 * A parser that can silently drop content must be the loudest thing in the build.
 */
function validate(index) {
  const errors = [];

  if (index.phases.length === 0) {
    errors.push('No phases parsed at all — wrong cwd, or the phase-*.md glob is broken.');
  }

  for (const p of index.phases) {
    const where = `P${p.num} (${p.short})`;
    if (p.moduleCount === 0) {
      errors.push(
        `${where}: 0 modules. Headings did not match — check line endings (must be LF) ` +
          `and that module headings still read "## Module N — Title (~Xh)".`,
      );
      continue; // one root cause; don't pile on derived errors
    }
    const labs = p.modules.reduce((a, m) => a + m.counts.lab, 0);
    if (labs === 0) {
      errors.push(`${where}: ${p.moduleCount} modules but 0 labs. A 🧪 LAB marker was probably lost.`);
    }
    if (p.totalHours == null) {
      errors.push(`${where}: no hour total parsed. The time table header probably changed shape.`);
    }
  }

  if (errors.length) {
    console.error(`\nBUILD FAILED — the parser produced empty or partial content:\n`);
    for (const e of errors) console.error(`  ✗ ${e}`);
    console.error(
      `\nThis is a silent-corruption guard. The content is missing from the portal, not ` +
        `merely mis-rendered. Fix the source markdown rather than relaxing this check.\n`,
    );
    process.exit(1);
  }
}

main();
