import { useState } from 'react';
import { motion, AnimatePresence } from 'framer-motion';
import { HelpCircle, Eye, EyeOff, Lightbulb, Check } from 'lucide-react';
import Markdown from './Markdown';

// Renders a quiz as questions with per-question "Show answer" reveals.
export default function QuizBlock({ quiz }) {
  const [revealed, setRevealed] = useState({});
  const answerable = quiz.questions.filter((q) => q.a);
  const allShown = answerable.length > 0 && answerable.every((_, i) => revealed[i] || !quiz.questions[i].a);

  const toggleAll = () => {
    if (allShown) setRevealed({});
    else {
      const next = {};
      quiz.questions.forEach((q, i) => { if (q.a) next[i] = true; });
      setRevealed(next);
    }
  };

  return (
    <div
      className="my-6 overflow-hidden rounded-2xl border"
      style={{ borderColor: 'color-mix(in srgb, #f59e0b 35%, var(--border))', background: 'color-mix(in srgb, #f59e0b 5%, var(--bg-card))' }}
    >
      <div className="flex items-center gap-2.5 border-b px-5 py-3" style={{ borderColor: 'color-mix(in srgb, #f59e0b 22%, var(--border))' }}>
        <span className="grid h-7 w-7 place-items-center rounded-lg bg-amber-500/15 text-amber-400">
          <HelpCircle size={16} />
        </span>
        <span className="text-sm font-bold">{quiz.title || 'Quick check'}</span>
        <span className="text-xs" style={{ color: 'var(--text-faint)' }}>
          · {quiz.questions.length} question{quiz.questions.length === 1 ? '' : 's'}
        </span>
        {answerable.length > 0 && (
          <button onClick={toggleAll} className="ml-auto btn btn-ghost !px-2 !py-1 text-xs">
            {allShown ? <EyeOff size={13} /> : <Eye size={13} />}
            {allShown ? 'Hide all' : 'Reveal all'}
          </button>
        )}
      </div>

      <div className="divide-y" style={{ borderColor: 'var(--border)' }}>
        {quiz.questions.map((q, i) => (
          <QuizItem key={i} n={i + 1} q={q} open={!!revealed[i]} onToggle={() => setRevealed((r) => ({ ...r, [i]: !r[i] }))} />
        ))}
      </div>

      {quiz.footer && (
        <div className="quiz-md border-t px-5 py-3 text-sm" style={{ borderColor: 'var(--border)', background: 'color-mix(in srgb, #22c55e 6%, transparent)' }}>
          <Markdown source={quiz.footer} />
        </div>
      )}
    </div>
  );
}

function QuizItem({ n, q, open, onToggle }) {
  return (
    <div className="px-5 py-3.5">
      <div className="flex items-start gap-3">
        <span className="mt-0.5 grid h-6 w-6 shrink-0 place-items-center rounded-full text-xs font-bold" style={{ background: 'var(--bg-elev)', color: 'var(--text-dim)' }}>
          {n}
        </span>
        <div className="min-w-0 flex-1 quiz-md">
          <div className="text-sm font-medium leading-relaxed">
            <Markdown source={q.q} />
          </div>
          {q.a ? (
            <>
              <button
                onClick={onToggle}
                className="mt-2 inline-flex items-center gap-1.5 rounded-lg border px-2.5 py-1 text-xs font-semibold transition-colors"
                style={{ background: open ? 'transparent' : 'var(--bg-elev)', color: open ? 'var(--text-faint)' : '#f59e0b', borderColor: open ? 'var(--border)' : 'color-mix(in srgb, #f59e0b 40%, var(--border))' }}
              >
                {open ? <><EyeOff size={12} /> Hide answer</> : <><Lightbulb size={12} /> Show answer</>}
              </button>
              <AnimatePresence initial={false}>
                {open && (
                  <motion.div
                    initial={{ height: 0, opacity: 0 }}
                    animate={{ height: 'auto', opacity: 1 }}
                    exit={{ height: 0, opacity: 0 }}
                    transition={{ duration: 0.22, ease: [0.22, 1, 0.36, 1] }}
                    className="overflow-hidden"
                  >
                    <div className="mt-2 flex gap-2 rounded-lg border p-3 text-sm" style={{ background: 'color-mix(in srgb, #22c55e 8%, var(--bg-elev))', borderColor: 'color-mix(in srgb, #22c55e 30%, var(--border))' }}>
                      <Check size={15} className="mt-0.5 shrink-0 text-emerald-400" />
                      <div className="min-w-0 quiz-md"><Markdown source={q.a} /></div>
                    </div>
                  </motion.div>
                )}
              </AnimatePresence>
            </>
          ) : (
            <div className="mt-1 text-xs" style={{ color: 'var(--text-faint)' }}>Open-ended — discuss or write your answer.</div>
          )}
        </div>
      </div>
    </div>
  );
}
