import { NavLink, useLocation } from 'react-router-dom';
import { X, LayoutDashboard, Settings as SettingsIcon, Lock, CheckCircle2, NotebookPen, Rocket, Boxes, BookMarked, Briefcase, Sparkles } from 'lucide-react';
import { useProgress } from '../store/useProgress';
import { phaseTaskIds, accentOf } from '../lib/curriculum';

function phaseProgress(phase, completed) {
  const ids = [];
  for (const m of phase.modules) {
    ids.push(`${m.id}:read`);
    for (const t of m.tasks) ids.push(t.id);
  }
  if (phase.hasCapstone) ids.push(`p${phase.num}:capstone`);
  const done = ids.reduce((a, id) => a + (completed[id] ? 1 : 0), 0);
  return { done, total: ids.length, pct: ids.length ? done / ids.length : 0 };
}

export default function Sidebar({ index, mobileOpen, onClose }) {
  const completed = useProgress((s) => s.completed);
  const location = useLocation();

  // A phase unlocks when the previous phase is ≥60% complete (soft gating).
  const progresses = index.phases.map((p) => phaseProgress(p, completed));

  return (
    <>
      {mobileOpen && (
        <div className="fixed inset-0 z-30 bg-black/50 lg:hidden" onClick={onClose} />
      )}
      <aside
        className={`fixed inset-y-0 left-0 z-40 flex w-72 flex-col border-r transition-transform lg:sticky lg:top-0 lg:h-screen lg:translate-x-0 ${
          mobileOpen ? 'translate-x-0' : '-translate-x-full'
        }`}
        style={{ background: 'var(--bg-elev)' }}
      >
        <div className="flex items-center justify-between px-5 py-5">
          <NavLink to="/" onClick={onClose} className="flex items-center gap-2.5">
            <div className="grid h-9 w-9 place-items-center rounded-xl text-lg" style={{ background: 'linear-gradient(135deg, var(--brand), var(--brand-2))' }}>
              🧪
            </div>
            <div className="leading-tight">
              <div className="text-sm font-bold">QA AI Harness</div>
              <div className="text-[11px]" style={{ color: 'var(--text-faint)' }}>Bootcamp Portal</div>
            </div>
          </NavLink>
          <button className="btn btn-ghost !p-2 lg:hidden" onClick={onClose}>
            <X size={18} />
          </button>
        </div>

        <nav className="flex-1 space-y-1 overflow-y-auto px-3 pb-4">
          <NavItem to="/" onClick={onClose} icon={<LayoutDashboard size={17} />} label="Dashboard" />
          <NavItem to="/start" onClick={onClose} icon={<Rocket size={17} />} label="Get Started" />
          <NavItem to="/harness" onClick={onClose} icon={<Boxes size={17} />} label="The Harness" />
          <NavItem to="/glossary" onClick={onClose} icon={<BookMarked size={17} />} label="Glossary" />
          <NavItem to="/notebook" onClick={onClose} icon={<NotebookPen size={17} />} label="My Notebook" />
          <NavItem to="/career" onClick={onClose} icon={<Briefcase size={17} />} label="Career & Portfolio" />
          <NavItem to="/addons" onClick={onClose} icon={<Sparkles size={17} />} label="Add-on Projects" />

          <div className="px-3 pb-1 pt-4 text-[11px] font-semibold uppercase tracking-wider" style={{ color: 'var(--text-faint)' }}>
            Curriculum
          </div>

          {index.phases.map((p, i) => {
            const pr = progresses[i];
            const prevPr = i === 0 ? { pct: 1 } : progresses[i - 1];
            const locked = i > 0 && prevPr.pct < 0.6 && pr.done === 0;
            const done = pr.pct >= 0.999;
            const accent = accentOf(p.accent);
            const active = location.pathname.startsWith(`/phase/${p.num}`);
            return (
              <NavLink
                key={p.num}
                to={`/phase/${p.num}`}
                onClick={onClose}
                className={`group flex items-center gap-3 rounded-xl px-3 py-2.5 text-sm transition-colors ${
                  active ? 'font-semibold' : ''
                }`}
                style={{
                  background: active ? 'color-mix(in srgb, var(--brand) 12%, transparent)' : 'transparent',
                }}
              >
                <span className="text-lg" title={locked ? 'Locked' : ''}>
                  {locked ? <Lock size={16} style={{ color: 'var(--text-faint)' }} /> : p.emoji}
                </span>
                <span className="min-w-0 flex-1">
                  <span className="block truncate">
                    <span style={{ color: 'var(--text-faint)' }}>P{p.num} · </span>
                    {p.short}
                  </span>
                  <span className="mt-1 block h-1 w-full overflow-hidden rounded-full" style={{ background: 'var(--ring-track)' }}>
                    <span
                      className={`block h-full rounded-full bg-gradient-to-r ${accent.grad}`}
                      style={{ width: `${Math.round(pr.pct * 100)}%`, transition: 'width .6s ease' }}
                    />
                  </span>
                </span>
                {done ? (
                  <CheckCircle2 size={16} className={accent.text} />
                ) : (
                  <span className="text-[11px] tabular-nums" style={{ color: 'var(--text-faint)' }}>
                    {Math.round(pr.pct * 100)}%
                  </span>
                )}
              </NavLink>
            );
          })}

          <div className="pt-3">
            <NavItem to="/settings" onClick={onClose} icon={<SettingsIcon size={17} />} label="Settings" />
          </div>
        </nav>
      </aside>
    </>
  );
}

function NavItem({ to, icon, label, onClick }) {
  return (
    <NavLink
      to={to}
      end
      onClick={onClick}
      className="flex items-center gap-3 rounded-xl px-3 py-2.5 text-sm font-medium transition-colors"
      style={({ isActive }) => ({
        background: isActive ? 'color-mix(in srgb, var(--brand) 14%, transparent)' : 'transparent',
        color: isActive ? 'var(--brand)' : 'var(--text-dim)',
      })}
    >
      {icon}
      {label}
    </NavLink>
  );
}
