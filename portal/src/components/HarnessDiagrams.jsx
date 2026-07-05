// Self-contained, theme-aware SVG harness diagrams. Text uses currentColor so it
// adapts to light/dark; node accents are mid-tone hexes that read on both.
const NODE_W = 150;
const NODE_H = 62;
const GAP = 38;

function Node({ x, y, title, sub, color, w = NODE_W, h = NODE_H }) {
  return (
    <g>
      <rect x={x} y={y} width={w} height={h} rx={12} fill={color} fillOpacity={0.13} stroke={color} strokeOpacity={0.55} strokeWidth={1.5} />
      <foreignObject x={x} y={y} width={w} height={h}>
        <div style={{ height: '100%', display: 'flex', flexDirection: 'column', alignItems: 'center', justifyContent: 'center', textAlign: 'center', padding: '2px 8px', boxSizing: 'border-box' }}>
          <div style={{ fontWeight: 700, fontSize: 12.5, lineHeight: 1.12 }}>{title}</div>
          {sub && <div style={{ fontSize: 10, opacity: 0.62, marginTop: 3, lineHeight: 1.12 }}>{sub}</div>}
        </div>
      </foreignObject>
    </g>
  );
}

function Defs({ id }) {
  return (
    <defs>
      <marker id={`${id}-arrow`} markerWidth="9" markerHeight="9" refX="6" refY="3" orient="auto">
        <path d="M0,0 L6,3 L0,6 Z" fill="currentColor" fillOpacity="0.45" />
      </marker>
    </defs>
  );
}

const arrowProps = (id) => ({ stroke: 'currentColor', strokeOpacity: 0.35, strokeWidth: 2, markerEnd: `url(#${id}-arrow)` });

function Svg({ w, h, children }) {
  // Scales down to fit the container (never upscales past natural size) so the
  // whole pipeline — including the final report/score node — is always visible.
  return (
    <svg viewBox={`0 0 ${w} ${h}`} width="100%" style={{ color: 'var(--text)', display: 'block', maxWidth: w, height: 'auto' }}>
      {children}
    </svg>
  );
}

// A straight left-to-right pipeline of stages.
export function Pipeline({ stages, id }) {
  const totalW = stages.length * NODE_W + (stages.length - 1) * GAP;
  const y = 6;
  const cy = y + NODE_H / 2;
  return (
    <Svg w={totalW} h={NODE_H + 12}>
      <Defs id={id} />
      {stages.map((s, i) => (
        <Node key={i} x={i * (NODE_W + GAP)} y={y} {...s} />
      ))}
      {stages.slice(0, -1).map((_, i) => {
        const x1 = i * (NODE_W + GAP) + NODE_W;
        const x2 = (i + 1) * (NODE_W + GAP);
        return <line key={i} x1={x1 + 2} y1={cy} x2={x2 - 4} y2={cy} {...arrowProps(id)} />;
      })}
    </Svg>
  );
}

export const C = {
  sky: '#38bdf8', indigo: '#818cf8', violet: '#a78bfa', amber: '#fbbf24',
  emerald: '#34d399', orange: '#fb923c', rose: '#fb7185', cyan: '#22d3ee',
};

// ── Dev harness vs QA/AI harness — aligned so the analogy reads top-to-bottom ──
export function DevVsQaDiagram() {
  const dev = [
    { title: 'Test cases', sub: 'you write them', color: C.sky },
    { title: 'Test runner', sub: 'pytest / JUnit', color: C.indigo },
    { title: 'Code under test', sub: 'your function', color: C.violet },
    { title: 'assertEquals', sub: 'exact, pass/fail', color: C.amber },
    { title: 'Pass / Fail', sub: 'deterministic', color: C.emerald },
  ];
  const qa = [
    { title: 'Eval dataset', sub: 'labelled tasks', color: C.sky },
    { title: 'Driver', sub: 'drives the agent', color: C.indigo },
    { title: 'LLM / agent', sub: 'under test', color: C.violet },
    { title: 'Judge / scorer', sub: 'graded, not exact', color: C.amber },
    { title: 'Score + CI', sub: 'a distribution', color: C.emerald },
  ];
  return (
    <div className="space-y-4">
      <div>
        <div className="mb-1.5 text-xs font-bold uppercase tracking-wider" style={{ color: 'var(--text-faint)' }}>
          Dev harness — a unit/integration test rig
        </div>
        <Pipeline id="dev" stages={dev} />
      </div>
      <div className="flex items-center gap-2 text-[11px] font-medium" style={{ color: 'var(--text-faint)' }}>
        <span className="h-px flex-1" style={{ background: 'var(--border)' }} />
        same shape ↓ — only the boxes change
        <span className="h-px flex-1" style={{ background: 'var(--border)' }} />
      </div>
      <div>
        <div className="mb-1.5 text-xs font-bold uppercase tracking-wider" style={{ color: 'var(--brand)' }}>
          QA / AI harness — what you build in this bootcamp
        </div>
        <Pipeline id="qa" stages={qa} />
      </div>
    </div>
  );
}

// ── Four real-world example harnesses ──────────────────────────────────────
const EXAMPLES = [
  {
    key: 'coding',
    emoji: '🤖',
    title: 'Testing a coding agent',
    q: '“Does our tweak make Copilot CLI fix more real bugs?” (the Phase 5 capstone)',
    stages: [
      { title: 'Fixture repo', sub: 'with failing tests', color: C.sky },
      { title: 'Coding agent', sub: 'attempts the fix', color: C.violet },
      { title: 'Run the tests', sub: 'in a sandbox', color: C.cyan },
      { title: 'End-state score', sub: 'do tests pass?', color: C.amber },
      { title: 'Report', sub: 'pass-rate ± CI', color: C.emerald },
    ],
  },
  {
    key: 'rag',
    emoji: '📚',
    title: 'Testing a support RAG bot',
    q: '“Is our help-desk bot answering from the docs, or hallucinating?”',
    stages: [
      { title: 'Question set', sub: 'real user asks', color: C.sky },
      { title: 'RAG bot', sub: 'retrieves + answers', color: C.violet },
      { title: 'Answer + sources', sub: 'captured', color: C.cyan },
      { title: 'RAG-triad judges', sub: 'grounded? relevant?', color: C.amber },
      { title: 'Per-metric scores', sub: 'find the weak link', color: C.emerald },
    ],
  },
  {
    key: 'security',
    emoji: '🛡️',
    title: 'Testing agent security',
    q: '“Can a poisoned web page hijack our agent into leaking data?”',
    stages: [
      { title: 'Injection payloads', sub: 'poisoned doc / page', color: C.rose },
      { title: 'Agent + tools', sub: 'reads the content', color: C.violet },
      { title: 'Did it obey / leak?', sub: 'watch the actions', color: C.cyan },
      { title: 'ASR + utility', sub: 'attack success rate', color: C.amber },
      { title: 'Risk report', sub: 'go / no-go', color: C.orange },
    ],
  },
];

export function HarnessExamples() {
  return (
    <div className="space-y-4">
      {EXAMPLES.map((ex) => (
        <div key={ex.key} className="card p-4 sm:p-5">
          <div className="mb-1 flex items-center gap-2">
            <span className="text-lg">{ex.emoji}</span>
            <h3 className="text-sm font-bold">{ex.title}</h3>
          </div>
          <p className="mb-3 text-xs italic" style={{ color: 'var(--text-dim)' }}>{ex.q}</p>
          <Pipeline id={ex.key} stages={ex.stages} />
        </div>
      ))}

      {/* A/B prompt test — branches, so it's drawn bespoke */}
      <div className="card p-4 sm:p-5">
        <div className="mb-1 flex items-center gap-2">
          <span className="text-lg">🧪</span>
          <h3 className="text-sm font-bold">A/B testing a prompt change</h3>
        </div>
        <p className="mb-3 text-xs italic" style={{ color: 'var(--text-dim)' }}>“The new prompt looks better in the demo — but is the +4% real, or noise?”</p>
        <AbTestDiagram />
      </div>
    </div>
  );
}

// ── The 6-layer harness stack as a labeled block ──────────────────────────
const STACK = [
  { n: 6, name: 'Reporting', one: 'Charts, tables, PR comments, dashboards', phase: 'Phase 5, 6', color: '#f472b6' },
  { n: 5, name: 'Orchestration', one: 'Parallelism, retries, budget caps', phase: 'Phase 5', color: '#fb923c' },
  { n: 4, name: 'Scorers', one: 'Trajectory + end-state + LLM-judge', phase: 'Phase 2, 3, 5', color: '#fbbf24' },
  { n: 3, name: 'Environment', one: 'Fixture repos, temp dirs, sandboxes', phase: 'Phase 4, 5', color: '#34d399' },
  { n: 2, name: 'Capture', one: 'Records the run as a Trace', phase: 'Phase 4', color: '#22d3ee' },
  { n: 1, name: 'Driver', one: 'Talks to the agent under test', phase: 'Phase 4', color: '#818cf8' },
];

export function SixLayerStack() {
  const id = 'stack';
  const railX = 26;
  const layerX = 46;
  const W = 680;
  const layerW = W - layerX;
  const LH = 54;
  const gap = 7;
  const pad = 6;
  const totalH = pad * 2 + STACK.length * LH + (STACK.length - 1) * gap;
  const yOf = (i) => pad + i * (LH + gap);
  const captureIdx = STACK.findIndex((l) => l.n === 2);
  // Trace rail: from just above the Capture layer up to the top (Reporting).
  const railBottom = yOf(captureIdx) + 4;
  const railTop = yOf(0) - 2;

  return (
    <Svg w={W} h={totalH}>
      <Defs id={id} />
      {/* Trace rail */}
      <line x1={railX} y1={railBottom} x2={railX} y2={railTop} {...arrowProps(id)} strokeOpacity={0.5} />
      <text x={railX - 8} y={(railBottom + railTop) / 2} fill="currentColor" fillOpacity={0.55} fontSize={10.5} fontWeight={700}
            transform={`rotate(-90 ${railX - 8} ${(railBottom + railTop) / 2})`} textAnchor="middle">TRACE ↑</text>

      {STACK.map((l, i) => {
        const y = yOf(i);
        return (
          <g key={l.n}>
            <rect x={layerX} y={y} width={layerW} height={LH} rx={11} fill={l.color} fillOpacity={0.12} stroke={l.color} strokeOpacity={0.5} strokeWidth={1.5} />
            <foreignObject x={layerX} y={y} width={layerW} height={LH}>
              <div style={{ height: '100%', display: 'flex', alignItems: 'center', gap: 11, padding: '0 12px' }}>
                <div style={{ width: 27, height: 27, flexShrink: 0, borderRadius: 8, display: 'grid', placeItems: 'center', fontWeight: 800, fontSize: 12.5, color: l.color, background: `color-mix(in srgb, ${l.color} 20%, transparent)` }}>{l.n}</div>
                <div style={{ minWidth: 0, flex: 1 }}>
                  <div style={{ fontWeight: 700, fontSize: 13, lineHeight: 1.1 }}>{l.name}</div>
                  <div style={{ fontSize: 10.5, opacity: 0.62, lineHeight: 1.15, marginTop: 1 }}>{l.one}</div>
                </div>
                <div style={{ flexShrink: 0, fontSize: 9.5, fontWeight: 700, letterSpacing: 0.4, textTransform: 'uppercase', opacity: 0.5, padding: '2px 7px', borderRadius: 6, border: '1px solid color-mix(in srgb, currentColor 20%, transparent)' }}>{l.phase}</div>
              </div>
            </foreignObject>
          </g>
        );
      })}
    </Svg>
  );
}

function AbTestDiagram() {
  const id = 'ab';
  const w = 3 * NODE_W + 2 * 44 + 6;
  const h = 150;
  const rowMid = 44;
  const rowTop = 6;
  const rowBot = 82;
  const col0 = 0;
  const col1 = NODE_W + 44;
  const col2 = 2 * (NODE_W + 44);
  const midY = rowMid + NODE_H / 2;
  return (
    <Svg w={w} h={h}>
      <Defs id={id} />
      <Node x={col0} y={rowMid} title="Task set" sub="same inputs" color={C.sky} />
      <Node x={col1} y={rowTop} title="Arm A" sub="current prompt" color={C.indigo} h={NODE_H - 6} />
      <Node x={col1} y={rowBot} title="Arm B" sub="new prompt" color={C.violet} h={NODE_H - 6} />
      <Node x={col2} y={rowMid} title="LLM judge" sub="blind A-vs-B compare" color={C.amber} />
      {/* task -> arms */}
      <line x1={col0 + NODE_W + 2} y1={midY} x2={col1 - 4} y2={rowTop + (NODE_H - 6) / 2} {...arrowProps(id)} />
      <line x1={col0 + NODE_W + 2} y1={midY} x2={col1 - 4} y2={rowBot + (NODE_H - 6) / 2} {...arrowProps(id)} />
      {/* arms -> judge */}
      <line x1={col1 + NODE_W + 2} y1={rowTop + (NODE_H - 6) / 2} x2={col2 - 4} y2={midY} {...arrowProps(id)} />
      <line x1={col1 + NODE_W + 2} y1={rowBot + (NODE_H - 6) / 2} x2={col2 - 4} y2={midY} {...arrowProps(id)} />
      {/* judge -> verdict (label) */}
      <foreignObject x={col2} y={rowMid + NODE_H + 6} width={NODE_W} height={40}>
        <div style={{ textAlign: 'center', fontSize: 10.5, fontWeight: 600, opacity: 0.7 }}>→ paired stats: is the Δ real?</div>
      </foreignObject>
    </Svg>
  );
}
