import { Link } from 'react-router-dom';
import { motion } from 'framer-motion';
import { ArrowRight, GitBranch, Layers, ArrowDown, Boxes, Target, Workflow } from 'lucide-react';
import { DevVsQaDiagram, HarnessExamples, SixLayerStack } from '../components/HarnessDiagrams';

const ANALOGY = [
  ['System under test', 'A web app / REST API', 'An LLM, agent, or RAG system'],
  ['Driver', 'Selenium / Playwright WebDriver', 'An agent driver (Phase 4)'],
  ['Test data', 'Fixtures & seed data', 'A labelled eval dataset (Phase 2)'],
  ['Assertion', 'assertEquals — exact, pass/fail', 'A scorer / LLM-judge — graded, statistical'],
  ['Flake', 'Retry the flaky test', 'Non-determinism is inherent — measure a distribution'],
  ['Report', 'JUnit / Allure', 'An eval card + confidence interval (Phase 5)'],
];

export default function Harness() {
  return (
    <div className="space-y-6">
      {/* Hero */}
      <motion.section initial={{ opacity: 0, y: 10 }} animate={{ opacity: 1, y: 0 }} className="card overflow-hidden">
        <div className="p-6 sm:p-8" style={{ background: 'linear-gradient(140deg, color-mix(in srgb, var(--brand) 16%, var(--bg-card)), var(--bg-card))' }}>
          <div className="chip"><Boxes size={13} /> The big picture</div>
          <h1 className="mt-3 text-2xl font-black sm:text-3xl">What a test harness actually is</h1>
          <p className="mt-2 max-w-2xl text-sm leading-relaxed" style={{ color: 'var(--text-dim)' }}>
            A <b className="text-[color:var(--text)]">test harness</b> is the scaffolding that runs a system under test many
            times, records what happened, scores it, and reports the result — reproducibly. You already build these for web
            apps and APIs. In this bootcamp the <i>system under test</i> changes to an LLM or agent (it makes things up, costs
            money per run, and can change overnight), so the harness grows a few new layers. The engineering discipline is the same.
          </p>
        </div>
      </motion.section>

      {/* Analogy */}
      <section className="card p-5 sm:p-6">
        <h2 className="flex items-center gap-2 text-lg font-bold"><GitBranch size={18} className="text-[color:var(--brand)]" /> You already know this — the vocabulary just shifts</h2>
        <p className="mt-1 text-sm" style={{ color: 'var(--text-dim)' }}>Every concept maps to something you've done in test automation.</p>
        <div className="mt-4 overflow-x-auto">
          <table className="w-full text-sm">
            <thead>
              <tr style={{ color: 'var(--text-faint)' }}>
                <th className="py-2 pr-3 text-left font-semibold">Concept</th>
                <th className="py-2 pr-3 text-left font-semibold">Web / API testing</th>
                <th className="py-2 text-left font-semibold">AI / agent testing</th>
              </tr>
            </thead>
            <tbody>
              {ANALOGY.map((r) => (
                <tr key={r[0]} className="border-t" style={{ borderColor: 'var(--border)' }}>
                  <td className="py-2 pr-3 font-semibold">{r[0]}</td>
                  <td className="py-2 pr-3" style={{ color: 'var(--text-dim)' }}>{r[1]}</td>
                  <td className="py-2 font-medium">{r[2]}</td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>

        <div className="mt-6 border-t pt-5" style={{ borderColor: 'var(--border)' }}>
          <div className="mb-3 text-sm font-semibold">Same rig, different boxes — dev harness vs QA harness</div>
          <DevVsQaDiagram />
        </div>
      </section>

      {/* Real-world examples */}
      <section className="card p-5 sm:p-6">
        <h2 className="flex items-center gap-2 text-lg font-bold"><Workflow size={18} className="text-[color:var(--brand)]" /> Harnesses in the wild — 4 real examples</h2>
        <p className="mt-1 text-sm" style={{ color: 'var(--text-dim)' }}>
          Every one is the same loop — <b>tasks → drive → capture → score → report</b> — pointed at a different system and question.
        </p>
        <div className="mt-4">
          <HarnessExamples />
        </div>
      </section>

      {/* The 6 layers */}
      <section className="card p-5 sm:p-6">
        <h2 className="flex items-center gap-2 text-lg font-bold"><Layers size={18} className="text-[color:var(--brand)]" /> How it works — the 6 layers</h2>
        <p className="mt-1 text-sm" style={{ color: 'var(--text-dim)' }}>
          The standard pattern (SWE-bench, τ-bench, Inspect AI all use it). Each layer has one job and can be swapped
          without touching the others — normal software architecture applied to the agent-test problem.
        </p>
        <div className="mt-4">
          <SixLayerStack />
        </div>
        <div className="mt-4 flex items-start gap-2.5 rounded-xl border p-3 text-sm" style={{ background: 'color-mix(in srgb, #22d3ee 8%, var(--bg-elev))', borderColor: 'color-mix(in srgb, #22d3ee 30%, var(--border))' }}>
          <ArrowDown size={16} className="mt-0.5 shrink-0 text-cyan-400" />
          <span style={{ color: 'var(--text-dim)' }}>
            <b className="text-[color:var(--text)]">Trace is the contract.</b> The Capture layer emits a Trace; everything above
            it (scorers, orchestration, reporting) only speaks Trace. That decoupling is why you can replay a saved run through
            new scorers without ever launching an agent — the key to fast, cheap, reproducible eval.
          </span>
        </div>
      </section>

      {/* Why it matters professionally */}
      <section className="card p-5 sm:p-6">
        <h2 className="flex items-center gap-2 text-lg font-bold"><Target size={18} className="text-[color:var(--brand)]" /> Why this makes you hireable</h2>
        <div className="mt-3 grid gap-3 sm:grid-cols-3">
          {[
            ['Almost nobody has built one', 'Most "AI testers" have run a few prompts in a notebook. A reproducible, multi-layer harness with an honest confidence interval is rare — and exactly what teams shipping LLM features need.'],
            ['It transfers to any agent', 'Swap the Driver and you can test Copilot CLI, Claude Code, an internal RAG bot, or your own agent. The 5 layers above stay the same.'],
            ['It speaks to leadership', 'Scorers map to ISO/IEC 25010 quality traits; a quality-bar policy maps risk to a go/no-go gate. You can justify eval scope to an auditor or a VP, not just to other engineers.'],
          ].map(([t, d]) => (
            <div key={t} className="rounded-xl border p-4" style={{ background: 'var(--bg-elev)' }}>
              <div className="text-sm font-bold">{t}</div>
              <p className="mt-1 text-xs leading-relaxed" style={{ color: 'var(--text-dim)' }}>{d}</p>
            </div>
          ))}
        </div>
      </section>

      {/* CTA */}
      <div className="flex flex-col items-center gap-3 rounded-2xl border-2 border-dashed p-8 text-center" style={{ borderColor: 'color-mix(in srgb, var(--brand) 40%, var(--border))' }}>
        <p className="max-w-xl text-sm" style={{ color: 'var(--text-dim)' }}>
          Every phase builds one part of this picture. Phase 0 makes you fluent in the system under test; Phase 4 builds the
          Driver &amp; Capture; Phase 5 assembles the whole harness end-to-end.
        </p>
        <div className="flex flex-wrap justify-center gap-2">
          <Link to="/phase/0" className="btn btn-primary">Start Phase 0 <ArrowRight size={16} /></Link>
          <Link to="/glossary" className="btn btn-ghost border" style={{ background: 'var(--bg-card)' }}>Open the glossary</Link>
        </div>
      </div>
    </div>
  );
}
