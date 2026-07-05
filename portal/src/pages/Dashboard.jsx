import { useMemo } from 'react';
import { Link } from 'react-router-dom';
import { motion } from 'framer-motion';
import { ArrowRight, BookOpen, FlaskConical, HelpCircle, Trophy, Flame, Target, Play, Clapperboard, Layers, Clock, Rocket } from 'lucide-react';
import { useCurriculum } from '../App';
import { useProgress, levelFromXp, XP } from '../store/useProgress';
import { flattenTasks, accentOf } from '../lib/curriculum';
import ProgressRing from '../components/ProgressRing';
import ActivityHeatmap from '../components/ActivityHeatmap';
import TaskRow from '../components/TaskRow';
import { SETUP_IDS } from './GetReady';

export default function Dashboard() {
  const { index } = useCurriculum();
  const completed = useProgress((s) => s.completed);
  const profile = useProgress((s) => s.profile);
  const activeDays = useProgress((s) => s.activeDays);
  const xp = useProgress((s) => s.xp)();
  const streak = useProgress((s) => s.streak)();
  const setup = useProgress((s) => s.setup);
  void activeDays;

  const setupDone = SETUP_IDS.filter((id) => setup[id]).length;
  const setupComplete = setupDone === SETUP_IDS.length;

  const tasks = useMemo(() => flattenTasks(index), [index]);
  const doneCount = tasks.reduce((a, t) => a + (completed[t.id] ? 1 : 0), 0);
  const pct = tasks.length ? doneCount / tasks.length : 0;
  const { level, into, need } = levelFromXp(xp);

  // Next up: first incomplete tasks in curriculum order.
  const upNext = tasks.filter((t) => !completed[t.id]).slice(0, 5);
  const current = upNext[0];

  // Counts by type.
  const byType = useMemo(() => {
    const totals = { read: 0, lab: 0, quiz: 0, capstone: 0 };
    const dones = { read: 0, lab: 0, quiz: 0, capstone: 0 };
    for (const t of tasks) {
      totals[t.type] = (totals[t.type] || 0) + 1;
      if (completed[t.id]) dones[t.type] = (dones[t.type] || 0) + 1;
    }
    return { totals, dones };
  }, [tasks, completed]);

  const hoursTotal = index.phases.reduce((a, p) => a + (p.totalHours || 0), 0);
  const hoursDone = Math.round(hoursTotal * pct);

  return (
    <div className="space-y-6">
      {/* Hero */}
      <motion.section
        initial={{ opacity: 0, y: 10 }}
        animate={{ opacity: 1, y: 0 }}
        transition={{ duration: 0.4 }}
        className="card overflow-hidden p-6 sm:p-8"
      >
        <div className="flex flex-col gap-6 sm:flex-row sm:items-center">
          <div className="flex items-center gap-5">
            <ProgressRing value={pct} size={104} stroke={9} className="stroke-[url(#grad)]">
              <svg width="0" height="0">
                <defs>
                  <linearGradient id="grad" x1="0" y1="0" x2="1" y2="1">
                    <stop offset="0%" stopColor="var(--brand)" />
                    <stop offset="100%" stopColor="var(--brand-2)" />
                  </linearGradient>
                </defs>
              </svg>
              <div className="text-center">
                <div className="text-2xl font-black leading-none">{Math.round(pct * 100)}%</div>
                <div className="text-[10px] uppercase tracking-wide" style={{ color: 'var(--text-faint)' }}>done</div>
              </div>
            </ProgressRing>
            <div>
              <h1 className="text-xl font-black sm:text-2xl">
                {profile?.avatar} {profile?.name}'s journey
              </h1>
              <p className="mt-1 text-sm" style={{ color: 'var(--text-dim)' }}>
                {doneCount} of {tasks.length} tasks · ~{hoursDone}/{Math.round(hoursTotal)}h invested
              </p>
              <div className="mt-3 flex flex-wrap items-center gap-2">
                <span className="chip"><Trophy size={13} /> Level {level}</span>
                <span className="chip" style={{ background: 'color-mix(in srgb, #f97316 14%, transparent)', color: '#fb923c' }}>
                  <Flame size={13} /> {streak}-day streak
                </span>
                <span className="chip" style={{ background: 'color-mix(in srgb, #a78bfa 14%, transparent)', color: '#c4b5fd' }}>
                  {xp} XP
                </span>
              </div>
            </div>
          </div>

          {/* Level progress bar */}
          <div className="sm:ml-auto sm:w-64">
            <div className="mb-1 flex justify-between text-xs" style={{ color: 'var(--text-faint)' }}>
              <span>Level {level}</span>
              <span>{into}/{need} XP</span>
            </div>
            <div className="h-2.5 w-full overflow-hidden rounded-full" style={{ background: 'var(--ring-track)' }}>
              <div
                className="h-full rounded-full"
                style={{ width: `${Math.round((into / need) * 100)}%`, background: 'linear-gradient(90deg, var(--brand), var(--brand-2))', transition: 'width .7s ease' }}
              />
            </div>
            <div className="mt-4 grid grid-cols-4 gap-2">
              <MiniStat icon={<BookOpen size={14} />} d={byType.dones.read} t={byType.totals.read} label="Read" />
              <MiniStat icon={<FlaskConical size={14} />} d={byType.dones.lab} t={byType.totals.lab} label="Labs" />
              <MiniStat icon={<HelpCircle size={14} />} d={byType.dones.quiz} t={byType.totals.quiz} label="Quiz" />
              <MiniStat icon={<Trophy size={14} />} d={byType.dones.capstone} t={byType.totals.capstone} label="Caps" />
            </div>
          </div>
        </div>
      </motion.section>

      {/* Setup nudge — until prerequisites are done */}
      {!setupComplete && (
        <Link
          to="/start"
          className="group flex items-center gap-4 rounded-2xl border-2 border-dashed p-4 transition-colors hover:border-solid"
          style={{ borderColor: 'color-mix(in srgb, var(--brand) 45%, var(--border))', background: 'color-mix(in srgb, var(--brand) 6%, transparent)' }}
        >
          <div className="grid h-11 w-11 shrink-0 place-items-center rounded-xl text-xl" style={{ background: 'color-mix(in srgb, var(--brand) 15%, transparent)' }}>
            <Rocket size={20} className="text-[color:var(--brand)]" />
          </div>
          <div className="min-w-0 flex-1">
            <div className="text-sm font-bold">
              {setupDone === 0 ? 'First: get your machine bootcamp-ready' : `Finish your setup — ${setupDone}/${SETUP_IDS.length} done`}
            </div>
            <div className="text-xs" style={{ color: 'var(--text-dim)' }}>
              Software to install, accounts, API keys &amp; budget — a one-time ~30–45 min checklist.
            </div>
          </div>
          <ArrowRight className="shrink-0 opacity-50 transition-transform group-hover:translate-x-1" />
        </Link>
      )}

      {/* What's inside the bootcamp */}
      <BootcampStats totals={index.totals} />

      {/* Continue + Up next */}
      <div className="grid gap-6 lg:grid-cols-3">
        <section className="lg:col-span-2 space-y-3">
          {current && (
            <Link
              to={current.to}
              className="group relative flex items-center gap-4 overflow-hidden rounded-2xl p-5 text-white"
              style={{ background: 'linear-gradient(120deg, var(--brand), var(--brand-2))' }}
            >
              <div className="grid h-12 w-12 shrink-0 place-items-center rounded-xl bg-white/15 text-2xl backdrop-blur">
                <Play size={22} className="fill-white" />
              </div>
              <div className="min-w-0 flex-1">
                <div className="text-[11px] font-semibold uppercase tracking-wider text-white/70">
                  {doneCount === 0 ? 'Start here' : 'Continue where you left off'}
                </div>
                <div className="truncate text-lg font-bold">{current.title}</div>
                <div className="truncate text-sm text-white/80">
                  {current.emoji} Phase {current.phaseNum} · {current.phaseShort}
                  {current.moduleTitle ? ` — Module ${current.moduleNumber}` : ''}
                </div>
              </div>
              <ArrowRight className="shrink-0 transition-transform group-hover:translate-x-1" />
            </Link>
          )}

          <div className="card p-5">
            <div className="mb-3 flex items-center justify-between">
              <h2 className="flex items-center gap-2 text-sm font-bold">
                <Target size={16} className="text-violet-400" /> Up next
              </h2>
              <span className="text-xs" style={{ color: 'var(--text-faint)' }}>
                What to read, solve &amp; write
              </span>
            </div>
            {upNext.length === 0 ? (
              <div className="py-8 text-center">
                <div className="text-3xl">🎉</div>
                <p className="mt-2 text-sm font-semibold">Every task complete. You built the whole harness.</p>
              </div>
            ) : (
              <div className="space-y-2">
                {upNext.map((t) => (
                  <TaskRow
                    key={t.id}
                    task={t}
                    to={t.to}
                    subtitle={`${t.emoji} P${t.phaseNum} · ${t.phaseShort}${t.moduleTitle ? ` — ${t.moduleTitle}` : ''}`}
                  />
                ))}
              </div>
            )}
          </div>
        </section>

        {/* Activity */}
        <section className="card p-5">
          <h2 className="mb-1 flex items-center gap-2 text-sm font-bold">
            <Flame size={16} className="text-orange-400" /> Activity
          </h2>
          <p className="mb-4 text-xs" style={{ color: 'var(--text-faint)' }}>
            Tasks completed over the last 16 weeks
          </p>
          <ActivityHeatmap completed={completed} />
          <div className="mt-4 grid grid-cols-2 gap-3">
            <FactTile big={`${streak}`} label="day streak 🔥" />
            <FactTile big={`${Object.keys(completed).length}`} label="tasks done ✅" />
          </div>
          <p className="mt-4 text-xs leading-relaxed" style={{ color: 'var(--text-faint)' }}>
            Goal: {profile?.goalPerWeek} h/week. Show up on more days than you skip and the
            harness builds itself.
          </p>
        </section>
      </div>

      {/* Phase map */}
      <section>
        <div className="mb-3 flex items-center justify-between">
          <h2 className="text-lg font-bold">The 9-phase journey</h2>
          <span className="text-xs" style={{ color: 'var(--text-faint)' }}>Tap a phase to dive in</span>
        </div>
        <div className="grid gap-4 sm:grid-cols-2 xl:grid-cols-3">
          {index.phases.map((p, i) => (
            <PhaseCard key={p.num} phase={p} tasks={tasks} completed={completed} idx={i} />
          ))}
        </div>
      </section>
    </div>
  );
}

function BootcampStats({ totals }) {
  if (!totals) return null;
  const items = [
    { icon: Layers, n: totals.phases, label: 'phases', color: 'text-indigo-400', soft: 'bg-indigo-500/12' },
    { icon: BookOpen, n: totals.modules, label: 'modules', color: 'text-sky-400', soft: 'bg-sky-500/12' },
    { icon: FlaskConical, n: totals.labs, label: 'hands-on labs', color: 'text-emerald-400', soft: 'bg-emerald-500/12' },
    { icon: Clapperboard, n: totals.demos, label: 'live demos', color: 'text-rose-400', soft: 'bg-rose-500/12' },
    { icon: HelpCircle, n: totals.quizzes, label: 'quizzes', color: 'text-amber-400', soft: 'bg-amber-500/12' },
    { icon: Trophy, n: totals.capstones, label: 'capstones', color: 'text-orange-400', soft: 'bg-orange-500/12' },
  ];
  return (
    <motion.section
      initial={{ opacity: 0, y: 10 }}
      animate={{ opacity: 1, y: 0 }}
      transition={{ duration: 0.4, delay: 0.05 }}
      className="card p-5 sm:p-6"
    >
      <div className="mb-4 flex items-end justify-between">
        <div>
          <h2 className="text-base font-bold">Inside the bootcamp</h2>
          <p className="text-xs" style={{ color: 'var(--text-faint)' }}>
            Everything waiting for you across the nine phases
          </p>
        </div>
        <span className="hidden items-center gap-1.5 text-sm font-semibold sm:inline-flex" style={{ color: 'var(--text-dim)' }}>
          <Clock size={15} /> ~{Math.round(totals.hours)}h of content
        </span>
      </div>
      <div className="grid grid-cols-3 gap-3 md:grid-cols-6">
        {items.map((it) => (
          <div key={it.label} className="rounded-2xl border p-3 text-center" style={{ background: 'var(--bg-elev)' }}>
            <div className={`mx-auto mb-2 grid h-9 w-9 place-items-center rounded-xl ${it.soft} ${it.color}`}>
              <it.icon size={18} />
            </div>
            <div className="text-2xl font-black tabular-nums leading-none">{it.n}</div>
            <div className="mt-1 text-[11px]" style={{ color: 'var(--text-faint)' }}>{it.label}</div>
          </div>
        ))}
      </div>
    </motion.section>
  );
}

function PhaseCard({ phase, tasks, completed, idx }) {
  const ids = tasks.filter((t) => t.phaseNum === phase.num);
  const done = ids.reduce((a, t) => a + (completed[t.id] ? 1 : 0), 0);
  const pct = ids.length ? done / ids.length : 0;
  const accent = accentOf(phase.accent);
  const complete = pct >= 0.999;
  const started = done > 0;
  return (
    <motion.div
      initial={{ opacity: 0, y: 12 }}
      animate={{ opacity: 1, y: 0 }}
      transition={{ duration: 0.35, delay: idx * 0.04 }}
    >
      <Link to={`/phase/${phase.num}`} className="card group block h-full p-5 transition-all hover:-translate-y-1">
        <div className="flex items-start justify-between">
          <div className="text-3xl">{phase.emoji}</div>
          <ProgressRing value={pct} size={46} stroke={5} className={accent.ring}>
            <span className="text-[10px] font-bold tabular-nums">{Math.round(pct * 100)}%</span>
          </ProgressRing>
        </div>
        <div className="mt-3 text-[11px] font-semibold uppercase tracking-wider" style={{ color: 'var(--text-faint)' }}>
          Phase {phase.num}{complete ? ' · Complete ✅' : started ? ' · In progress' : ''}
        </div>
        <h3 className="mt-0.5 text-base font-bold">{phase.title}</h3>
        <div className="mt-3 flex flex-wrap gap-1.5 text-[11px]" style={{ color: 'var(--text-dim)' }}>
          <Pill>{phase.moduleCount} modules</Pill>
          <Pill>{phase.modules.reduce((a, m) => a + m.counts.lab, 0)} labs</Pill>
          <Pill>~{phase.totalHours}h</Pill>
        </div>
        <div className="mt-3 flex items-center gap-1 text-xs font-semibold" style={{ color: accent.text.includes('text-') ? undefined : undefined }}>
          <span className={accent.text}>{done}/{ids.length} tasks</span>
          <ArrowRight size={14} className="ml-auto opacity-0 transition-all group-hover:translate-x-1 group-hover:opacity-100" />
        </div>
      </Link>
    </motion.div>
  );
}

function Pill({ children }) {
  return (
    <span className="rounded-md px-1.5 py-0.5" style={{ background: 'var(--bg-elev)' }}>
      {children}
    </span>
  );
}

function MiniStat({ icon, d, t, label }) {
  return (
    <div className="rounded-lg border px-2 py-1.5 text-center" style={{ background: 'var(--bg-elev)' }}>
      <div className="flex items-center justify-center gap-1 text-xs font-bold tabular-nums">
        {icon} {d}<span style={{ color: 'var(--text-faint)' }}>/{t}</span>
      </div>
      <div className="text-[10px]" style={{ color: 'var(--text-faint)' }}>{label}</div>
    </div>
  );
}

function FactTile({ big, label }) {
  return (
    <div className="rounded-xl border p-3 text-center" style={{ background: 'var(--bg-elev)' }}>
      <div className="text-2xl font-black tabular-nums">{big}</div>
      <div className="text-[11px]" style={{ color: 'var(--text-faint)' }}>{label}</div>
    </div>
  );
}
