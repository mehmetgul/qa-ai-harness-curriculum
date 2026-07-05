import { useRef, useState } from 'react';
import { Download, Upload, Trash2, RotateCcw, Check, User, Palette } from 'lucide-react';
import { useProgress } from '../store/useProgress';

const AVATARS = ['🧪', '🧑‍💻', '👩‍💻', '🥷', '🦾', '🧠', '🚀', '🦉', '🐙', '🦊', '🐺', '⚡'];

export default function Settings() {
  const profile = useProgress((s) => s.profile);
  const updateProfile = useProgress((s) => s.updateProfile);
  const exportData = useProgress((s) => s.exportData);
  const importData = useProgress((s) => s.importData);
  const resetAll = useProgress((s) => s.resetAll);
  const resetEverything = useProgress((s) => s.resetEverything);
  const theme = useProgress((s) => s.theme);
  const setTheme = useProgress((s) => s.setTheme);

  const fileRef = useRef(null);
  const [msg, setMsg] = useState('');
  const [name, setName] = useState(profile?.name || '');

  const flash = (m) => {
    setMsg(m);
    setTimeout(() => setMsg(''), 2500);
  };

  const doExport = () => {
    const blob = new Blob([exportData()], { type: 'application/json' });
    const a = document.createElement('a');
    a.href = URL.createObjectURL(blob);
    a.download = `qa-harness-progress-${new Date().toISOString().slice(0, 10)}.json`;
    a.click();
    URL.revokeObjectURL(a.href);
    flash('Progress exported ✓');
  };

  const doImport = (e) => {
    const file = e.target.files?.[0];
    if (!file) return;
    const reader = new FileReader();
    reader.onload = () => {
      try {
        importData(reader.result);
        setName(useProgress.getState().profile?.name || '');
        flash('Progress imported ✓');
      } catch {
        flash('Import failed — invalid file');
      }
    };
    reader.readAsText(file);
    e.target.value = '';
  };

  return (
    <div className="mx-auto max-w-2xl space-y-6">
      <div>
        <h1 className="text-2xl font-black">Settings</h1>
        <p className="text-sm" style={{ color: 'var(--text-dim)' }}>
          Your data lives only in this browser. Export it to move devices or back it up.
        </p>
      </div>

      {msg && (
        <div className="flex items-center gap-2 rounded-xl border px-4 py-2.5 text-sm font-medium" style={{ background: 'color-mix(in srgb, var(--brand) 10%, transparent)', color: 'var(--brand)' }}>
          <Check size={16} /> {msg}
        </div>
      )}

      {/* Profile */}
      <section className="card p-5">
        <h2 className="mb-4 flex items-center gap-2 font-bold"><User size={18} /> Profile</h2>
        <label className="block text-sm font-semibold">Display name</label>
        <div className="mt-2 flex gap-2">
          <input
            value={name}
            onChange={(e) => setName(e.target.value)}
            className="flex-1 rounded-xl border bg-transparent px-4 py-2.5 text-sm outline-none focus:ring-2"
            style={{ background: 'var(--bg-elev)', '--tw-ring-color': 'var(--brand)' }}
          />
          <button className="btn btn-primary" onClick={() => { updateProfile({ name: name.trim() || profile.name }); flash('Name updated ✓'); }}>
            Save
          </button>
        </div>

        <label className="mt-5 block text-sm font-semibold">Avatar</label>
        <div className="mt-2 flex flex-wrap gap-2">
          {AVATARS.map((a) => (
            <button
              key={a}
              onClick={() => updateProfile({ avatar: a })}
              className={`grid h-10 w-10 place-items-center rounded-xl border text-lg transition-all ${profile?.avatar === a ? 'scale-110 ring-2' : 'opacity-70 hover:opacity-100'}`}
              style={{ background: 'var(--bg-elev)', '--tw-ring-color': 'var(--brand)', borderColor: profile?.avatar === a ? 'var(--brand)' : 'var(--border)' }}
            >
              {a}
            </button>
          ))}
        </div>

        <label className="mt-5 block text-sm font-semibold">Weekly pace (hours)</label>
        <input
          type="range" min="2" max="40" step="1"
          value={profile?.goalPerWeek || 10}
          onChange={(e) => updateProfile({ goalPerWeek: Number(e.target.value) })}
          className="mt-2 w-full accent-[color:var(--brand)]"
        />
        <div className="text-sm" style={{ color: 'var(--text-dim)' }}>{profile?.goalPerWeek || 10} h / week</div>
      </section>

      {/* Appearance */}
      <section className="card p-5">
        <h2 className="mb-4 flex items-center gap-2 font-bold"><Palette size={18} /> Appearance</h2>
        <div className="flex gap-2">
          {['dark', 'light'].map((t) => (
            <button
              key={t}
              onClick={() => setTheme(t)}
              className={`flex-1 rounded-xl border px-4 py-3 text-sm font-semibold capitalize transition-all ${theme === t ? 'ring-2' : 'opacity-70 hover:opacity-100'}`}
              style={{ background: 'var(--bg-elev)', '--tw-ring-color': 'var(--brand)', borderColor: theme === t ? 'var(--brand)' : 'var(--border)' }}
            >
              {t === 'dark' ? '🌙' : '☀️'} {t}
            </button>
          ))}
        </div>
      </section>

      {/* Data */}
      <section className="card p-5">
        <h2 className="mb-1 font-bold">Your progress data</h2>
        <p className="mb-4 text-sm" style={{ color: 'var(--text-dim)' }}>
          Back up or transfer everything you've completed, your notes, and streak history.
        </p>
        <div className="grid gap-3 sm:grid-cols-2">
          <button className="btn btn-ghost border justify-start" style={{ background: 'var(--bg-elev)' }} onClick={doExport}>
            <Download size={16} /> Export progress (.json)
          </button>
          <button className="btn btn-ghost border justify-start" style={{ background: 'var(--bg-elev)' }} onClick={() => fileRef.current?.click()}>
            <Upload size={16} /> Import progress
          </button>
          <input ref={fileRef} type="file" accept="application/json" className="hidden" onChange={doImport} />
        </div>
      </section>

      {/* Danger zone */}
      <section className="card border-2 p-5" style={{ borderColor: 'color-mix(in srgb, #ef4444 35%, var(--border))' }}>
        <h2 className="mb-1 font-bold text-red-400">Danger zone</h2>
        <p className="mb-4 text-sm" style={{ color: 'var(--text-dim)' }}>These can't be undone (unless you exported a backup).</p>
        <div className="grid gap-3 sm:grid-cols-2">
          <button
            className="btn justify-start border text-amber-400"
            style={{ background: 'var(--bg-elev)' }}
            onClick={() => { if (confirm('Reset all task progress, notes and streak? Your profile stays.')) { resetAll(); flash('Progress reset'); } }}
          >
            <RotateCcw size={16} /> Reset progress
          </button>
          <button
            className="btn justify-start border text-red-400"
            style={{ background: 'var(--bg-elev)' }}
            onClick={() => { if (confirm('Delete EVERYTHING including your profile? You will start over.')) resetEverything(); }}
          >
            <Trash2 size={16} /> Delete everything
          </button>
        </div>
      </section>
    </div>
  );
}
