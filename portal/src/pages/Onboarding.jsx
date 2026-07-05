import { useState } from 'react';
import { motion } from 'framer-motion';
import { ArrowRight, Sparkles } from 'lucide-react';
import { useProgress } from '../store/useProgress';

const AVATARS = ['🧪', '🧑‍💻', '👩‍💻', '🥷', '🦾', '🧠', '🚀', '🦉', '🐙', '🦊', '🐺', '⚡'];
const GOALS = [
  { h: 5, label: 'Casual', sub: '5 h / week' },
  { h: 10, label: 'Steady', sub: '10 h / week' },
  { h: 20, label: 'Intense', sub: '20 h / week' },
  { h: 40, label: 'Full-time', sub: '40 h / week' },
];

export default function Onboarding({ index }) {
  const createProfile = useProgress((s) => s.createProfile);
  const [name, setName] = useState('');
  const [avatar, setAvatar] = useState('🧪');
  const [goal, setGoal] = useState(10);

  const t = index.totals || { hours: 0, labs: 0, demos: 0, quizzes: 0, capstones: 0 };
  const totalHours = t.hours;
  const totalLabs = t.labs;

  const submit = (e) => {
    e.preventDefault();
    if (!name.trim()) return;
    createProfile({ name: name.trim(), avatar, goalPerWeek: goal });
  };

  return (
    <div className="app-bg flex min-h-screen items-center justify-center p-4">
      <motion.div
        initial={{ opacity: 0, y: 16 }}
        animate={{ opacity: 1, y: 0 }}
        transition={{ duration: 0.5, ease: [0.22, 1, 0.36, 1] }}
        className="grid w-full max-w-4xl overflow-hidden rounded-3xl card md:grid-cols-2"
      >
        {/* Left: pitch */}
        <div
          className="relative hidden flex-col justify-between p-10 md:flex"
          style={{ background: 'linear-gradient(160deg, var(--brand), var(--brand-2))' }}
        >
          <div>
            <div className="text-4xl">🧪</div>
            <h1 className="mt-6 text-3xl font-black leading-tight text-white">
              QA&nbsp;AI Harness Bootcamp
            </h1>
            <p className="mt-3 text-sm leading-relaxed text-white/85">
              Become the QA engineer who builds test harnesses for AI, LLM, and agent
              systems. Nine phases. One portfolio that gets you hired.
            </p>
          </div>
          <div className="grid grid-cols-3 gap-y-5 text-white">
            <Stat n={index.phases.length} l="phases" />
            <Stat n={totalLabs} l="hands-on labs" />
            <Stat n={t.demos} l="live demos" />
            <Stat n={t.quizzes} l="quizzes" />
            <Stat n={t.capstones} l="capstones" />
            <Stat n={`${Math.round(totalHours)}h`} l="of content" />
          </div>
        </div>

        {/* Right: form */}
        <form onSubmit={submit} className="p-8 sm:p-10">
          <div className="chip">
            <Sparkles size={13} /> Set up your profile
          </div>
          <h2 className="mt-4 text-2xl font-bold">Welcome, future AI QA engineer</h2>
          <p className="mt-1 text-sm" style={{ color: 'var(--text-dim)' }}>
            Your progress is saved privately in this browser. No account needed.
          </p>

          <label className="mt-6 block text-sm font-semibold">What should we call you?</label>
          <input
            autoFocus
            value={name}
            onChange={(e) => setName(e.target.value)}
            placeholder="e.g. Mehmet"
            className="mt-2 w-full rounded-xl border bg-transparent px-4 py-3 text-sm outline-none focus:ring-2"
            style={{ background: 'var(--bg-elev)', '--tw-ring-color': 'var(--brand)' }}
          />

          <label className="mt-5 block text-sm font-semibold">Pick an avatar</label>
          <div className="mt-2 flex flex-wrap gap-2">
            {AVATARS.map((a) => (
              <button
                type="button"
                key={a}
                onClick={() => setAvatar(a)}
                className={`grid h-11 w-11 place-items-center rounded-xl border text-xl transition-all ${
                  avatar === a ? 'scale-110 ring-2' : 'opacity-70 hover:opacity-100'
                }`}
                style={{
                  background: 'var(--bg-elev)',
                  '--tw-ring-color': 'var(--brand)',
                  borderColor: avatar === a ? 'var(--brand)' : 'var(--border)',
                }}
              >
                {a}
              </button>
            ))}
          </div>

          <label className="mt-5 block text-sm font-semibold">Weekly pace</label>
          <div className="mt-2 grid grid-cols-4 gap-2">
            {GOALS.map((g) => (
              <button
                type="button"
                key={g.h}
                onClick={() => setGoal(g.h)}
                className={`rounded-xl border px-2 py-2.5 text-center transition-all ${
                  goal === g.h ? 'ring-2' : 'opacity-70 hover:opacity-100'
                }`}
                style={{
                  background: 'var(--bg-elev)',
                  '--tw-ring-color': 'var(--brand)',
                  borderColor: goal === g.h ? 'var(--brand)' : 'var(--border)',
                }}
              >
                <div className="text-sm font-bold">{g.label}</div>
                <div className="text-[11px]" style={{ color: 'var(--text-faint)' }}>
                  {g.sub}
                </div>
              </button>
            ))}
          </div>

          <button type="submit" disabled={!name.trim()} className="btn btn-primary mt-7 w-full py-3">
            Start the bootcamp <ArrowRight size={16} />
          </button>
        </form>
      </motion.div>
    </div>
  );
}

function Stat({ n, l }) {
  return (
    <div>
      <div className="text-2xl font-black">{n}</div>
      <div className="text-[11px] uppercase tracking-wide text-white/70">{l}</div>
    </div>
  );
}
