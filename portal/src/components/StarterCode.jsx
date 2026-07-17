import { useEffect, useState } from 'react';
import { Package, Download, CheckCircle2, FlaskConical, Terminal } from 'lucide-react';
import { loadDownloads, downloadUrl } from '../lib/curriculum';

// A card offering the starter scaffold + reference solution as .zip downloads.
// `kind` = 'phase' | 'addon'; `id` = phase number or addon key.
export default function StarterCode({ kind = 'phase', id, accentText = 'text-[color:var(--brand)]' }) {
  const [entry, setEntry] = useState(undefined); // undefined = loading, null = none
  const [manifestMissing, setManifestMissing] = useState(false);

  useEffect(() => {
    let live = true;
    loadDownloads().then((m) => {
      if (!live) return;
      setManifestMissing(Boolean(m._missing));
      const bucket = kind === 'addon' ? m.addons : m.phases;
      setEntry((bucket && bucket[String(id)]) || null);
    });
    return () => { live = false; };
  }, [kind, id]);

  if (entry === undefined) return null; // still loading

  // Manifest never built (someone ran `vite` without the predev hook) — tell them how
  // to fix it instead of rendering nothing, which reads as "there is no starter code".
  if (manifestMissing) {
    return (
      <div className="card p-5 sm:p-6 text-sm" style={{ color: 'var(--text-dim)' }}>
        <h2 className="flex items-center gap-2 text-base font-bold">
          <Package size={18} className={accentText} /> Starter code &amp; reference solution
        </h2>
        <p className="mt-2">
          Download zips haven&apos;t been generated. Run <code>npm run zips</code> in{' '}
          <code>portal/</code> (or just <code>npm run dev</code>, which builds them first).
        </p>
      </div>
    );
  }

  if (entry === null) return null; // manifest present, but no entry for this phase

  return (
    <div className="card p-5 sm:p-6">
      <h2 className="flex items-center gap-2 text-base font-bold">
        <Package size={18} className={accentText} /> Starter code &amp; reference solution
      </h2>
      <p className="mt-1 text-sm" style={{ color: 'var(--text-dim)' }}>
        Download the scaffold, fill in the <code>TODO</code>s, and run the tests. Peek at the
        reference only after you&apos;ve tried — it&apos;s the same project, finished.
      </p>

      <div className="mt-4 grid gap-3 sm:grid-cols-2">
        {entry.starter && (
          <a
            href={downloadUrl(entry.starter.file)}
            download
            className="group flex items-center gap-3 rounded-xl border p-3 transition-all hover:-translate-y-0.5 hover:border-[color:var(--brand)]"
            style={{ background: 'var(--bg-elev)' }}
          >
            <div className="grid h-10 w-10 shrink-0 place-items-center rounded-lg bg-[color:var(--brand)]/15">
              <FlaskConical size={18} className={accentText} />
            </div>
            <div className="min-w-0 flex-1">
              <div className="flex items-center gap-1.5 text-sm font-semibold">Starter scaffold</div>
              <div className="text-xs" style={{ color: 'var(--text-faint)' }}>
                {entry.starter.files} files · {entry.starter.kb} KB · skeleton + TODOs
              </div>
            </div>
            <Download size={16} className="shrink-0 opacity-40 transition group-hover:opacity-100" />
          </a>
        )}

        {entry.reference && (
          <a
            href={downloadUrl(entry.reference.file)}
            download
            className="group flex items-center gap-3 rounded-xl border p-3 transition-all hover:-translate-y-0.5 hover:border-emerald-400/60"
            style={{ background: 'var(--bg-elev)' }}
          >
            <div className="grid h-10 w-10 shrink-0 place-items-center rounded-lg bg-emerald-500/15">
              <CheckCircle2 size={18} className="text-emerald-400" />
            </div>
            <div className="min-w-0 flex-1">
              <div className="text-sm font-semibold">Reference solution</div>
              <div className="text-xs" style={{ color: 'var(--text-faint)' }}>
                {entry.reference.files} files · {entry.reference.kb} KB · finished
              </div>
            </div>
            <Download size={16} className="shrink-0 opacity-40 transition group-hover:opacity-100" />
          </a>
        )}
      </div>

      <div className="mt-3 flex items-start gap-2 rounded-lg border px-3 py-2 text-xs" style={{ background: 'var(--bg-elev)', color: 'var(--text-dim)' }}>
        <Terminal size={13} className="mt-0.5 shrink-0" style={{ color: 'var(--text-faint)' }} />
        <span>
          Unzip, then: <code>python -m venv .venv</code> · activate · <code>pip install pydantic pytest</code> ·
          <code> pytest</code>. Runs fully offline — no API keys needed.
        </span>
      </div>
    </div>
  );
}
