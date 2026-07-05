import { Menu, Moon, Sun, Flame, Zap } from 'lucide-react';
import { useProgress, levelFromXp } from '../store/useProgress';

export default function Topbar({ onMenu }) {
  const theme = useProgress((s) => s.theme);
  const toggleTheme = useProgress((s) => s.toggleTheme);
  const profile = useProgress((s) => s.profile);
  const completed = useProgress((s) => s.completed);
  const activeDays = useProgress((s) => s.activeDays);
  const xpFn = useProgress((s) => s.xp);
  const streakFn = useProgress((s) => s.streak);

  // Recompute derived values (depend on completed/activeDays so they re-render).
  void completed;
  void activeDays;
  const xp = xpFn();
  const streak = streakFn();
  const { level } = levelFromXp(xp);

  return (
    <header
      className="sticky top-0 z-20 flex items-center gap-3 border-b px-4 py-3 backdrop-blur-md sm:px-6 lg:px-10"
      style={{ background: 'color-mix(in srgb, var(--bg-elev) 82%, transparent)' }}
    >
      <button className="btn btn-ghost !p-2 lg:hidden" onClick={onMenu}>
        <Menu size={20} />
      </button>

      <div className="hidden sm:block">
        <div className="text-sm font-semibold">
          {greeting()}, {profile?.name} {profile?.avatar}
        </div>
        <div className="text-[11px]" style={{ color: 'var(--text-faint)' }}>
          Keep the harness humming.
        </div>
      </div>

      <div className="ml-auto flex items-center gap-2 sm:gap-3">
        <Badge icon={<Zap size={14} className="text-violet-400" />} label={`Lvl ${level}`} sub={`${xp} XP`} />
        <Badge
          icon={<Flame size={14} className={streak > 0 ? 'text-orange-400' : 'text-slate-500'} />}
          label={`${streak}`}
          sub="streak"
        />
        <button className="btn btn-ghost !p-2.5 border" onClick={toggleTheme} title="Toggle theme" style={{ background: 'var(--bg-card)' }}>
          {theme === 'dark' ? <Sun size={16} /> : <Moon size={16} />}
        </button>
      </div>
    </header>
  );
}

function Badge({ icon, label, sub }) {
  return (
    <div className="flex items-center gap-2 rounded-xl border px-3 py-1.5" style={{ background: 'var(--bg-card)' }}>
      {icon}
      <div className="leading-none">
        <div className="text-xs font-bold tabular-nums">{label}</div>
        <div className="text-[10px]" style={{ color: 'var(--text-faint)' }}>{sub}</div>
      </div>
    </div>
  );
}

function greeting() {
  const h = new Date().getHours();
  if (h < 12) return 'Good morning';
  if (h < 18) return 'Good afternoon';
  return 'Good evening';
}
