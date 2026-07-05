import { useEffect, useMemo, useState } from 'react';
import { motion } from 'framer-motion';
import { BookMarked, Search, Check, Lightbulb, HelpCircle } from 'lucide-react';
import { loadGlossary, accentOf } from '../lib/curriculum';
import { useProgress } from '../store/useProgress';
import ProgressRing from '../components/ProgressRing';

const PHASE_META = {
  0: { emoji: '🧬', accent: 'sky' }, 1: { emoji: '🛠️', accent: 'violet' }, 2: { emoji: '🔬', accent: 'emerald' },
  3: { emoji: '⚙️', accent: 'amber' }, 4: { emoji: '🎥', accent: 'rose' }, 5: { emoji: '🏗️', accent: 'orange' },
  6: { emoji: '🏭', accent: 'cyan' }, 7: { emoji: '🧪', accent: 'fuchsia' }, 8: { emoji: '🚀', accent: 'lime' },
};

export default function Glossary() {
  const [data, setData] = useState(null);
  const [q, setQ] = useState('');
  const notes = useProgress((s) => s.notes);
  const setup = useProgress((s) => s.setup);

  useEffect(() => { loadGlossary().then(setData); }, []);

  const allTerms = useMemo(() => (data ? data.phases.flatMap((p) => p.terms) : []), [data]);
  const gotCount = allTerms.filter((t) => setup[`gd:${t.slug}`]).length;
  const total = allTerms.length;

  const query = q.trim().toLowerCase();
  const phases = useMemo(() => {
    if (!data) return [];
    if (!query) return data.phases;
    return data.phases
      .map((p) => ({ ...p, terms: p.terms.filter((t) => t.term.toLowerCase().includes(query)) }))
      .filter((p) => p.terms.length > 0);
  }, [data, query]);

  if (!data) return <div className="skeleton h-64 w-full rounded-2xl" />;

  return (
    <div className="space-y-6">
      <div className="card flex flex-col gap-5 p-5 sm:flex-row sm:items-center sm:p-6">
        <ProgressRing value={total ? gotCount / total : 0} size={84} stroke={8} className="stroke-[color:var(--brand)]">
          <div className="text-center"><div className="text-lg font-black">{gotCount}/{total}</div><div className="text-[10px] uppercase tracking-wide" style={{ color: 'var(--text-faint)' }}>got it</div></div>
        </ProgressRing>
        <div className="min-w-0 flex-1">
          <h1 className="flex items-center gap-2 text-2xl font-black"><BookMarked className="text-[color:var(--brand)]" /> Glossary</h1>
          <p className="mt-1 text-sm" style={{ color: 'var(--text-dim)' }}>
            Write each term <b>in your own words</b> — ideally with the automation analogy that made it click. Phrasing it
            yourself is the learning. Mark <b>Got it</b> when you can explain it without notes; your real exit criterion for a
            phase is zero <span className="font-mono">?</span> marks.
          </p>
        </div>
      </div>

      <div className="sticky top-16 z-10 flex items-center gap-2 rounded-xl border px-3 py-2 backdrop-blur-md" style={{ background: 'color-mix(in srgb, var(--bg-elev) 85%, transparent)' }}>
        <Search size={16} style={{ color: 'var(--text-faint)' }} />
        <input value={q} onChange={(e) => setQ(e.target.value)} placeholder="Search terms…" className="w-full bg-transparent text-sm outline-none" />
        {q && <button onClick={() => setQ('')} className="text-xs" style={{ color: 'var(--text-faint)' }}>clear</button>}
      </div>

      {phases.map((p) => {
        const meta = PHASE_META[p.num] || { emoji: '📘', accent: 'slate' };
        const accent = accentOf(meta.accent);
        return (
          <section key={p.num}>
            <h2 className="mb-2 flex items-center gap-2 text-sm font-bold">
              <span className="text-lg">{meta.emoji}</span> Phase {p.num} · {p.title}
              <span className="text-xs font-normal" style={{ color: 'var(--text-faint)' }}>({p.terms.length})</span>
            </h2>
            <div className="grid gap-2.5 md:grid-cols-2">
              {p.terms.map((t) => <TermCard key={t.slug} term={t} accent={accent} />)}
            </div>
          </section>
        );
      })}

      {phases.length === 0 && (
        <div className="card p-10 text-center text-sm" style={{ color: 'var(--text-dim)' }}>No terms match “{q}”.</div>
      )}
    </div>
  );
}

function TermCard({ term, accent }) {
  const def = useProgress((s) => s.notes[`gloss:${term.slug}`] || '');
  const setNote = useProgress((s) => s.setNote);
  const got = useProgress((s) => !!s.setup[`gd:${term.slug}`]);
  const toggleSetup = useProgress((s) => s.toggleSetup);
  const [showExample, setShowExample] = useState(false);

  const unclear = !got && !def.trim();

  return (
    <motion.div
      initial={{ opacity: 0, y: 6 }}
      animate={{ opacity: 1, y: 0 }}
      className="card flex flex-col gap-2 p-3.5"
      style={{ borderColor: got ? 'color-mix(in srgb, var(--brand) 40%, var(--border))' : 'var(--border)' }}
    >
      <div className="flex items-start gap-2">
        <div className="min-w-0 flex-1">
          <div className="flex items-center gap-2">
            <span className="font-bold">{term.term}</span>
            {unclear && <span title="Not yet explained" className="text-amber-400"><HelpCircle size={14} /></span>}
          </div>
        </div>
        <button
          onClick={() => toggleSetup(`gd:${term.slug}`)}
          className="flex shrink-0 items-center gap-1 rounded-lg border px-2 py-1 text-[11px] font-semibold transition-colors"
          style={{ background: got ? 'var(--brand)' : 'var(--bg-elev)', color: got ? '#fff' : 'var(--text-dim)', borderColor: got ? 'var(--brand)' : 'var(--border)' }}
        >
          <Check size={12} /> {got ? 'Got it' : 'Mark'}
        </button>
      </div>

      <textarea
        value={def}
        onChange={(e) => setNote(`gloss:${term.slug}`, e.target.value)}
        placeholder="Your definition + automation analogy…"
        rows={2}
        className="w-full resize-y rounded-lg border bg-transparent p-2 text-xs leading-relaxed outline-none focus:ring-1"
        style={{ background: 'var(--bg-elev)', '--tw-ring-color': 'var(--brand)' }}
      />

      {term.example && (
        <div>
          <button onClick={() => setShowExample((v) => !v)} className="inline-flex items-center gap-1 text-[11px] font-semibold" style={{ color: 'var(--text-faint)' }}>
            <Lightbulb size={12} /> {showExample ? 'Hide example' : 'Show an example'}
          </button>
          {showExample && (
            <p className="mt-1 rounded-lg border p-2 text-xs italic" style={{ background: 'var(--bg-elev)', color: 'var(--text-dim)' }}>
              {term.example}
            </p>
          )}
        </div>
      )}
    </motion.div>
  );
}
