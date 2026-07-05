import { Check, FlaskConical } from 'lucide-react';
import { useProgress, XP } from '../store/useProgress';
import Markdown from './Markdown';
import { NotebookField } from './Notebook';

// Renders a lab inline in the lesson: instructions + target file + save box + a
// completion toggle. This is the "do the work here" surface.
export default function LabBlock({ block }) {
  const done = useProgress((s) => !!s.completed[block.id]);
  const toggle = useProgress((s) => s.toggleTask);

  return (
    <div
      id={block.id}
      className="my-6 overflow-hidden rounded-2xl border-2 scroll-mt-24"
      style={{
        borderColor: done
          ? 'color-mix(in srgb, #10b981 45%, var(--border))'
          : 'color-mix(in srgb, #10b981 30%, var(--border))',
        background: 'color-mix(in srgb, #10b981 5%, var(--bg-card))',
      }}
    >
      <div className="flex items-center gap-2.5 border-b px-5 py-3" style={{ borderColor: 'color-mix(in srgb, #10b981 22%, var(--border))' }}>
        <span className="grid h-7 w-7 place-items-center rounded-lg bg-emerald-500/15 text-emerald-400">
          <FlaskConical size={16} />
        </span>
        <div className="min-w-0 flex-1">
          <div className="flex items-center gap-2">
            <span className="text-[10px] font-bold uppercase tracking-wider text-emerald-400">Lab</span>
            <span className="text-[10px] font-semibold text-violet-400">+{XP.lab} XP</span>
          </div>
          <div className="truncate text-sm font-bold">{block.title}</div>
        </div>
        <button
          onClick={() => toggle(block.id, 'lab')}
          className="flex shrink-0 items-center gap-1.5 rounded-lg border px-2.5 py-1.5 text-xs font-semibold transition-colors"
          style={{
            background: done ? 'var(--brand)' : 'var(--bg-elev)',
            color: done ? '#fff' : 'var(--text-dim)',
            borderColor: done ? 'var(--brand)' : 'var(--border)',
          }}
        >
          <span className="grid h-4 w-4 place-items-center rounded-full border" style={{ borderColor: done ? '#fff' : 'var(--text-faint)', background: done ? '#fff' : 'transparent' }}>
            {done && <Check size={11} className="text-[color:var(--brand)]" strokeWidth={3} />}
          </span>
          {done ? 'Done' : 'Mark done'}
        </button>
      </div>

      <div className="px-5 pt-4">
        <Markdown source={block.md} />
      </div>

      <div className="mx-5 mb-5 mt-2 rounded-xl border p-3" style={{ background: 'var(--bg-elev)', borderColor: 'var(--border)' }}>
        <div className="mb-1 flex items-center gap-1.5 text-xs font-semibold text-emerald-400">
          <FlaskConical size={13} /> Your workspace
        </div>
        <NotebookField taskId={block.id} savePath={block.savePath} placeholder="Write your solution & findings here — then Download to save the file." />
      </div>
    </div>
  );
}
