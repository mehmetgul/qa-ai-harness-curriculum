import { useMemo } from 'react';
import { Link } from 'react-router-dom';
import { motion } from 'framer-motion';
import { Sparkles, Check, Link2, ExternalLink, Clock, Signal, ArrowRight } from 'lucide-react';
import { useProgress } from '../store/useProgress';
import ProgressRing from '../components/ProgressRing';
import StarterCode from '../components/StarterCode';
import { Pipeline, C } from '../components/HarnessDiagrams';

const DIFF = {
  Medium: { c: '#fbbf24', label: 'Medium' },
  'Medium–Hard': { c: '#fb923c', label: 'Medium–Hard' },
  Hard: { c: '#fb7185', label: 'Hard' },
};

const PROJECTS = [
  {
    key: 'rag',
    emoji: '📚',
    title: 'RAG Evaluation Harness',
    lane: 'Eval / Quality Engineer',
    time: '~2 weeks',
    difficulty: 'Medium',
    question: 'Is this RAG bot answering from its sources — and is retrieval or generation the weak link?',
    different: 'The system under test is a retrieval + generation pipeline, not a tool-using agent. You score retrieval quality and faithfulness, not task pass/fail — and you learn to attribute a failure to the right stage.',
    builds: 'Goes deep on Phase 3',
    stages: [
      { title: 'Q/A + gold docs', sub: '≥50 labelled', color: C.sky },
      { title: 'RAG system', sub: 'retrieve + answer', color: C.violet },
      { title: 'Chunks + answer', sub: 'captured', color: C.cyan },
      { title: 'Retrieval + triad', sub: 'P@k · grounded?', color: C.amber },
      { title: 'Failure report', sub: 'retrieval vs gen', color: C.emerald },
    ],
    deliverables: [
      'Public repo + one-command reproduction',
      '≥50 Q/A pairs with gold source passages',
      'Retrieval scorers (precision@k, MRR, nDCG) + RAG-triad judges',
      'Report separating retrieval failures from generation failures',
    ],
    skills: ['RAG triad', 'precision@k / MRR / nDCG', 'groundedness', 'judge calibration', 'error attribution'],
  },
  {
    key: 'redteam',
    emoji: '🛡️',
    title: 'Agent Red-Team / Security Harness',
    lane: 'AI Security / Red-Team',
    time: '~2–3 weeks',
    difficulty: 'Hard',
    question: 'Can a malicious document or tool hijack this agent into doing something it shouldn’t?',
    different: 'The mindset flips: you are the attacker. Metrics are Attack-Success-Rate and task-utility-under-attack, not quality. Rare skill, high leverage — few QA people can do it.',
    builds: 'Goes deep on Phase 6',
    stages: [
      { title: 'Attack suite', sub: 'injection · poison', color: C.rose },
      { title: 'Agent + tools', sub: 'under test', color: C.violet },
      { title: 'Capture actions', sub: 'what it did', color: C.cyan },
      { title: 'ASR + utility', sub: 'success + cost', color: C.amber },
      { title: 'Risk report', sub: 'severity + fixes', color: C.orange },
    ],
    deliverables: [
      'Public repo + a taxonomy of ≥5 attack classes',
      'Scenario suite: indirect injection, tool poisoning, jailbreaks',
      'ASR + task-utility-under-attack scorers',
      'Responsible-disclosure-style writeup + defense recommendations',
    ],
    skills: ['indirect prompt injection', 'tool poisoning', 'ASR / TUA', 'threat modeling', 'OWASP ASI'],
  },
  {
    key: 'browser',
    emoji: '🖱️',
    title: 'Browser / Computer-Use Agent Harness',
    lane: 'Agent QA / Automation',
    time: '~2 weeks',
    difficulty: 'Medium–Hard',
    question: 'Does this browser agent click real buttons and reach the goal — or hallucinate UI and get stuck?',
    different: 'The system under test acts on a page, so it fails in ways a text agent never can: hallucinated selectors, retry loops, right-goal-wrong-element. You score the action sequence against the real DOM — selector validity is a metric no answer-only eval can produce. Closest fit for a classical automation background.',
    builds: 'Goes deep on Phase 4',
    stages: [
      { title: 'Web tasks + DOM', sub: 'goal + selectors', color: C.sky },
      { title: 'Browser agent', sub: 'clicks · types', color: C.violet },
      { title: 'Capture actions', sub: 'the trajectory', color: C.cyan },
      { title: 'Validity + efficiency', sub: 'hallucinated? stuck?', color: C.amber },
      { title: 'Failure taxonomy', sub: 'by mode', color: C.emerald },
    ],
    deliverables: [
      'Public repo + one-command reproduction',
      'Web-task suite with DOM fixtures (existing selectors + goal state)',
      'Trajectory scorers: task success, action efficiency, selector validity, stuck-loop',
      'Report breaking failures down by mode (hallucination / loop / wrong-element)',
    ],
    skills: ['browser-agent trajectories', 'selector validity', 'action efficiency', 'DOM fixtures', 'computer-use failure modes'],
  },
  {
    key: 'multimodal',
    emoji: '🎙️',
    title: 'Multimodal / Voice Agent Harness',
    lane: 'Multimodal QA',
    time: '~2 weeks',
    difficulty: 'Medium–Hard',
    question: 'Does this vision or voice agent understand the input correctly — how fast, and does it refuse unsafe media?',
    different: 'A completely new system under test and new metrics — word-error-rate, latency/TTFT, image-grounding, OCR accuracy — that text harnesses never touch.',
    builds: 'The optional Voice & Multimodal track',
    stages: [
      { title: 'Media set', sub: 'images / audio', color: C.sky },
      { title: 'Vision/voice agent', sub: 'under test', color: C.violet },
      { title: 'Transcript/answer', sub: 'captured', color: C.cyan },
      { title: 'WER · latency · safety', sub: 'modality scorers', color: C.amber },
      { title: 'Report', sub: 'accuracy + speed', color: C.emerald },
    ],
    deliverables: [
      'Public repo + a labelled media eval set',
      'Modality-specific scorers (WER / grounding / latency)',
      'A safety slice (refusal on unsafe images/audio)',
      'Report with accuracy + latency distributions',
    ],
    skills: ['word-error-rate', 'multimodal grounding', 'latency / TTFT', 'safety eval'],
  },
  {
    key: 'prod',
    emoji: '🏭',
    title: 'Production Eval-in-CI Service',
    lane: 'Eval Platform / MLOps',
    time: '~2–3 weeks',
    difficulty: 'Hard',
    question: 'How do you catch a regression or drift the moment it ships — automatically?',
    different: 'It’s a live service and gate, not an offline experiment: online eval, canary gating, drift alerts, and a dashboard wired into a real repo’s CI/CD.',
    builds: 'Combines Phase 3 + Phase 6',
    stages: [
      { title: 'Task set / traffic', sub: 'nightly + PR', color: C.sky },
      { title: 'Agent', sub: 'under test', color: C.violet },
      { title: 'Capture + score', sub: 'every run', color: C.cyan },
      { title: 'Gate + drift', sub: 'threshold + alert', color: C.amber },
      { title: 'PR / alert / canary', sub: 'ship decision', color: C.emerald },
    ],
    deliverables: [
      'Repo wired into real CI (GitHub Actions)',
      'Nightly eval + PR-blocking regression gate',
      'A drift monitor with alerting',
      'A Langfuse/Grafana-style dashboard',
    ],
    skills: ['CI/CD gating', 'online vs offline eval', 'drift detection', 'observability (OTel)', 'canary release'],
  },
];

export default function Addons() {
  const setup = useProgress((s) => s.setup);
  const done = useMemo(() => PROJECTS.filter((p) => setup[`addon:${p.key}`]).length, [setup]);

  return (
    <div className="space-y-6">
      <div className="card flex flex-col gap-5 p-5 sm:flex-row sm:items-center sm:p-6">
        <ProgressRing value={done / PROJECTS.length} size={82} stroke={8} className="stroke-[color:var(--brand)]">
          <div className="text-center"><div className="text-lg font-black">{done}/{PROJECTS.length}</div><div className="text-[10px] uppercase tracking-wide" style={{ color: 'var(--text-faint)' }}>built</div></div>
        </ProgressRing>
        <div className="min-w-0 flex-1">
          <h1 className="flex items-center gap-2 text-2xl font-black"><Sparkles className="text-[color:var(--brand)]" /> Add-on projects</h1>
          <p className="mt-1 text-sm" style={{ color: 'var(--text-dim)' }}>
            Optional, for after you finish the bootcamp. <b>Pick one or two</b> — you don’t need them all. Each is a second,
            <i> different</i> harness that shows range and points at a specific job lane. Same 6-layer skeleton, new system under test.
          </p>
        </div>
      </div>

      {PROJECTS.map((p, i) => (
        <ProjectCard key={p.key} p={p} index={i} />
      ))}

      <div className="flex flex-col items-center gap-2 rounded-2xl border-2 border-dashed p-6 text-center" style={{ borderColor: 'color-mix(in srgb, var(--brand) 40%, var(--border))' }}>
        <p className="max-w-xl text-sm" style={{ color: 'var(--text-dim)' }}>
          Reuse your Phase 5 harness skeleton — swap the driver, environment, and scorers. Shipping even one of these makes your portfolio noticeably deeper than a single-project one.
        </p>
        <Link to="/career" className="btn btn-ghost border" style={{ background: 'var(--bg-card)' }}>Back to Career &amp; Portfolio <ArrowRight size={15} /></Link>
      </div>
    </div>
  );
}

function ProjectCard({ p, index }) {
  const url = useProgress((s) => s.notes[`addonurl:${p.key}`] || '');
  const setNote = useProgress((s) => s.setNote);
  const built = useProgress((s) => !!s.setup[`addon:${p.key}`]);
  const toggle = useProgress((s) => s.toggleSetup);
  const diff = DIFF[p.difficulty];

  return (
    <motion.section
      initial={{ opacity: 0, y: 10 }}
      whileInView={{ opacity: 1, y: 0 }}
      viewport={{ once: true, margin: '-40px' }}
      transition={{ delay: (index % 2) * 0.03 }}
      className="card p-5 sm:p-6"
    >
      <div className="flex flex-wrap items-start gap-3">
        <div className="text-3xl">{p.emoji}</div>
        <div className="min-w-0 flex-1">
          <h2 className="text-lg font-black">{p.title}</h2>
          <div className="mt-1 flex flex-wrap items-center gap-2 text-xs">
            <span className="chip">{p.lane}</span>
            <span className="inline-flex items-center gap-1" style={{ color: 'var(--text-faint)' }}><Clock size={12} /> {p.time}</span>
            <span className="inline-flex items-center gap-1 font-semibold" style={{ color: diff.c }}><Signal size={12} /> {diff.label}</span>
            <span className="rounded-md px-1.5 py-0.5 text-[10px] font-semibold" style={{ background: 'var(--bg-elev)', color: 'var(--text-faint)' }}>{p.builds}</span>
          </div>
        </div>
      </div>

      <p className="mt-3 text-sm font-semibold italic" style={{ color: 'var(--text)' }}>“{p.question}”</p>
      <p className="mt-1 text-sm" style={{ color: 'var(--text-dim)' }}><b className="text-[color:var(--text)]">Why it’s different: </b>{p.different}</p>

      <div className="mt-4">
        <Pipeline id={`addon-${p.key}`} stages={p.stages} />
      </div>

      <div className="mt-4 grid gap-4 md:grid-cols-2">
        <div>
          <div className="mb-1.5 text-xs font-bold uppercase tracking-wider" style={{ color: 'var(--text-faint)' }}>Deliverables</div>
          <ul className="space-y-1.5 text-sm" style={{ color: 'var(--text-dim)' }}>
            {p.deliverables.map((d) => (
              <li key={d} className="flex gap-2"><Check size={15} className="mt-0.5 shrink-0 text-emerald-400" /><span>{d}</span></li>
            ))}
          </ul>
        </div>
        <div>
          <div className="mb-1.5 text-xs font-bold uppercase tracking-wider" style={{ color: 'var(--text-faint)' }}>Key skills you’ll show</div>
          <div className="flex flex-wrap gap-1.5">
            {p.skills.map((s) => (
              <span key={s} className="rounded-lg border px-2 py-1 text-xs font-medium" style={{ background: 'var(--bg-elev)', color: 'var(--text-dim)' }}>{s}</span>
            ))}
          </div>
        </div>
      </div>

      <div className="mt-4">
        <StarterCode kind="addon" id={p.key} />
      </div>

      <div className="mt-4 flex flex-col gap-2.5 border-t pt-4 sm:flex-row sm:items-center" style={{ borderColor: 'var(--border)' }}>
        <button
          onClick={() => toggle(`addon:${p.key}`)}
          className="flex shrink-0 items-center gap-2 rounded-lg border px-3 py-1.5 text-sm font-semibold transition-colors"
          style={{ background: built ? 'var(--brand)' : 'var(--bg-elev)', color: built ? '#fff' : 'var(--text-dim)', borderColor: built ? 'var(--brand)' : 'var(--border)' }}
        >
          <span className="grid h-4 w-4 place-items-center rounded-full border" style={{ borderColor: built ? '#fff' : 'var(--text-faint)' }}>
            {built && <Check size={11} strokeWidth={3} />}
          </span>
          {built ? 'Built it' : 'Mark as built'}
        </button>
        <div className="flex flex-1 items-center gap-1.5 rounded-lg border px-2 py-1.5" style={{ background: 'var(--bg-elev)' }}>
          <Link2 size={13} className="shrink-0" style={{ color: 'var(--text-faint)' }} />
          <input value={url} onChange={(e) => setNote(`addonurl:${p.key}`, e.target.value)} placeholder="Paste your public repo URL" className="w-full bg-transparent text-xs outline-none" />
          {url && <a href={url} target="_blank" rel="noreferrer noopener" className="shrink-0" style={{ color: 'var(--brand)' }}><ExternalLink size={13} /></a>}
        </div>
      </div>
    </motion.section>
  );
}
