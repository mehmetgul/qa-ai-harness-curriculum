import { Link } from 'react-router-dom';
import { Check } from 'lucide-react';
import { TASK_META } from './TaskIcon';
import { useProgress, XP } from '../store/useProgress';

// A single task line with a completion toggle. Works for read/lab/quiz/capstone.
export default function TaskRow({ task, to, subtitle, showXp = true }) {
  const done = useProgress((s) => !!s.completed[task.id]);
  const toggle = useProgress((s) => s.toggleTask);
  const meta = TASK_META[task.type] || TASK_META.read;
  const { Icon } = meta;

  const body = (
    <>
      <button
        onClick={(e) => {
          e.preventDefault();
          e.stopPropagation();
          toggle(task.id, task.type);
        }}
        className={`grid h-6 w-6 shrink-0 place-items-center rounded-full border-2 transition-all ${
          done ? 'scale-100' : 'hover:scale-110'
        }`}
        style={{
          background: done ? 'var(--brand)' : 'transparent',
          borderColor: done ? 'var(--brand)' : 'var(--border)',
        }}
        title={done ? 'Mark as not done' : 'Mark complete'}
      >
        {done && <Check size={14} className="text-white" strokeWidth={3} />}
      </button>

      <span className={`grid h-7 w-7 shrink-0 place-items-center rounded-lg ring-1 ${meta.soft}`}>
        <Icon size={15} />
      </span>

      <span className="min-w-0 flex-1">
        <span className={`block truncate text-sm font-medium ${done ? 'line-through opacity-55' : ''}`}>
          {task.title}
        </span>
        {subtitle && (
          <span className="block truncate text-[11px]" style={{ color: 'var(--text-faint)' }}>
            {subtitle}
          </span>
        )}
      </span>

      <span className="shrink-0 rounded-md px-1.5 py-0.5 text-[10px] font-semibold uppercase tracking-wide" style={{ color: 'var(--text-faint)', background: 'var(--bg-elev)' }}>
        {meta.label}
      </span>
      {showXp && (
        <span className="hidden shrink-0 text-[11px] font-semibold text-violet-400 sm:inline">
          +{XP[task.type]}
        </span>
      )}
    </>
  );

  const cls =
    'flex items-center gap-3 rounded-xl border px-3 py-2.5 transition-colors hover:border-[color:var(--brand)]';
  return to ? (
    <Link to={to} className={cls} style={{ background: 'var(--bg-elev)' }}>
      {body}
    </Link>
  ) : (
    <div className={cls} style={{ background: 'var(--bg-elev)' }}>
      {body}
    </div>
  );
}
