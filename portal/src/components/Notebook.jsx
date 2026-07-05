import { useRef, useState } from 'react';
import { motion, AnimatePresence } from 'framer-motion';
import { FileText, Download, Copy, Check, Maximize2, X, Eye, PenLine, Save } from 'lucide-react';
import { useProgress } from '../store/useProgress';
import Markdown from './Markdown';

export function basename(path) {
  return (path || 'notes.md').split('/').pop();
}

export function downloadTextFile(path, content) {
  const blob = new Blob([content ?? ''], { type: 'text/plain;charset=utf-8' });
  const a = document.createElement('a');
  a.href = URL.createObjectURL(blob);
  a.download = basename(path);
  document.body.appendChild(a);
  a.click();
  a.remove();
  URL.revokeObjectURL(a.href);
}

function useNote(taskId) {
  const value = useProgress((s) => s.notes[taskId] || '');
  const setNote = useProgress((s) => s.setNote);
  return [value, (v) => setNote(taskId, v)];
}

// Tracks a brief "editing → saved" status so the user gets clear save feedback.
// The value is written to the store on every keystroke (never lost); this just
// makes the save state visible and gives an explicit Save button.
function useSaveStatus(setValueRaw) {
  const [status, setStatus] = useState('saved'); // 'saved' | 'editing'
  const timer = useRef(null);
  const onChange = (v) => {
    setValueRaw(v);
    setStatus('editing');
    clearTimeout(timer.current);
    timer.current = setTimeout(() => setStatus('saved'), 800);
  };
  const saveNow = () => {
    clearTimeout(timer.current);
    setStatus('saved');
  };
  return { status, onChange, saveNow };
}

function SaveButton({ status, onSave, className = '' }) {
  const saved = status === 'saved';
  return (
    <button
      onClick={onSave}
      className={`btn ${saved ? 'btn-ghost border' : 'btn-primary'} !px-2.5 !py-1 text-xs ${className}`}
      style={saved ? { background: 'var(--bg-elev)', color: 'var(--text-dim)' } : undefined}
      title="Save to My Notebook"
    >
      {saved ? <Check size={13} className="text-emerald-400" /> : <Save size={13} />}
      {saved ? 'Saved' : 'Save'}
    </button>
  );
}

// Compact editor shown inline with each lab.
export function NotebookField({ taskId, savePath, placeholder }) {
  const [value, setValueRaw] = useNote(taskId);
  const { status, onChange, saveNow } = useSaveStatus(setValueRaw);
  const [copied, setCopied] = useState(false);
  const [open, setOpen] = useState(false);
  const words = value.trim() ? value.trim().split(/\s+/).length : 0;

  const copy = async () => {
    try {
      await navigator.clipboard.writeText(value);
      setCopied(true);
      setTimeout(() => setCopied(false), 1400);
    } catch { /* blocked */ }
  };

  return (
    <div className="mt-1">
      {savePath && (
        <div className="mb-1.5 flex items-center gap-1.5 text-[11px]" style={{ color: 'var(--text-faint)' }}>
          <FileText size={12} />
          <span className="truncate font-mono">{savePath}</span>
        </div>
      )}
      <textarea
        value={value}
        onChange={(e) => onChange(e.target.value)}
        onBlur={saveNow}
        placeholder={placeholder || 'Write your answer / notes here…'}
        rows={4}
        className="w-full resize-y rounded-lg border bg-transparent p-2 font-mono text-xs leading-relaxed outline-none focus:ring-1"
        style={{ background: 'var(--bg-card)', '--tw-ring-color': 'var(--brand)' }}
      />
      <div className="mt-1.5 flex items-center gap-2">
        <span className="flex items-center gap-1 text-[10px]" style={{ color: status === 'saved' && value ? 'var(--text-faint)' : 'var(--text-faint)' }}>
          {status === 'editing' ? (
            <><span className="h-1.5 w-1.5 animate-pulse rounded-full bg-amber-400" /> Saving…</>
          ) : value ? (
            <><Check size={11} className="text-emerald-400" /> Saved to My Notebook · {words} word{words === 1 ? '' : 's'}</>
          ) : (
            'Type here — it saves automatically'
          )}
        </span>
        <div className="ml-auto flex items-center gap-1">
          <SaveButton status={status} onSave={saveNow} />
          <IconBtn title="Open full editor" onClick={() => setOpen(true)}><Maximize2 size={13} /></IconBtn>
          <IconBtn title="Copy" onClick={copy}>{copied ? <Check size={13} className="text-emerald-400" /> : <Copy size={13} />}</IconBtn>
          <IconBtn title={`Download ${basename(savePath)}`} onClick={() => downloadTextFile(savePath, value)} disabled={!value}><Download size={13} /></IconBtn>
        </div>
      </div>
      <AnimatePresence>
        {open && <NotebookModal taskId={taskId} savePath={savePath} onClose={() => setOpen(false)} />}
      </AnimatePresence>
    </div>
  );
}

function IconBtn({ children, ...props }) {
  return (
    <button
      {...props}
      className="grid h-6 w-6 place-items-center rounded-md border transition-colors disabled:opacity-40 hover:border-[color:var(--brand)]"
      style={{ background: 'var(--bg-elev)', color: 'var(--text-dim)' }}
    >
      {children}
    </button>
  );
}

// Full-screen split editor + live markdown preview.
export function NotebookModal({ taskId, savePath, onClose }) {
  const [value, setValueRaw] = useNote(taskId);
  const { status, onChange, saveNow } = useSaveStatus(setValueRaw);
  const [tab, setTab] = useState('write'); // mobile tab
  const [copied, setCopied] = useState(false);
  const words = value.trim() ? value.trim().split(/\s+/).length : 0;
  const isMd = basename(savePath).endsWith('.md') || !basename(savePath).includes('.');

  const copy = async () => {
    try { await navigator.clipboard.writeText(value); setCopied(true); setTimeout(() => setCopied(false), 1400); } catch { /* */ }
  };

  return (
    <motion.div
      className="fixed inset-0 z-50 flex items-center justify-center p-3 sm:p-6"
      style={{ background: 'rgba(0,0,0,0.6)' }}
      initial={{ opacity: 0 }} animate={{ opacity: 1 }} exit={{ opacity: 0 }}
      onClick={onClose}
    >
      <motion.div
        className="card flex h-full max-h-[85vh] w-full max-w-5xl flex-col overflow-hidden"
        initial={{ scale: 0.96, y: 10 }} animate={{ scale: 1, y: 0 }} exit={{ scale: 0.96, opacity: 0 }}
        onClick={(e) => e.stopPropagation()}
      >
        <div className="flex items-center gap-2 border-b px-4 py-3">
          <FileText size={16} className="text-[color:var(--brand)]" />
          <span className="truncate font-mono text-sm">{savePath}</span>
          <span className="hidden items-center gap-1 text-xs sm:inline-flex" style={{ color: 'var(--text-faint)' }}>
            {status === 'editing'
              ? <>· <span className="h-1.5 w-1.5 animate-pulse rounded-full bg-amber-400" /> Saving…</>
              : <>· <Check size={12} className="text-emerald-400" /> Saved · {words} words</>}
          </span>
          <div className="ml-auto flex items-center gap-1.5">
            {isMd && (
              <div className="mr-1 flex rounded-lg border p-0.5 lg:hidden" style={{ background: 'var(--bg-elev)' }}>
                <TabBtn active={tab === 'write'} onClick={() => setTab('write')}><PenLine size={13} /> Write</TabBtn>
                <TabBtn active={tab === 'preview'} onClick={() => setTab('preview')}><Eye size={13} /> Preview</TabBtn>
              </div>
            )}
            <SaveButton status={status} onSave={saveNow} className="!py-1.5" />
            <button className="btn btn-ghost !px-2 !py-1.5 border text-xs" style={{ background: 'var(--bg-elev)' }} onClick={copy}>
              {copied ? <Check size={14} className="text-emerald-400" /> : <Copy size={14} />} Copy
            </button>
            <button className="btn btn-ghost !px-2.5 !py-1.5 border text-xs" style={{ background: 'var(--bg-elev)' }} onClick={() => downloadTextFile(savePath, value)}>
              <Download size={14} /> Download
            </button>
            <button className="btn btn-ghost !p-2" onClick={onClose}><X size={18} /></button>
          </div>
        </div>

        <div className="grid min-h-0 flex-1 lg:grid-cols-2">
          <div className={`min-h-0 flex-col ${tab === 'write' || !isMd ? 'flex' : 'hidden'} lg:flex`}>
            <textarea
              value={value}
              onChange={(e) => onChange(e.target.value)}
              onBlur={saveNow}
              placeholder="# My notes&#10;&#10;Write in Markdown — it renders live on the right."
              className="h-full w-full resize-none border-0 bg-transparent p-4 font-mono text-sm leading-relaxed outline-none"
              autoFocus
            />
          </div>
          {isMd && (
            <div className={`min-h-0 overflow-y-auto border-l p-4 ${tab === 'preview' ? 'block' : 'hidden'} lg:block`} style={{ background: 'var(--bg-elev)' }}>
              {value.trim() ? <Markdown source={value} /> : <p className="text-sm" style={{ color: 'var(--text-faint)' }}>Preview appears here…</p>}
            </div>
          )}
        </div>
      </motion.div>
    </motion.div>
  );
}

function TabBtn({ active, children, ...props }) {
  return (
    <button
      {...props}
      className="flex items-center gap-1 rounded-md px-2 py-1 text-xs font-semibold"
      style={{ background: active ? 'var(--bg-card)' : 'transparent', color: active ? 'var(--text)' : 'var(--text-faint)' }}
    >
      {children}
    </button>
  );
}
