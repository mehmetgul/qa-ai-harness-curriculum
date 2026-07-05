import { useEffect, useState } from 'react';
import { Link, useParams } from 'react-router-dom';
import { motion } from 'framer-motion';
import { ArrowLeft, ArrowRight, BookOpen, Clock, FlaskConical, HelpCircle, Trophy, CheckCircle2, ListChecks } from 'lucide-react';
import { loadPhase, accentOf } from '../lib/curriculum';
import { useProgress } from '../store/useProgress';
import ProgressRing from '../components/ProgressRing';
import Markdown from '../components/Markdown';
import StarterCode from '../components/StarterCode';

export default function PhaseView() {
  const { num } = useParams();
  const [phase, setPhase] = useState(null);
  const completed = useProgress((s) => s.completed);
  const toggle = useProgress((s) => s.toggleTask);

  useEffect(() => {
    setPhase(null);
    loadPhase(num).then(setPhase);
    window.scrollTo(0, 0);
  }, [num]);

  if (!phase) return <PhaseSkeleton />;

  const accent = accentOf(phase.accent);

  const moduleProgress = (m) => {
    const ids = [`${m.id}:read`, ...m.tasks.map((t) => t.id)];
    const done = ids.reduce((a, id) => a + (completed[id] ? 1 : 0), 0);
    return { done, total: ids.length, pct: ids.length ? done / ids.length : 0 };
  };

  const allIds = [];
  for (const m of phase.modules) {
    allIds.push(`${m.id}:read`, ...m.tasks.map((t) => t.id));
  }
  if (phase.capstone) allIds.push(`p${phase.num}:capstone`);
  const done = allIds.reduce((a, id) => a + (completed[id] ? 1 : 0), 0);
  const pct = allIds.length ? done / allIds.length : 0;

  return (
    <div className="space-y-6">
      <Link to="/" className="btn btn-ghost -ml-2 !px-2 text-sm">
        <ArrowLeft size={16} /> Dashboard
      </Link>

      {/* Phase header */}
      <motion.div initial={{ opacity: 0, y: 8 }} animate={{ opacity: 1, y: 0 }} className={`card overflow-hidden`}>
        <div className={`bg-gradient-to-r ${accent.grad} p-6 sm:p-8`}>
          <div className="flex items-center gap-5 text-white">
            <div className="text-5xl">{phase.emoji}</div>
            <div className="min-w-0 flex-1">
              <div className="text-xs font-bold uppercase tracking-wider text-white/80">Phase {phase.num}</div>
              <h1 className="text-2xl font-black sm:text-3xl">{phase.title}</h1>
              <div className="mt-2 flex flex-wrap gap-3 text-sm text-white/90">
                <span className="inline-flex items-center gap-1"><Clock size={14} /> ~{phase.totalHours}h</span>
                <span className="inline-flex items-center gap-1"><BookOpen size={14} /> {phase.modules.length} modules</span>
                <span className="inline-flex items-center gap-1"><FlaskConical size={14} /> {phase.modules.reduce((a, m) => a + m.counts.lab, 0)} labs</span>
              </div>
            </div>
            <div className="hidden sm:block">
              <ProgressRing value={pct} size={84} stroke={8} className="stroke-white">
                <div className="text-center text-white">
                  <div className="text-xl font-black">{Math.round(pct * 100)}%</div>
                </div>
              </ProgressRing>
            </div>
          </div>
        </div>
        {phase.welcome && (
          <div className="p-6 sm:p-8">
            <Markdown source={phase.welcome} />
          </div>
        )}
      </motion.div>

      {/* Modules */}
      <div>
        <h2 className="mb-3 text-lg font-bold">Modules</h2>
        <div className="space-y-3">
          {phase.modules.map((m, i) => {
            const mp = moduleProgress(m);
            const mid = m.id.split(':')[1];
            const complete = mp.pct >= 0.999;
            return (
              <motion.div
                key={m.id}
                initial={{ opacity: 0, y: 8 }}
                animate={{ opacity: 1, y: 0 }}
                transition={{ delay: i * 0.03 }}
              >
                <Link
                  to={`/phase/${phase.num}/module/${mid}`}
                  className="card group flex items-center gap-4 p-4 transition-all hover:-translate-y-0.5 hover:border-[color:var(--brand)]"
                >
                  <div className="relative">
                    <ProgressRing value={mp.pct} size={52} stroke={5} className={accent.ring}>
                      <span className="text-sm font-bold">{m.number}</span>
                    </ProgressRing>
                  </div>
                  <div className="min-w-0 flex-1">
                    <div className="flex items-center gap-2">
                      <h3 className={`truncate font-semibold ${complete ? 'opacity-70' : ''}`}>{m.title}</h3>
                      {complete && <CheckCircle2 size={16} className={accent.text} />}
                    </div>
                    <div className="mt-1 flex flex-wrap items-center gap-2 text-xs" style={{ color: 'var(--text-faint)' }}>
                      {m.estMinutes != null && <span className="inline-flex items-center gap-1"><Clock size={12} /> ~{fmtMin(m.estMinutes)}</span>}
                      {m.counts.lab > 0 && <span className="inline-flex items-center gap-1"><FlaskConical size={12} /> {m.counts.lab} lab{m.counts.lab > 1 ? 's' : ''}</span>}
                      {m.counts.quiz > 0 && <span className="inline-flex items-center gap-1"><HelpCircle size={12} /> {m.counts.quiz} quiz</span>}
                      <span>· {mp.done}/{mp.total} done</span>
                    </div>
                  </div>
                  <ArrowRight size={18} className="shrink-0 opacity-30 transition-all group-hover:translate-x-1 group-hover:opacity-100" />
                </Link>
              </motion.div>
            );
          })}
        </div>
      </div>

      {/* Starter code + reference solution (zip downloads) */}
      <StarterCode kind="phase" id={phase.num} accentText={accent.text} />

      {/* Capstone */}
      {phase.capstone && (
        <Link
          to={`/phase/${phase.num}/capstone`}
          className="card group flex items-center gap-4 border-2 p-5 transition-all hover:-translate-y-0.5"
          style={{ borderColor: 'color-mix(in srgb, #f97316 40%, var(--border))' }}
        >
          <div className="grid h-14 w-14 shrink-0 place-items-center rounded-2xl bg-orange-500/15 text-3xl">🏆</div>
          <div className="min-w-0 flex-1">
            <div className="text-[11px] font-bold uppercase tracking-wider text-orange-400">Capstone project</div>
            <h3 className="truncate font-bold">{phase.capstone.title.replace(/^Phase \d+ Capstone\s*[—-]\s*/i, '').replace(/^Capstone\s*[—-]\s*/i, '')}</h3>
            <p className="text-xs" style={{ color: 'var(--text-faint)' }}>The portfolio piece for this phase — ship it publicly.</p>
          </div>
          {completed[`p${phase.num}:capstone`] ? (
            <CheckCircle2 className="text-orange-400" />
          ) : (
            <ArrowRight className="shrink-0 opacity-40 transition-all group-hover:translate-x-1" />
          )}
        </Link>
      )}

      {/* Ready-for-next-phase checklist */}
      {phase.checklist && phase.checklist.items.length > 0 && (
        <div className="card p-5 sm:p-6">
          <h2 className="flex items-center gap-2 text-base font-bold">
            <ListChecks size={18} className={accent.text} /> {phase.checklist.title}
          </h2>
          <p className="mt-1 text-sm" style={{ color: 'var(--text-dim)' }}>
            Be honest — tick these only when they're truly true. This is your gate to Phase {phase.num + 1}.
          </p>
          <div className="mt-4 space-y-2">
            {phase.checklist.items.map((it) => {
              const isDone = !!completed[it.id];
              return (
                <button
                  key={it.id}
                  onClick={() => toggle(it.id, 'checklist')}
                  className="flex w-full items-start gap-3 rounded-xl border px-3 py-2.5 text-left transition-colors hover:border-[color:var(--brand)]"
                  style={{ background: 'var(--bg-elev)' }}
                >
                  <span
                    className="mt-0.5 grid h-5 w-5 shrink-0 place-items-center rounded-md border-2"
                    style={{ background: isDone ? 'var(--brand)' : 'transparent', borderColor: isDone ? 'var(--brand)' : 'var(--border)' }}
                  >
                    {isDone && <CheckCircle2 size={13} className="text-white" />}
                  </span>
                  <span className={`text-sm ${isDone ? 'line-through opacity-60' : ''}`}>{it.text}</span>
                </button>
              );
            })}
          </div>
        </div>
      )}

      {/* Prev / next phase nav */}
      <div className="flex items-center justify-between pt-2">
        {phase.num > 0 ? (
          <Link to={`/phase/${phase.num - 1}`} className="btn btn-ghost border" style={{ background: 'var(--bg-card)' }}>
            <ArrowLeft size={16} /> Phase {phase.num - 1}
          </Link>
        ) : <span />}
        {phase.num < 8 && (
          <Link to={`/phase/${phase.num + 1}`} className="btn btn-ghost border" style={{ background: 'var(--bg-card)' }}>
            Phase {phase.num + 1} <ArrowRight size={16} />
          </Link>
        )}
      </div>
    </div>
  );
}

function fmtMin(min) {
  if (min >= 60) {
    const h = min / 60;
    return Number.isInteger(h) ? `${h}h` : `${h.toFixed(1)}h`;
  }
  return `${min}min`;
}

function PhaseSkeleton() {
  return (
    <div className="space-y-6">
      <div className="skeleton h-6 w-28 rounded-lg" />
      <div className="skeleton h-48 w-full rounded-2xl" />
      <div className="space-y-3">
        {[...Array(5)].map((_, i) => (
          <div key={i} className="skeleton h-20 w-full rounded-2xl" />
        ))}
      </div>
    </div>
  );
}
