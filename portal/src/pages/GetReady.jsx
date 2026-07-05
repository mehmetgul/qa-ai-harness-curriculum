import { useMemo } from 'react';
import { Link } from 'react-router-dom';
import { motion } from 'framer-motion';
import {
  Rocket, Cpu, Package, KeyRound, UserPlus, Wallet, ExternalLink, Check,
  ArrowRight, Info, ShieldCheck, Terminal,
} from 'lucide-react';
import { useProgress } from '../store/useProgress';
import ProgressRing from '../components/ProgressRing';
import Markdown from '../components/Markdown';

const TAG_STYLE = {
  Required: 'bg-rose-500/15 text-rose-300',
  'Phase 1+': 'bg-violet-500/15 text-violet-300',
  'Phase 4+': 'bg-cyan-500/15 text-cyan-300',
  Optional: 'bg-slate-500/15 text-slate-300',
};

const SOFTWARE = [
  { id: 'sw-python', name: 'Python 3.11+', tag: 'Required', desc: 'The bootcamp is Python-first — most LLM/eval tooling is. Use the built-in venv, or Anaconda if you prefer (optional, below).', link: 'https://www.python.org/downloads/', linkLabel: 'python.org/downloads', check: 'python3 --version' },
  { id: 'sw-git', name: 'Git', tag: 'Required', desc: 'Version control for every deliverable. Pairs with your GitHub account below.', link: 'https://git-scm.com/downloads', linkLabel: 'git-scm.com', check: 'git --version' },
  { id: 'sw-editor', name: 'VS Code (or your editor)', tag: 'Required', desc: 'With the Python extension. PyCharm / IntelliJ work too — use what you know.', link: 'https://code.visualstudio.com/', linkLabel: 'code.visualstudio.com' },
  { id: 'sw-anaconda', name: 'Anaconda / Jupyter', tag: 'Optional', desc: 'Prefer an all-in-one, interactive way to run and tinker with lab code (notebooks, quick plots)? Anaconda bundles Python + Jupyter. Plain venv works fine too — pick whichever you like. If you use Anaconda, run the pip install inside a conda environment.', link: 'https://www.anaconda.com/download', linkLabel: 'anaconda.com/download' },
  { id: 'sw-claude', name: 'Claude Code', tag: 'Phase 1+', desc: 'Your daily driver from Phase 1 — skills, sub-agents, MCP, hooks.', link: 'https://code.claude.com/docs', linkLabel: 'code.claude.com/docs' },
  { id: 'sw-docker', name: 'Docker', tag: 'Phase 4+', desc: 'For containerized driver/capture + harness work. Install when you reach Phase 4.', link: 'https://www.docker.com/products/docker-desktop/', linkLabel: 'docker.com' },
];

const ACCOUNTS = [
  { id: 'acc-github', name: 'GitHub', tag: 'Required', cost: 'Free', desc: 'Hosts your work and your public portfolio — the portfolio IS the qualification.', link: 'https://github.com/join' },
  { id: 'acc-anthropic', name: 'Anthropic / Claude', tag: 'Required', cost: '~$20/mo Pro or Max (or ~$10 API)', desc: 'Claude Code + the Anthropic API. A $5 free trial gets you started.', link: 'https://console.anthropic.com' },
  { id: 'acc-openai', name: 'OpenAI', tag: 'Required', cost: 'Add $20 credit', desc: 'GPT models via API. No free credit — add $20 to start.', link: 'https://platform.openai.com' },
  { id: 'acc-google', name: 'Google AI Studio', tag: 'Required', cost: 'Free tier', desc: 'Gemini models. The generous free tier covers most early phases.', link: 'https://aistudio.google.com' },
  { id: 'acc-langfuse', name: 'Langfuse', tag: 'Phase 4+', cost: 'Free (cloud or self-host)', desc: 'Tracing & observability for your harness, from Phase 4 on.', link: 'https://langfuse.com' },
];

const KEYS = [
  { id: 'key-openai', env: 'OPENAI_API_KEY', link: 'https://platform.openai.com/api-keys', linkLabel: 'platform.openai.com/api-keys', note: 'Add $20 credit first — no free tier.' },
  { id: 'key-anthropic', env: 'ANTHROPIC_API_KEY', link: 'https://console.anthropic.com/settings/keys', linkLabel: 'console.anthropic.com/settings/keys', note: '$5 free trial; add credit for safety.' },
  { id: 'key-google', env: 'GOOGLE_API_KEY', link: 'https://aistudio.google.com/apikey', linkLabel: 'aistudio.google.com/apikey', note: 'Free tier is plenty to begin.' },
];

const ENV_SNIPPET = '```bash\n# .env  (never commit this — add it to .gitignore)\nOPENAI_API_KEY=sk-...REPLACE_ME\nANTHROPIC_API_KEY=sk-ant-...REPLACE_ME\nGOOGLE_API_KEY=...REPLACE_ME\n```';
const PIP_SNIPPET = '```bash\npython3 -m venv .venv\nsource .venv/bin/activate          # Windows: .venv\\Scripts\\activate\n\npip install --upgrade pip\npip install openai anthropic google-genai python-dotenv tiktoken rich pydantic\n```';

const HARDWARE = [
  'Any laptop from the last 5 years — macOS, Linux, or Windows + WSL',
  '8 GB RAM minimum (16 GB recommended)',
  '20 GB free disk space',
  'A reliable internet connection',
];

const BUDGET = [
  ['Anthropic / Claude (Pro or Max)', '~$20/mo', 'Phase 1+ (or ~$10 API)'],
  ['OpenAI API credit', '$20 to start', 'Required'],
  ['Google Gemini', 'Free tier', 'Optional'],
  ['GitHub Copilot subscription', '$10/mo', 'Optional (Phase 5 tests it)'],
  ['Domain for portfolio site', '$12/yr', 'Optional (Phase 8)'],
];

// Every item the readiness ring counts.
export const SETUP_IDS = [...SOFTWARE, ...ACCOUNTS].map((x) => x.id).concat(KEYS.map((k) => k.id));
const ALL_IDS = SETUP_IDS;

export default function GetReady() {
  const setup = useProgress((s) => s.setup);
  const toggle = useProgress((s) => s.toggleSetup);
  const profile = useProgress((s) => s.profile);

  const done = useMemo(() => ALL_IDS.filter((id) => setup[id]).length, [setup]);
  const pct = done / ALL_IDS.length;
  const ready = done === ALL_IDS.length;

  return (
    <div className="space-y-6">
      {/* Hero */}
      <motion.section initial={{ opacity: 0, y: 10 }} animate={{ opacity: 1, y: 0 }} className="card overflow-hidden">
        <div className="flex flex-col gap-6 p-6 sm:flex-row sm:items-center sm:p-8">
          <ProgressRing value={pct} size={96} stroke={9} className="stroke-[url(#rgrad)]">
            <svg width="0" height="0"><defs><linearGradient id="rgrad" x1="0" y1="0" x2="1" y2="1"><stop offset="0%" stopColor="var(--brand)" /><stop offset="100%" stopColor="var(--brand-2)" /></linearGradient></defs></svg>
            <div className="text-center"><div className="text-xl font-black">{done}/{ALL_IDS.length}</div><div className="text-[10px] uppercase tracking-wide" style={{ color: 'var(--text-faint)' }}>ready</div></div>
          </ProgressRing>
          <div className="min-w-0 flex-1">
            <div className="chip"><Rocket size={13} /> Before you start</div>
            <h1 className="mt-3 text-2xl font-black sm:text-3xl">Get your machine bootcamp-ready</h1>
            <p className="mt-1.5 text-sm" style={{ color: 'var(--text-dim)' }}>
              {ready
                ? "You're fully set up. Time to dive into Phase 0. 🎉"
                : `A one-time setup, ${profile?.name ? profile.name + ', ' : ''}~30–45 min. Tick each item as you go — it saves automatically.`}
            </p>
            <div className="mt-4 flex flex-wrap gap-2">
              <a href="#software" className="chip">🧰 Software</a>
              <a href="#accounts" className="chip">🔑 Accounts</a>
              <a href="#keys" className="chip">🗝️ API keys</a>
              <a href="#budget" className="chip">💸 Budget</a>
            </div>
          </div>
          {ready && (
            <Link to="/phase/0" className="btn btn-primary shrink-0">Start Phase 0 <ArrowRight size={16} /></Link>
          )}
        </div>
      </motion.section>

      {/* Prereqs at a glance */}
      <div className="grid gap-4 sm:grid-cols-2">
        <InfoCard icon={<Cpu size={17} className="text-sky-400" />} title="Hardware">
          <ul className="mt-1 space-y-1.5 text-sm" style={{ color: 'var(--text-dim)' }}>
            {HARDWARE.map((h) => (
              <li key={h} className="flex gap-2"><span className="mt-1.5 h-1.5 w-1.5 shrink-0 rounded-full bg-sky-400" />{h}</li>
            ))}
          </ul>
        </InfoCard>
        <InfoCard icon={<Info size={17} className="text-emerald-400" />} title="What you don't need">
          <ul className="mt-1 space-y-1.5 text-sm" style={{ color: 'var(--text-dim)' }}>
            <li className="flex gap-2"><span className="mt-1.5 h-1.5 w-1.5 shrink-0 rounded-full bg-emerald-400" /><b className="text-[color:var(--text)]">No GPU</b> and no ML degree.</li>
            <li className="flex gap-2"><span className="mt-1.5 h-1.5 w-1.5 shrink-0 rounded-full bg-emerald-400" /><b className="text-[color:var(--text)]">No specific IDE</b> — VS Code, PyCharm, or your editor of choice.</li>
            <li className="flex gap-2"><span className="mt-1.5 h-1.5 w-1.5 shrink-0 rounded-full bg-emerald-400" />You can start with just Python + Git + the free Gemini tier.</li>
          </ul>
        </InfoCard>
      </div>

      {/* Software */}
      <Section id="software" icon={<Package size={18} className="text-[color:var(--brand)]" />} title="1 · Install this software" subtitle="Tick each once it's installed.">
        <div className="grid gap-2.5">
          {SOFTWARE.map((s) => (
            <CheckRow key={s.id} id={s.id} checked={!!setup[s.id]} onToggle={() => toggle(s.id)} title={s.name} tag={s.tag} desc={s.desc} link={s.link} linkLabel={s.linkLabel} mono={s.check} />
          ))}
        </div>
        <div className="mt-3">
          <div className="mb-1 flex items-center gap-1.5 text-xs font-semibold" style={{ color: 'var(--text-faint)' }}>
            <Terminal size={13} /> Then create a venv &amp; install the Python packages:
          </div>
          <Markdown source={PIP_SNIPPET} />
        </div>
        <Link
          to="/phase/0/module/m2"
          className="mt-3 flex items-center gap-3 rounded-xl border p-3 text-sm transition-colors hover:border-[color:var(--brand)]"
          style={{ background: 'var(--bg-elev)' }}
        >
          <Info size={16} className="shrink-0 text-[color:var(--brand)]" />
          <span className="min-w-0 flex-1">
            <b>This page is your checklist.</b> For the full guided walkthrough — every command,
            a smoke test that verifies all three providers, and the commit-your-setup lab —
            do <span className="font-semibold text-[color:var(--brand)]">Phase 0 · Module 2</span>.
          </span>
          <ArrowRight size={15} className="shrink-0 opacity-50" />
        </Link>
      </Section>

      {/* Accounts */}
      <Section id="accounts" icon={<UserPlus size={18} className="text-[color:var(--brand)]" />} title="2 · Create these accounts" subtitle="Free to sign up; some need paid credit to use.">
        <div className="grid gap-2.5">
          {ACCOUNTS.map((a) => (
            <CheckRow key={a.id} id={a.id} checked={!!setup[a.id]} onToggle={() => toggle(a.id)} title={a.name} tag={a.tag} desc={a.desc} link={a.link} linkLabel={new URL(a.link).host} pill={a.cost} />
          ))}
        </div>
      </Section>

      {/* API keys */}
      <Section id="keys" icon={<KeyRound size={18} className="text-[color:var(--brand)]" />} title="3 · Get your API keys" subtitle="Create one key per provider, then drop them in a .env file.">
        <div className="grid gap-2.5">
          {KEYS.map((k) => (
            <CheckRow key={k.id} id={k.id} checked={!!setup[k.id]} onToggle={() => toggle(k.id)} title={k.env} titleMono desc={k.note} link={k.link} linkLabel={k.linkLabel} />
          ))}
        </div>
        <div className="mt-3">
          <Markdown source={ENV_SNIPPET} />
          <div className="mt-2 flex items-start gap-2 rounded-xl border p-3 text-sm" style={{ background: 'color-mix(in srgb, #f59e0b 8%, var(--bg-elev))', borderColor: 'color-mix(in srgb, #f59e0b 30%, var(--border))' }}>
            <ShieldCheck size={16} className="mt-0.5 shrink-0 text-amber-400" />
            <span style={{ color: 'var(--text-dim)' }}>
              <b className="text-[color:var(--text)]">Never commit API keys.</b> Keep them in <code className="font-mono">.env</code> and add <code className="font-mono">.env</code> to <code className="font-mono">.gitignore</code>. If a key leaks, rotate it immediately.
            </span>
          </div>
        </div>
      </Section>

      {/* Budget */}
      <Section id="budget" icon={<Wallet size={18} className="text-[color:var(--brand)]" />} title="4 · Budget" subtitle="~$80–100 total across the whole bootcamp. You can finish for under ~$60 if disciplined.">
        <div className="overflow-x-auto">
          <table className="w-full text-sm">
            <thead>
              <tr style={{ color: 'var(--text-faint)' }}>
                <th className="py-2 text-left font-semibold">Item</th>
                <th className="py-2 text-left font-semibold">Cost</th>
                <th className="py-2 text-left font-semibold">Notes</th>
              </tr>
            </thead>
            <tbody>
              {BUDGET.map((r) => (
                <tr key={r[0]} className="border-t" style={{ borderColor: 'var(--border)' }}>
                  <td className="py-2 pr-3">{r[0]}</td>
                  <td className="py-2 pr-3 font-semibold">{r[1]}</td>
                  <td className="py-2" style={{ color: 'var(--text-dim)' }}>{r[2]}</td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      </Section>

      {/* CTA */}
      <div className="card flex flex-col items-center gap-3 p-8 text-center">
        <div className="text-4xl">{ready ? '🚀' : '🧭'}</div>
        <h2 className="text-lg font-bold">{ready ? "You're ready — let's build." : `${done}/${ALL_IDS.length} set up`}</h2>
        <p className="max-w-md text-sm" style={{ color: 'var(--text-dim)' }}>
          {ready ? 'Everything checks out. Phase 0 gets you calling every major LLM provider within the hour.' : "You don't have to finish setup to start reading — but do it before the first lab."}
        </p>
        <Link to="/phase/0" className="btn btn-primary mt-1">Go to Phase 0 <ArrowRight size={16} /></Link>
      </div>
    </div>
  );
}

function Section({ id, icon, title, subtitle, children }) {
  return (
    <motion.section id={id} initial={{ opacity: 0, y: 8 }} whileInView={{ opacity: 1, y: 0 }} viewport={{ once: true, margin: '-60px' }} className="card scroll-mt-24 p-5 sm:p-6">
      <div className="mb-4 flex items-center gap-2.5">
        <span className="grid h-9 w-9 place-items-center rounded-xl" style={{ background: 'color-mix(in srgb, var(--brand) 12%, transparent)' }}>{icon}</span>
        <div>
          <h2 className="font-bold">{title}</h2>
          {subtitle && <p className="text-xs" style={{ color: 'var(--text-faint)' }}>{subtitle}</p>}
        </div>
      </div>
      {children}
    </motion.section>
  );
}

function InfoCard({ icon, title, children }) {
  return (
    <div className="card p-5">
      <div className="flex items-center gap-2 font-bold">{icon} {title}</div>
      {children}
    </div>
  );
}

function CheckRow({ checked, onToggle, title, titleMono, tag, desc, link, linkLabel, mono, pill }) {
  return (
    <div
      className="flex items-start gap-3 rounded-xl border p-3 transition-colors"
      style={{ background: 'var(--bg-elev)', borderColor: checked ? 'color-mix(in srgb, var(--brand) 40%, var(--border))' : 'var(--border)' }}
    >
      <button
        onClick={onToggle}
        className="mt-0.5 grid h-6 w-6 shrink-0 place-items-center rounded-full border-2 transition-transform hover:scale-110"
        style={{ background: checked ? 'var(--brand)' : 'transparent', borderColor: checked ? 'var(--brand)' : 'var(--border)' }}
      >
        {checked && <Check size={14} className="text-white" strokeWidth={3} />}
      </button>
      <div className="min-w-0 flex-1">
        <div className="flex flex-wrap items-center gap-2">
          <span className={`font-semibold ${titleMono ? 'font-mono text-sm' : ''} ${checked ? 'opacity-70' : ''}`}>{title}</span>
          {tag && <span className={`rounded-md px-1.5 py-0.5 text-[10px] font-bold uppercase tracking-wide ${TAG_STYLE[tag] || TAG_STYLE.Optional}`}>{tag}</span>}
          {pill && <span className="rounded-md px-1.5 py-0.5 text-[11px] font-medium" style={{ background: 'var(--bg-card)', color: 'var(--text-dim)' }}>{pill}</span>}
        </div>
        {desc && <p className="mt-0.5 text-xs" style={{ color: 'var(--text-dim)' }}>{desc}</p>}
        <div className="mt-1.5 flex flex-wrap items-center gap-3">
          {link && (
            <a href={link} target="_blank" rel="noreferrer noopener" className="inline-flex items-center gap-1 text-xs font-semibold" style={{ color: 'var(--brand)' }}>
              {linkLabel} <ExternalLink size={11} />
            </a>
          )}
          {mono && <code className="rounded px-1.5 py-0.5 font-mono text-[11px]" style={{ background: 'var(--code-bg)', color: 'var(--text-dim)' }}>{mono}</code>}
        </div>
      </div>
    </div>
  );
}
