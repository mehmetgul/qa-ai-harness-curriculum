import { useEffect, useMemo, useState } from 'react';
import { Link, useParams, useNavigate } from 'react-router-dom';
import { motion } from 'framer-motion';
import { ArrowLeft, ArrowRight, Check, CheckCircle2, StickyNote, PartyPopper } from 'lucide-react';
import { loadPhase, accentOf, resolveSavePath } from '../lib/curriculum';
import { useProgress, XP } from '../store/useProgress';
import { TASK_META } from '../components/TaskIcon';
import ProgressRing from '../components/ProgressRing';
import Markdown from '../components/Markdown';
import QuizBlock from '../components/QuizBlock';
import LabBlock from '../components/LabBlock';
import { NotebookField } from '../components/Notebook';

export default function ModuleView({ capstone = false }) {
  const { num, mid } = useParams();
  const navigate = useNavigate();
  const [phase, setPhase] = useState(null);
  const completed = useProgress((s) => s.completed);
  const setLast = useProgress((s) => s.setLast);

  useEffect(() => {
    setPhase(null);
    loadPhase(num).then(setPhase);
    window.scrollTo(0, 0);
  }, [num, mid, capstone]);

  const module = useMemo(() => {
    if (!phase) return null;
    if (capstone) return null;
    return phase.modules.find((m) => m.id.split(':')[1] === mid);
  }, [phase, mid, capstone]);

  // Record last-visited for "continue" on the dashboard.
  useEffect(() => {
    if (!phase) return;
    const label = capstone ? phase.capstone?.title : module?.title;
    if (label) {
      setLast({
        phase: Number(num),
        to: capstone ? `/phase/${num}/capstone` : `/phase/${num}/module/${mid}`,
        label,
      });
    }
  }, [phase, module, capstone, num, mid, setLast]);

  if (!phase) return <ModuleSkeleton />;

  const accent = accentOf(phase.accent);

  // Build the render blocks + task list for this view.
  let title, blocks, tasks, readTask, moduleNumber;
  if (capstone) {
    title = phase.capstone.title;
    blocks = [{ kind: 'md', md: phase.capstone.body }];
    readTask = null;
    moduleNumber = 0;
    tasks = [{ id: `p${phase.num}:capstone`, type: 'capstone', title: 'Complete & ship the capstone', savePath: `phase-${phase.num}/capstone-notes.md` }];
  } else if (module) {
    title = module.title;
    blocks = module.blocks || [];
    moduleNumber = module.number;
    readTask = { id: `${module.id}:read`, type: 'read', title: 'Mark module as read' };
    tasks = module.tasks;
  } else {
    return (
      <div className="card p-8 text-center">
        <p>Module not found.</p>
        <Link to={`/phase/${num}`} className="btn btn-primary mt-4">Back to phase</Link>
      </div>
    );
  }

  const allTaskIds = [...(readTask ? [readTask.id] : []), ...tasks.map((t) => t.id)];
  const doneN = allTaskIds.reduce((a, id) => a + (completed[id] ? 1 : 0), 0);
  const pct = allTaskIds.length ? doneN / allTaskIds.length : 0;
  const allDone = doneN === allTaskIds.length;

  // Prev/next module navigation within the phase.
  const modIndex = module ? phase.modules.findIndex((m) => m.id === module.id) : -1;
  const prev = module && modIndex > 0 ? phase.modules[modIndex - 1] : null;
  const next = module && modIndex < phase.modules.length - 1 ? phase.modules[modIndex + 1] : null;
  const nextIsCapstone = module && modIndex === phase.modules.length - 1 && phase.capstone;

  return (
    <div className="space-y-5">
      {/* Breadcrumb */}
      <div className="flex items-center gap-1.5 text-sm" style={{ color: 'var(--text-faint)' }}>
        <Link to="/" className="hover:underline">Dashboard</Link>
        <span>/</span>
        <Link to={`/phase/${num}`} className="hover:underline">{phase.emoji} Phase {phase.num}</Link>
        <span>/</span>
        <span className="truncate" style={{ color: 'var(--text-dim)' }}>{capstone ? 'Capstone' : `Module ${module.number}`}</span>
      </div>

      <div className="grid gap-6 lg:grid-cols-[1fr_320px]">
        {/* Reading column */}
        <div className="min-w-0 space-y-5">
          <motion.div initial={{ opacity: 0, y: 8 }} animate={{ opacity: 1, y: 0 }}>
            <div className="flex items-start gap-4">
              {!capstone && (
                <div className={`grid h-12 w-12 shrink-0 place-items-center rounded-2xl bg-gradient-to-br ${accent.grad} text-lg font-black text-white`}>
                  {module.number}
                </div>
              )}
              {capstone && <div className="text-4xl">🏆</div>}
              <div className="min-w-0">
                <div className="text-[11px] font-bold uppercase tracking-wider" style={{ color: 'var(--text-faint)' }}>
                  {capstone ? 'Capstone Project' : `Phase ${phase.num} · Module ${module.number}`}
                </div>
                <h1 className="text-2xl font-black leading-tight">{cleanTitle(title)}</h1>
              </div>
            </div>
          </motion.div>

          <div className="card p-6 sm:p-8">
            {blocks.map((b, i) =>
              b.kind === 'quiz' ? (
                <QuizBlock key={i} quiz={b} />
              ) : b.kind === 'lab' ? (
                <LabBlock key={i} block={b} />
              ) : (
                <Markdown key={i} source={b.md} />
              ),
            )}
          </div>

          {/* Completion banner */}
          {allDone && (
            <motion.div
              initial={{ opacity: 0, scale: 0.96 }}
              animate={{ opacity: 1, scale: 1 }}
              className="flex items-center gap-3 rounded-2xl border-2 p-5"
              style={{ borderColor: 'color-mix(in srgb, var(--brand) 45%, var(--border))', background: 'color-mix(in srgb, var(--brand) 8%, transparent)' }}
            >
              <PartyPopper className={accent.text} />
              <div className="flex-1">
                <div className="font-bold">{capstone ? 'Capstone shipped!' : 'Module complete!'}</div>
                <div className="text-sm" style={{ color: 'var(--text-dim)' }}>Nice work. On to the next one.</div>
              </div>
            </motion.div>
          )}

          {/* Prev / Next */}
          <div className="flex items-center justify-between gap-3 pt-1">
            {prev ? (
              <Link to={`/phase/${num}/module/${prev.id.split(':')[1]}`} className="btn btn-ghost border" style={{ background: 'var(--bg-card)' }}>
                <ArrowLeft size={16} /> <span className="hidden sm:inline">Module {prev.number}</span><span className="sm:hidden">Prev</span>
              </Link>
            ) : (
              <Link to={`/phase/${num}`} className="btn btn-ghost border" style={{ background: 'var(--bg-card)' }}>
                <ArrowLeft size={16} /> Phase overview
              </Link>
            )}
            {next ? (
              <Link to={`/phase/${num}/module/${next.id.split(':')[1]}`} className="btn btn-primary">
                <span className="hidden sm:inline">Module {next.number}: {truncate(next.title, 22)}</span>
                <span className="sm:hidden">Next</span> <ArrowRight size={16} />
              </Link>
            ) : nextIsCapstone ? (
              <Link to={`/phase/${num}/capstone`} className="btn btn-primary">🏆 Capstone <ArrowRight size={16} /></Link>
            ) : (
              <Link to={`/phase/${Number(num) + 1}`} className="btn btn-primary">Next phase <ArrowRight size={16} /></Link>
            )}
          </div>
        </div>

        {/* Task rail */}
        <aside className="lg:sticky lg:top-24 lg:self-start">
          <div className="card p-4">
            <div className="mb-3 flex items-center justify-between">
              <h2 className="text-sm font-bold">Your tasks</h2>
              <ProgressRing value={pct} size={38} stroke={4} className={accent.ring}>
                <span className="text-[9px] font-bold">{Math.round(pct * 100)}%</span>
              </ProgressRing>
            </div>
            <div className="space-y-2">
              {readTask && <TaskCard task={readTask} phaseNum={phase.num} moduleNumber={moduleNumber} />}
              {tasks.map((t) => (
                <TaskCard key={t.id} task={t} phaseNum={phase.num} moduleNumber={moduleNumber} />
              ))}
            </div>
            <div className="mt-3 border-t pt-3 text-[11px]" style={{ color: 'var(--text-faint)' }}>
              Tick each as you go. Reading earns XP; labs and the capstone earn the most.
            </div>
          </div>
        </aside>
      </div>
    </div>
  );
}

function TaskCard({ task, phaseNum, moduleNumber }) {
  const done = useProgress((s) => !!s.completed[task.id]);
  const toggle = useProgress((s) => s.toggleTask);
  const note = useProgress((s) => s.notes[task.id] || '');
  const [showNote, setShowNote] = useState(false);
  const meta = TASK_META[task.type] || TASK_META.read;
  const { Icon } = meta;

  // The capstone leads with its notebook; labs have their editor inline in the
  // lesson (we just link to it); reads/quizzes keep an opt-in note here.
  const isLab = task.type === 'lab';
  const notebookFirst = task.type === 'capstone';
  const savePath = resolveSavePath(task, phaseNum, moduleNumber);
  const open = notebookFirst || (!isLab && (showNote || !!note));
  const placeholder =
    task.type === 'quiz' ? 'Your answers / what you got wrong…'
    : task.type === 'read' ? 'Key takeaways from this module…'
    : 'Write your notes here…';

  const jumpToLab = () => {
    const el = document.getElementById(task.id);
    if (el) el.scrollIntoView({ behavior: 'smooth', block: 'center' });
  };

  return (
    <div className="rounded-xl border" style={{ background: 'var(--bg-elev)', borderColor: done ? 'color-mix(in srgb, var(--brand) 40%, var(--border))' : 'var(--border)' }}>
      <div className="flex items-start gap-2.5 p-2.5">
        <button
          onClick={() => toggle(task.id, task.type)}
          className="mt-0.5 grid h-6 w-6 shrink-0 place-items-center rounded-full border-2 transition-transform hover:scale-110"
          style={{ background: done ? 'var(--brand)' : 'transparent', borderColor: done ? 'var(--brand)' : 'var(--border)' }}
          title={done ? 'Undo' : 'Mark complete'}
        >
          {done && <Check size={13} className="text-white" strokeWidth={3} />}
        </button>
        <div className="min-w-0 flex-1">
          <div className="flex items-center gap-1.5">
            <Icon size={13} className={meta.color} />
            <span className="text-[10px] font-bold uppercase tracking-wide" style={{ color: 'var(--text-faint)' }}>{meta.label}</span>
            <span className="ml-auto text-[10px] font-semibold text-violet-400">+{XP[task.type]}</span>
          </div>
          <div className={`mt-0.5 text-xs font-medium leading-snug ${done ? 'line-through opacity-60' : ''}`}>{task.title}</div>
          {isLab ? (
            <button
              onClick={jumpToLab}
              className="mt-1 inline-flex items-center gap-1 text-[10px] font-semibold"
              style={{ color: note ? 'var(--brand)' : 'var(--text-faint)' }}
            >
              <StickyNote size={11} /> {note ? 'Notebook started ↓' : 'Open workspace ↓'}
            </button>
          ) : !notebookFirst ? (
            <button
              onClick={() => setShowNote((v) => !v)}
              className="mt-1 inline-flex items-center gap-1 text-[10px] font-semibold"
              style={{ color: note ? 'var(--brand)' : 'var(--text-faint)' }}
            >
              <StickyNote size={11} /> {note ? 'Notebook' : showNote ? 'Hide notebook' : 'Open notebook'}
            </button>
          ) : null}
        </div>
      </div>
      {open && (
        <div className="px-2.5 pb-2.5">
          <NotebookField taskId={task.id} savePath={savePath} placeholder={placeholder} />
        </div>
      )}
    </div>
  );
}

function cleanTitle(t) {
  return t
    .replace(/^Phase \d+ Capstone\s*[—-]\s*/i, '')
    .replace(/^🏆\s*/, '')
    .replace(/\s*\(~?[^)]*\)\s*$/, '')
    .trim();
}
function truncate(s, n) {
  return s.length > n ? s.slice(0, n - 1) + '…' : s;
}

function ModuleSkeleton() {
  return (
    <div className="grid gap-6 lg:grid-cols-[1fr_320px]">
      <div className="space-y-4">
        <div className="skeleton h-10 w-2/3 rounded-lg" />
        <div className="skeleton h-96 w-full rounded-2xl" />
      </div>
      <div className="skeleton h-64 w-full rounded-2xl" />
    </div>
  );
}
