import { useEffect, useMemo, useState } from 'react';
import { Link } from 'react-router-dom';
import { motion, AnimatePresence } from 'framer-motion';
import { Briefcase, Trophy, Link2, ExternalLink, Check, Lightbulb, MessagesSquare, Target } from 'lucide-react';
import { useCurriculum } from '../App';
import { loadCareer } from '../lib/curriculum';
import { useProgress } from '../store/useProgress';
import ProgressRing from '../components/ProgressRing';

export default function Career() {
  const { index } = useCurriculum();
  const [career, setCareer] = useState(null);
  const notes = useProgress((s) => s.notes);
  const setup = useProgress((s) => s.setup);

  useEffect(() => { loadCareer().then(setCareer); }, []);

  const capstones = index.phases.filter((p) => p.hasCapstone);
  const shipped = capstones.filter((p) => setup[`capdone:p${p.num}`]).length;

  return (
    <div className="space-y-6">
      {/* Hero */}
      <div className="card flex flex-col gap-5 p-5 sm:flex-row sm:items-center sm:p-6">
        <ProgressRing value={capstones.length ? shipped / capstones.length : 0} size={84} stroke={8} className="stroke-orange-400">
          <div className="text-center"><div className="text-lg font-black">{shipped}/{capstones.length}</div><div className="text-[10px] uppercase tracking-wide" style={{ color: 'var(--text-faint)' }}>shipped</div></div>
        </ProgressRing>
        <div className="min-w-0 flex-1">
          <h1 className="flex items-center gap-2 text-2xl font-black"><Briefcase className="text-[color:var(--brand)]" /> Career &amp; Portfolio</h1>
          <p className="mt-1 text-sm" style={{ color: 'var(--text-dim)' }}>
            Your qualification <b>is</b> your portfolio. Each phase produces a public artifact; each artifact answers an
            interview question. Ship the capstones, paste their URLs, and rehearse the answers below. When every row has a
            link, you're ready to apply.
          </p>
        </div>
      </div>

      {/* Capstone portfolio tracker */}
      <section>
        <h2 className="mb-2 flex items-center gap-2 text-lg font-bold"><Trophy size={18} className="text-orange-400" /> Your capstone portfolio</h2>
        <div className="grid gap-2.5">
          {capstones.map((p) => (
            <PortfolioRow
              key={p.num}
              done={!!setup[`capdone:p${p.num}`]}
              onToggle={() => useProgress.getState().toggleSetup(`capdone:p${p.num}`)}
              emoji={p.emoji}
              title={cleanCap(p.capstoneTitle) || `Phase ${p.num} capstone`}
              sub={`Phase ${p.num} · ${p.short}`}
              value={notes[`portfolio:p${p.num}`] || ''}
              onChange={(v) => useProgress.getState().setNote(`portfolio:p${p.num}`, v)}
              to={`/phase/${p.num}/capstone`}
            />
          ))}
        </div>
      </section>

      {/* Artifact map */}
      {career?.artifactMap?.length > 0 && (
        <section className="card p-5 sm:p-6">
          <h2 className="flex items-center gap-2 text-lg font-bold"><Target size={18} className="text-[color:var(--brand)]" /> The artifact map</h2>
          <p className="mt-1 text-sm" style={{ color: 'var(--text-dim)' }}>What each artifact proves to an interviewer. Drop the public URL next to each claim.</p>
          <div className="mt-4 space-y-2">
            {career.artifactMap.map((row, i) => (
              <div key={i} className="flex flex-col gap-2 rounded-xl border p-3 sm:flex-row sm:items-center" style={{ background: 'var(--bg-elev)' }}>
                <div className="min-w-0 flex-1">
                  <div className="text-sm font-semibold">“{row.theme}”</div>
                  <div className="text-xs" style={{ color: 'var(--text-faint)' }}>{row.hint}</div>
                </div>
                <UrlInput value={notes[`artifact:${i}`] || ''} onChange={(v) => useProgress.getState().setNote(`artifact:${i}`, v)} />
              </div>
            ))}
          </div>
        </section>
      )}

      {/* Interview drills */}
      {career?.groups?.length > 0 && (
        <section>
          <h2 className="mb-2 flex items-center gap-2 text-lg font-bold"><MessagesSquare size={18} className="text-[color:var(--brand)]" /> Interview drills</h2>
          <p className="mb-3 text-sm" style={{ color: 'var(--text-dim)' }}>
            Answer out loud in ≤90 seconds, then reveal the artifact that proves it. Can't point to one? That's a gap to close before you apply.
          </p>
          <div className="space-y-4">
            {career.groups.map((g, gi) => (
              <div key={gi} className="card p-4 sm:p-5">
                <h3 className="mb-2 text-sm font-bold" style={{ color: 'var(--brand)' }}>{g.section}</h3>
                <div className="space-y-2">
                  {g.items.map((it, ii) => <Question key={ii} item={it} />)}
                </div>
              </div>
            ))}
          </div>
        </section>
      )}

      <div className="flex flex-col items-center gap-3 rounded-2xl border-2 border-dashed p-8 text-center" style={{ borderColor: 'color-mix(in srgb, var(--brand) 40%, var(--border))' }}>
        <div className="text-3xl">🎯</div>
        <p className="max-w-lg text-sm" style={{ color: 'var(--text-dim)' }}>
          Phase 8 turns all of this into a blog post, an OSS contribution, and a resume. The capstone gets you the interview; the blog post gets you remembered.
        </p>
        <div className="flex flex-wrap justify-center gap-2">
          <Link to="/phase/8" className="btn btn-primary">Go to Phase 8 · Portfolio &amp; Job</Link>
          <Link to="/addons" className="btn btn-ghost border" style={{ background: 'var(--bg-card)' }}>Want more range? Add-on projects →</Link>
        </div>
      </div>
    </div>
  );
}

function PortfolioRow({ done, onToggle, emoji, title, sub, value, onChange, to }) {
  return (
    <div className="card flex flex-col gap-2.5 p-3.5 sm:flex-row sm:items-center">
      <button
        onClick={onToggle}
        className="grid h-6 w-6 shrink-0 place-items-center rounded-full border-2 transition-transform hover:scale-110"
        style={{ background: done ? '#f97316' : 'transparent', borderColor: done ? '#f97316' : 'var(--border)' }}
        title={done ? 'Shipped' : 'Mark as shipped'}
      >
        {done && <Check size={14} className="text-white" strokeWidth={3} />}
      </button>
      <div className="min-w-0 flex-1">
        <div className="flex items-center gap-2">
          <span>{emoji}</span>
          <span className={`truncate text-sm font-semibold ${done ? 'opacity-70' : ''}`}>{title}</span>
        </div>
        <Link to={to} className="text-xs hover:underline" style={{ color: 'var(--text-faint)' }}>{sub} · view capstone →</Link>
      </div>
      <UrlInput value={value} onChange={onChange} />
    </div>
  );
}

function UrlInput({ value, onChange }) {
  return (
    <div className="flex items-center gap-1.5 rounded-lg border px-2 py-1.5 sm:w-72" style={{ background: 'var(--bg-elev)' }}>
      <Link2 size={13} className="shrink-0" style={{ color: 'var(--text-faint)' }} />
      <input
        value={value}
        onChange={(e) => onChange(e.target.value)}
        placeholder="Paste your public URL"
        className="w-full bg-transparent text-xs outline-none"
      />
      {value && (
        <a href={value} target="_blank" rel="noreferrer noopener" className="shrink-0" style={{ color: 'var(--brand)' }} title="Open">
          <ExternalLink size={13} />
        </a>
      )}
    </div>
  );
}

function Question({ item }) {
  const [open, setOpen] = useState(false);
  return (
    <div className="rounded-xl border p-3" style={{ background: 'var(--bg-elev)' }}>
      <div className="text-sm font-medium">{stripMd(item.q)}</div>
      {item.hint && (
        <>
          <button onClick={() => setOpen((v) => !v)} className="mt-1.5 inline-flex items-center gap-1 text-[11px] font-semibold" style={{ color: '#f59e0b' }}>
            <Lightbulb size={12} /> {open ? 'Hide' : 'Reveal artifact / hint'}
          </button>
          <AnimatePresence initial={false}>
            {open && (
              <motion.div initial={{ height: 0, opacity: 0 }} animate={{ height: 'auto', opacity: 1 }} exit={{ height: 0, opacity: 0 }} className="overflow-hidden">
                <div className="mt-1.5 rounded-lg border p-2 text-xs" style={{ background: 'color-mix(in srgb, #22c55e 8%, var(--bg-card))', borderColor: 'color-mix(in srgb, #22c55e 30%, var(--border))', color: 'var(--text-dim)' }}>
                  {stripMd(item.hint)}
                </div>
              </motion.div>
            )}
          </AnimatePresence>
        </>
      )}
    </div>
  );
}

const cleanCap = (t) => (t || '').replace(/^Phase \d+ Capstone\s*[—-]\s*/i, '').replace(/^🏆\s*/, '').replace(/^Capstone\s*[—-]\s*/i, '').replace(/\s*\(~?[^)]*\)\s*$/, '').trim();
const stripMd = (t) => (t || '').replace(/\*\*/g, '').replace(/\*/g, '').replace(/`/g, '');
