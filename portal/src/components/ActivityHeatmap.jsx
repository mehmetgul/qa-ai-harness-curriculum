import { useMemo } from 'react';

// GitHub-style activity grid for the last `weeks` weeks, driven by activeDays
// plus a per-day completion count derived from `completed` timestamps.
export default function ActivityHeatmap({ completed, weeks = 16 }) {
  const { cells, max } = useMemo(() => {
    const counts = {};
    for (const c of Object.values(completed || {})) {
      const day = (c.at || '').slice(0, 10);
      if (day) counts[day] = (counts[day] || 0) + 1;
    }
    const today = new Date();
    const dayOfWeek = today.getDay();
    // End on the current week's Saturday.
    const end = new Date(today);
    end.setDate(end.getDate() + (6 - dayOfWeek));
    const total = weeks * 7;
    const arr = [];
    let mx = 0;
    for (let i = total - 1; i >= 0; i--) {
      const d = new Date(end);
      d.setDate(end.getDate() - i);
      const key = d.toISOString().slice(0, 10);
      const n = counts[key] || 0;
      if (n > mx) mx = n;
      arr.push({ key, n, future: d > today });
    }
    return { cells: arr, max: mx };
  }, [completed, weeks]);

  // Chunk into columns of 7 (weeks).
  const columns = [];
  for (let i = 0; i < cells.length; i += 7) columns.push(cells.slice(i, i + 7));

  const level = (n) => {
    if (n === 0) return 0;
    if (max <= 1) return 3;
    const r = n / max;
    if (r > 0.66) return 3;
    if (r > 0.33) return 2;
    return 1;
  };
  const bg = ['var(--ring-track)', 'color-mix(in srgb, var(--brand) 35%, transparent)', 'color-mix(in srgb, var(--brand) 65%, transparent)', 'var(--brand)'];

  return (
    <div className="flex gap-[3px] overflow-x-auto pb-1">
      {columns.map((col, ci) => (
        <div key={ci} className="flex flex-col gap-[3px]">
          {col.map((c) => (
            <div
              key={c.key}
              title={c.future ? '' : `${c.key}: ${c.n} task${c.n === 1 ? '' : 's'}`}
              className="h-3 w-3 rounded-[3px]"
              style={{ background: c.future ? 'transparent' : bg[level(c.n)], opacity: c.future ? 0 : 1 }}
            />
          ))}
        </div>
      ))}
    </div>
  );
}
