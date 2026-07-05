import { useMemo, useState } from 'react';
import { Link } from 'react-router-dom';
import { AnimatePresence } from 'framer-motion';
import JSZip from 'jszip';
import { FileText, Download, Pencil, FolderDown, NotebookPen, Info } from 'lucide-react';
import { useCurriculum } from '../App';
import { useProgress } from '../store/useProgress';
import { flattenTasks, accentOf } from '../lib/curriculum';
import { TASK_META } from '../components/TaskIcon';
import { NotebookModal, downloadTextFile } from '../components/Notebook';

export default function Notebook() {
  const { index } = useCurriculum();
  const notes = useProgress((s) => s.notes);
  const [openTask, setOpenTask] = useState(null);
  const [zipping, setZipping] = useState(false);

  const all = useMemo(() => flattenTasks(index), [index]);
  const entries = useMemo(
    () => all.filter((t) => (notes[t.id] || '').trim().length > 0),
    [all, notes],
  );

  // Group by phase.
  const byPhase = useMemo(() => {
    const map = new Map();
    for (const e of entries) {
      if (!map.has(e.phaseNum)) map.set(e.phaseNum, []);
      map.get(e.phaseNum).push(e);
    }
    return [...map.entries()].sort((a, b) => a[0] - b[0]);
  }, [entries]);

  const words = entries.reduce((a, e) => a + (notes[e.id].trim().split(/\s+/).length || 0), 0);

  const downloadZip = async () => {
    setZipping(true);
    try {
      const zip = new JSZip();
      for (const e of entries) zip.file(e.savePath, notes[e.id]);
      const blob = await zip.generateAsync({ type: 'blob' });
      const a = document.createElement('a');
      a.href = URL.createObjectURL(blob);
      a.download = 'qa-harness-workspace.zip';
      a.click();
      URL.revokeObjectURL(a.href);
    } finally {
      setZipping(false);
    }
  };

  return (
    <div className="space-y-6">
      <div className="flex flex-wrap items-end justify-between gap-3">
        <div>
          <h1 className="flex items-center gap-2 text-2xl font-black">
            <NotebookPen className="text-[color:var(--brand)]" /> My Notebook
          </h1>
          <p className="mt-1 text-sm" style={{ color: 'var(--text-dim)' }}>
            Every lab solution, quiz answer, and note you've written — one file per task, ready to drop into your repo.
          </p>
        </div>
        {entries.length > 0 && (
          <button className="btn btn-primary" onClick={downloadZip} disabled={zipping}>
            <FolderDown size={16} /> {zipping ? 'Zipping…' : `Download all (${entries.length} files)`}
          </button>
        )}
      </div>

      <div className="flex items-start gap-2.5 rounded-xl border p-3 text-sm" style={{ background: 'color-mix(in srgb, var(--brand) 7%, var(--bg-elev))', borderColor: 'color-mix(in srgb, var(--brand) 25%, var(--border))' }}>
        <Info size={16} className="mt-0.5 shrink-0 text-[color:var(--brand)]" />
        <span style={{ color: 'var(--text-dim)' }}>
          This is for <b className="text-[color:var(--text)]">writing &amp; saving</b> your notes, answers, and lab solutions — not for running code.
          Run your Python in your editor or terminal (or Jupyter / Anaconda), then paste the result here and <b className="text-[color:var(--text)]">Download</b> it as its file.
        </span>
      </div>

      {entries.length === 0 ? (
        <div className="card p-10 text-center">
          <div className="text-4xl">📓</div>
          <h2 className="mt-3 text-lg font-bold">Your notebook is empty</h2>
          <p className="mx-auto mt-1 max-w-md text-sm" style={{ color: 'var(--text-dim)' }}>
            Open any module and use the <b>notebook</b> next to a lab to write and save your work.
            When a lab says <span className="font-mono text-xs">Save to phase-0/lab-1.1-notes.md</span>,
            write it here and download the exact file.
          </p>
          <Link to="/phase/0" className="btn btn-primary mt-5">Start Phase 0</Link>
        </div>
      ) : (
        <>
          <div className="flex flex-wrap gap-3 text-sm">
            <Stat n={entries.length} l="files written" />
            <Stat n={words.toLocaleString()} l="words" />
            <Stat n={byPhase.length} l="phases touched" />
          </div>

          {byPhase.map(([pnum, list]) => {
            const phase = index.phases.find((p) => p.num === pnum);
            const accent = accentOf(phase?.accent);
            return (
              <section key={pnum}>
                <h2 className="mb-2 flex items-center gap-2 text-sm font-bold">
                  <span className="text-lg">{phase?.emoji}</span>
                  Phase {pnum} · {phase?.short}
                  <span className="text-xs font-normal" style={{ color: 'var(--text-faint)' }}>({list.length})</span>
                </h2>
                <div className="grid gap-2.5 md:grid-cols-2">
                  {list.map((e) => {
                    const meta = TASK_META[e.type] || TASK_META.read;
                    const content = notes[e.id];
                    const preview = content.replace(/[#*`>_-]/g, '').replace(/\s+/g, ' ').trim().slice(0, 110);
                    return (
                      <div key={e.id} className="card flex flex-col gap-2 p-3.5">
                        <div className="flex items-center gap-2">
                          <span className={`grid h-7 w-7 shrink-0 place-items-center rounded-lg ring-1 ${meta.soft}`}>
                            <meta.Icon size={14} />
                          </span>
                          <div className="min-w-0 flex-1">
                            <div className="flex items-center gap-1.5 text-xs" style={{ color: 'var(--text-faint)' }}>
                              <FileText size={12} />
                              <span className="truncate font-mono">{e.savePath}</span>
                            </div>
                            <div className="truncate text-sm font-semibold">{e.title}</div>
                          </div>
                        </div>
                        <p className="line-clamp-2 text-xs" style={{ color: 'var(--text-dim)' }}>{preview || '…'}</p>
                        <div className="mt-auto flex items-center gap-2 pt-1">
                          <button className="btn btn-ghost border !py-1.5 text-xs" style={{ background: 'var(--bg-elev)' }} onClick={() => setOpenTask(e)}>
                            <Pencil size={13} /> Edit
                          </button>
                          <button className="btn btn-ghost border !py-1.5 text-xs" style={{ background: 'var(--bg-elev)' }} onClick={() => downloadTextFile(e.savePath, content)}>
                            <Download size={13} /> Download
                          </button>
                          <Link to={e.to} className="ml-auto text-xs font-semibold" style={{ color: 'var(--brand)' }}>Go to task →</Link>
                        </div>
                      </div>
                    );
                  })}
                </div>
              </section>
            );
          })}
        </>
      )}

      <AnimatePresence>
        {openTask && (
          <NotebookModal taskId={openTask.id} savePath={openTask.savePath} onClose={() => setOpenTask(null)} />
        )}
      </AnimatePresence>
    </div>
  );
}

function Stat({ n, l }) {
  return (
    <div className="rounded-xl border px-4 py-2" style={{ background: 'var(--bg-card)' }}>
      <span className="text-lg font-black tabular-nums">{n}</span>{' '}
      <span className="text-xs" style={{ color: 'var(--text-faint)' }}>{l}</span>
    </div>
  );
}
