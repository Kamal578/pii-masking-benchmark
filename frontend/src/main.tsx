import React, { useEffect, useMemo, useState } from 'react';
import { createRoot } from 'react-dom/client';
import {
  AlertTriangle,
  ArrowRight,
  BarChart3,
  CheckCircle2,
  Database,
  FileText,
  Fingerprint,
  Gauge,
  Layers3,
  Loader2,
  Shield,
  Sparkles,
  Trophy,
  Upload,
  Zap,
} from 'lucide-react';
import {
  AnalyzeResponse,
  Entity,
  Example,
  HealthResponse,
  MetricRow,
  MetricsResponse,
  Showcase,
  analyzeText,
  getExamples,
  getHealth,
  getMetrics,
  getShowcases,
} from './api';
import './styles.css';

const defaultText =
  'Student record: Kamal Ahmadov can be reached at kamal.ahmadov@gwu.edu or 202-555-0101. His appointment is on August 3, 2026 at 800 21st Street NW, Washington, DC. Student ID: GW-928184.';

function formatNumber(value: number | null | undefined, digits = 3): string {
  if (value === null || value === undefined || Number.isNaN(value)) return 'n/a';
  return value.toFixed(digits);
}

function formatCost(value: number | null | undefined): string {
  if (value === null || value === undefined) return 'n/a';
  return `$${value.toFixed(4)}`;
}

function metricFor(metrics: MetricsResponse, methodName: string): MetricRow | undefined {
  return metrics.overall.find((row) => row.method.toLowerCase().includes(methodName.toLowerCase()));
}

function App() {
  const [text, setText] = useState(defaultText);
  const [runGemini, setRunGemini] = useState(true);
  const [health, setHealth] = useState<HealthResponse | null>(null);
  const [metrics, setMetrics] = useState<MetricsResponse>({ overall: [], by_category: [] });
  const [examples, setExamples] = useState<Example[]>([]);
  const [showcases, setShowcases] = useState<Showcase[]>([]);
  const [result, setResult] = useState<AnalyzeResponse | null>(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    void Promise.all([getHealth(), getMetrics(), getExamples(), getShowcases()])
      .then(([healthData, metricData, exampleData, showcaseData]) => {
        setHealth(healthData);
        setRunGemini(healthData.gemini_configured);
        setMetrics(metricData);
        setExamples(exampleData);
        setShowcases(showcaseData);
      })
      .catch((err: unknown) => setError(err instanceof Error ? err.message : String(err)));
  }, []);

  async function runAnalysis() {
    setLoading(true);
    setError(null);
    try {
      setResult(await analyzeText(text, runGemini));
    } catch (err) {
      setError(err instanceof Error ? err.message : String(err));
    } finally {
      setLoading(false);
    }
  }

  async function loadFile(file: File | undefined) {
    if (!file) return;
    setText(await file.text());
  }

  return (
    <div className="app-shell min-h-screen overflow-hidden bg-slate-950 text-slate-100">
      <div className="ambient-grid" />
      <div className="ambient-orb ambient-orb-a" />
      <div className="ambient-orb ambient-orb-b" />

      <Hero health={health} metrics={metrics} />

      <main className="relative mx-auto grid max-w-7xl gap-6 px-6 pb-10">
        {error && (
          <div className="rounded-2xl border border-red-500/40 bg-red-950/70 p-4 text-red-100 shadow-xl shadow-red-950/20">
            <div className="flex items-center gap-2 font-semibold">
              <AlertTriangle className="h-5 w-5" /> {error}
            </div>
          </div>
        )}

        <KpiStrip metrics={metrics} />

        <section className="grid gap-6 lg:grid-cols-[1.05fr_0.95fr]">
          <LiveAnalyzer
            text={text}
            setText={setText}
            runGemini={runGemini}
            setRunGemini={setRunGemini}
            loading={loading}
            health={health}
            loadFile={loadFile}
            runAnalysis={runAnalysis}
          />
          <ShowcasePanel showcases={showcases} onSelect={(showcase) => setText(showcase.source_text)} />
        </section>

        {result && <ResultPanel result={result} />}

        <section className="grid gap-6 xl:grid-cols-[1.25fr_0.75fr]">
          <MetricsPanel metrics={metrics} />
          <ExamplePanel examples={examples} onSelect={(example) => setText(example.source_text)} />
        </section>
      </main>
    </div>
  );
}

function Hero({ health, metrics }: { health: HealthResponse | null; metrics: MetricsResponse }) {
  const presidio = metricFor(metrics, 'presidio');
  const gemini = metricFor(metrics, 'gemini');
  const delta = presidio && gemini ? gemini.f1 - presidio.f1 : null;

  return (
    <header className="relative mx-auto max-w-7xl px-6 py-8">
      <div className="hero-card">
        <div className="grid gap-8 lg:grid-cols-[1.2fr_0.8fr] lg:items-center">
          <div>
            <div className="eyebrow">
              <Shield className="h-4 w-4" /> PII masking benchmark dashboard
            </div>
            <h1 className="mt-4 max-w-4xl text-4xl font-black tracking-tight text-white md:text-6xl">
              Compare deterministic privacy detection with context-aware LLM masking.
            </h1>
            <p className="mt-5 max-w-3xl text-base leading-7 text-slate-300 md:text-lg">
              This demo turns the research pipeline into an interactive artifact: inspect live detections, load curated benchmark cases,
              and compare how Microsoft Presidio and Gemini Flash behave on the same private text.
            </p>
            <div className="mt-6 flex flex-wrap gap-3">
              <StatusPill health={health} />
              <span className="hero-pill">
                <Database className="h-4 w-4" /> 200-example final run
              </span>
              <span className="hero-pill">
                <Fingerprint className="h-4 w-4" /> Exact entity scoring
              </span>
            </div>
          </div>

          <div className="hero-score-card">
            <div className="mb-4 flex items-center justify-between">
              <div>
                <p className="text-xs font-bold uppercase tracking-[0.25em] text-cyan-200">Final benchmark result</p>
                <h2 className="mt-1 text-2xl font-black text-white">Gemini advantage</h2>
              </div>
              <Trophy className="h-9 w-9 text-amber-200" />
            </div>
            <ScoreLine label="Presidio F1" value={presidio?.f1} tone="blue" />
            <ScoreLine label="Gemini F1" value={gemini?.f1} tone="violet" />
            <div className="mt-5 rounded-2xl border border-white/10 bg-white/5 p-4">
              <div className="flex items-center justify-between gap-3">
                <span className="text-sm text-slate-300">Observed F1 lift on final run</span>
                <span className="text-2xl font-black text-emerald-200">
                  {delta === null ? 'n/a' : `+${delta.toFixed(3)}`}
                </span>
              </div>
              <p className="mt-2 text-xs leading-5 text-slate-400">
                The lift comes primarily from context-labeled and structured records where entity meaning is carried by surrounding text.
              </p>
            </div>
          </div>
        </div>
      </div>
    </header>
  );
}

function StatusPill({ health }: { health: HealthResponse | null }) {
  if (!health) {
    return <span className="status-pill-neutral">Connecting to backend</span>;
  }
  return (
    <>
      <span className="status-pill">
        <CheckCircle2 className="h-4 w-4 text-emerald-300" /> API online
      </span>
      <span className={health.gemini_configured ? 'status-pill' : 'status-pill-warning'}>
        {health.gemini_configured ? 'Gemini configured' : 'Gemini key missing'}
      </span>
    </>
  );
}

function ScoreLine({ label, value, tone }: { label: string; value?: number; tone: 'blue' | 'violet' }) {
  const percent = Math.max(0, Math.min(100, (value ?? 0) * 100));
  return (
    <div className="mb-4">
      <div className="mb-2 flex items-center justify-between text-sm">
        <span className="font-semibold text-slate-300">{label}</span>
        <span className="font-black text-white">{formatNumber(value)}</span>
      </div>
      <div className="h-3 rounded-full bg-slate-950/80 ring-1 ring-white/10">
        <div className={`h-3 rounded-full ${tone === 'blue' ? 'bar-blue' : 'bar-violet'}`} style={{ width: `${percent}%` }} />
      </div>
    </div>
  );
}

function KpiStrip({ metrics }: { metrics: MetricsResponse }) {
  const presidio = metricFor(metrics, 'presidio');
  const gemini = metricFor(metrics, 'gemini');
  const bestCategory = useMemo(() => {
    const geminiRows = metrics.by_category.filter((row) => row.method.toLowerCase().includes('gemini'));
    return geminiRows.sort((a, b) => b.f1 - a.f1)[0];
  }, [metrics.by_category]);

  return (
    <section className="grid gap-4 md:grid-cols-3">
      <KpiCard icon={<Gauge className="h-5 w-5" />} label="Presidio overall F1" value={formatNumber(presidio?.f1)} caption="Local baseline" />
      <KpiCard icon={<Zap className="h-5 w-5" />} label="Gemini overall F1" value={formatNumber(gemini?.f1)} caption="LLM method" />
      <KpiCard
        icon={<Layers3 className="h-5 w-5" />}
        label="Strongest Gemini category"
        value={bestCategory?.category ?? 'n/a'}
        caption={bestCategory ? `F1 ${formatNumber(bestCategory.f1)}` : 'Waiting for metrics'}
      />
    </section>
  );
}

function KpiCard({ icon, label, value, caption }: { icon: React.ReactNode; label: string; value: string; caption: string }) {
  return (
    <div className="kpi-card">
      <div className="kpi-icon">{icon}</div>
      <div>
        <p className="text-xs font-bold uppercase tracking-[0.2em] text-slate-400">{label}</p>
        <p className="mt-1 text-2xl font-black text-white">{value}</p>
        <p className="mt-1 text-sm text-slate-400">{caption}</p>
      </div>
    </div>
  );
}

function LiveAnalyzer({
  text,
  setText,
  runGemini,
  setRunGemini,
  loading,
  health,
  loadFile,
  runAnalysis,
}: {
  text: string;
  setText: (text: string) => void;
  runGemini: boolean;
  setRunGemini: (value: boolean) => void;
  loading: boolean;
  health: HealthResponse | null;
  loadFile: (file: File | undefined) => Promise<void>;
  runAnalysis: () => Promise<void>;
}) {
  return (
    <div className="panel panel-live">
      <div className="mb-4 flex flex-wrap items-center justify-between gap-3">
        <div>
          <h2 className="section-title">
            <FileText className="h-5 w-5" /> Live comparison
          </h2>
          <p className="mt-1 text-sm text-slate-400">Paste text or load a curated benchmark case, then inspect both masking strategies.</p>
        </div>
        <label className="btn-secondary cursor-pointer">
          <Upload className="h-4 w-4" /> Load .txt
          <input className="hidden" type="file" accept=".txt,text/plain" onChange={(event) => void loadFile(event.target.files?.[0])} />
        </label>
      </div>
      <textarea className="input-area" value={text} onChange={(event) => setText(event.target.value)} />
      <div className="mt-4 flex flex-wrap items-center gap-3">
        <button className="btn-primary" onClick={() => void runAnalysis()} disabled={loading || !text.trim()}>
          {loading ? <Loader2 className="h-4 w-4 animate-spin" /> : <Sparkles className="h-4 w-4" />}
          Run comparison
        </button>
        <label className="toggle-row">
          <input
            type="checkbox"
            checked={runGemini}
            onChange={(event) => setRunGemini(event.target.checked)}
            className="h-4 w-4 rounded border-slate-600 bg-slate-900"
          />
          Run Gemini Flash API
        </label>
        {!health?.gemini_configured && <span className="text-sm text-amber-300">Gemini key not configured; Presidio still works locally.</span>}
      </div>
    </div>
  );
}

function ShowcasePanel({ showcases, onSelect }: { showcases: Showcase[]; onSelect: (showcase: Showcase) => void }) {
  return (
    <div className="panel">
      <div className="mb-4 flex items-start justify-between gap-4">
        <div>
          <h2 className="section-title">
            <Trophy className="h-5 w-5 text-amber-200" /> Gold comparison cases
          </h2>
          <p className="mt-1 text-sm text-slate-400">Curated final-run rows that make the Presidio versus Gemini tradeoff visible.</p>
        </div>
      </div>
      <div className="grid max-h-[620px] gap-3 overflow-auto pr-1">
        {showcases.map((showcase) => (
          <ShowcaseCard key={`${showcase.row_index}-${showcase.id}`} showcase={showcase} onSelect={() => onSelect(showcase)} />
        ))}
        {!showcases.length && <p className="rounded-xl bg-slate-950/70 p-4 text-sm text-slate-400 ring-1 ring-slate-800">No curated cases found. Run the benchmark pipeline first.</p>}
      </div>
    </div>
  );
}

function ShowcaseCard({ showcase, onSelect }: { showcase: Showcase; onSelect: () => void }) {
  const delta = showcase.gemini_score.f1 - showcase.presidio_score.f1;
  const winner = delta > 0.05 ? 'Gemini advantage' : delta < -0.05 ? 'Presidio advantage' : 'Close result';

  return (
    <button className="showcase-card group" onClick={onSelect}>
      <div className="flex items-start justify-between gap-3">
        <div>
          <div className="flex flex-wrap items-center gap-2">
            <span className={delta >= 0 ? 'winner-chip winner-gemini' : 'winner-chip winner-presidio'}>{winner}</span>
            <span className="text-xs font-semibold text-slate-500">Row {showcase.row_index} / {showcase.id}</span>
          </div>
          <h3 className="mt-2 text-left text-base font-black text-white">{showcase.title}</h3>
        </div>
        <ArrowRight className="mt-1 h-5 w-5 shrink-0 text-slate-500 transition group-hover:translate-x-1 group-hover:text-cyan-200" />
      </div>
      <p className="mt-2 text-left text-sm leading-5 text-slate-400">{showcase.summary}</p>
      <div className="mt-4 grid grid-cols-3 gap-2 text-left">
        <MiniScore label="Gold" value={showcase.gold_entities.length.toString()} />
        <MiniScore label="Presidio F1" value={formatNumber(showcase.presidio_score.f1)} />
        <MiniScore label="Gemini F1" value={formatNumber(showcase.gemini_score.f1)} highlight={delta >= 0} />
      </div>
      <pre className="mt-3 line-clamp-3 whitespace-pre-wrap rounded-xl bg-slate-950/80 p-3 text-left text-xs leading-5 text-slate-400 ring-1 ring-white/10">
        {showcase.source_text}
      </pre>
    </button>
  );
}

function MiniScore({ label, value, highlight = false }: { label: string; value: string; highlight?: boolean }) {
  return (
    <div className={highlight ? 'mini-score mini-score-hot' : 'mini-score'}>
      <div className="text-xs uppercase tracking-wide text-slate-500">{label}</div>
      <div className="mt-1 text-lg font-black text-white">{value}</div>
    </div>
  );
}

function ExamplePanel({ examples, onSelect }: { examples: Example[]; onSelect: (example: Example) => void }) {
  return (
    <div className="panel">
      <h2 className="section-title">
        <Database className="h-5 w-5" /> Benchmark sample drawer
      </h2>
      <p className="mb-3 mt-1 text-sm text-slate-400">Additional AI4Privacy benchmark rows for ad hoc testing.</p>
      <div className="grid max-h-[430px] gap-2 overflow-auto pr-1">
        {examples.map((example) => (
          <button key={`${example.row_index}-${example.id}`} className="example-card" onClick={() => onSelect(example)}>
            <span className="font-semibold text-slate-100">#{example.row_index} {example.id}</span>
            <span className="line-clamp-2 text-left text-xs text-slate-400">{example.source_text}</span>
            <span className="text-xs text-cyan-300">{example.gold_entities.length} gold entities</span>
          </button>
        ))}
      </div>
    </div>
  );
}

function ResultPanel({ result }: { result: AnalyzeResponse }) {
  return (
    <section className="grid gap-6 lg:grid-cols-2">
      <MethodCard result={result.presidio} />
      {result.gemini ? <MethodCard result={result.gemini} /> : <div className="panel text-slate-400">Gemini was not run.</div>}
    </section>
  );
}

function MethodCard({ result }: { result: AnalyzeResponse['presidio'] }) {
  const isGemini = result.method.toLowerCase().includes('gemini');
  const subtitle = useMemo(() => {
    const parts = [`${result.elapsed_seconds.toFixed(3)}s`];
    if (result.spacy_model) parts.push(result.spacy_model);
    if (result.model) parts.push(result.model);
    if (result.token_count) parts.push(`${result.token_count.toLocaleString()} tokens`);
    if (result.estimated_cost_usd !== null && result.estimated_cost_usd !== undefined) parts.push(formatCost(result.estimated_cost_usd));
    return parts.join(' / ');
  }, [result]);

  return (
    <div className={`method-card ${isGemini ? 'method-card-gemini' : 'method-card-presidio'}`}>
      <div className="mb-4 flex items-start justify-between gap-3">
        <div>
          <div className="mb-2 flex items-center gap-2 text-xs font-black uppercase tracking-[0.22em] text-slate-400">
            {isGemini ? <Sparkles className="h-4 w-4 text-violet-200" /> : <Shield className="h-4 w-4 text-cyan-200" />}
            Detection method
          </div>
          <h2 className="text-2xl font-black text-white">{result.method}</h2>
          <p className="mt-1 text-sm text-slate-400">{subtitle}</p>
        </div>
        <span className={isGemini ? 'entity-count entity-count-gemini' : 'entity-count entity-count-presidio'}>{result.entities.length} entities</span>
      </div>
      {result.api_error && <div className="mb-3 rounded-xl border border-amber-500/40 bg-amber-950/50 p-3 text-sm text-amber-100">{result.api_error}</div>}
      <EntityTable entities={result.entities} />
      <h3 className="mt-5 text-sm font-semibold uppercase tracking-wide text-slate-300">Masked output</h3>
      <pre className="masked-output">{result.masked_text}</pre>
    </div>
  );
}

function EntityTable({ entities }: { entities: Entity[] }) {
  if (!entities.length) return <p className="rounded-xl bg-slate-950/80 p-3 text-sm text-slate-500 ring-1 ring-slate-800">No entities detected.</p>;
  return (
    <div className="max-h-72 overflow-auto rounded-xl ring-1 ring-slate-800/80">
      <table className="data-table">
        <thead>
          <tr>
            <th>Label</th>
            <th>Text</th>
            <th>Start</th>
            <th>End</th>
          </tr>
        </thead>
        <tbody>
          {entities.map((entity, index) => (
            <tr key={`${entity.start}-${entity.end}-${entity.label}-${index}`}>
              <td><span className="label-chip">{entity.label}</span></td>
              <td className="font-mono text-xs">{entity.text}</td>
              <td>{entity.start}</td>
              <td>{entity.end}</td>
            </tr>
          ))}
        </tbody>
      </table>
    </div>
  );
}

function MetricsPanel({ metrics }: { metrics: MetricsResponse }) {
  return (
    <section className="panel">
      <div className="flex flex-wrap items-start justify-between gap-4">
        <div>
          <h2 className="section-title">
            <BarChart3 className="h-5 w-5" /> Final benchmark evidence
          </h2>
          <p className="mt-1 text-sm text-slate-400">Exact entity-level scoring across 200 fixed synthetic AI4Privacy examples.</p>
        </div>
        <span className="hero-pill">
          <Gauge className="h-4 w-4" /> Precision / recall / F1
        </span>
      </div>
      <div className="mt-5 grid gap-6 lg:grid-cols-[0.8fr_1.2fr]">
        <div className="grid gap-3">
          {metrics.overall.map((row) => <MetricCard key={row.method} row={row} />)}
        </div>
        <div className="max-h-[430px] overflow-auto rounded-xl ring-1 ring-slate-800">
          <table className="data-table">
            <thead>
              <tr>
                <th>Method</th>
                <th>Category</th>
                <th>Precision</th>
                <th>Recall</th>
                <th>F1</th>
              </tr>
            </thead>
            <tbody>
              {metrics.by_category.map((row) => (
                <tr key={`${row.method}-${row.category}`}>
                  <td>{row.method}</td>
                  <td><span className="label-chip">{row.category}</span></td>
                  <td>{formatNumber(row.precision)}</td>
                  <td>{formatNumber(row.recall)}</td>
                  <td>{formatNumber(row.f1)}</td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      </div>
    </section>
  );
}

function MetricCard({ row }: { row: MetricRow }) {
  return (
    <div className="metric-card">
      <div className="mb-3 flex items-center justify-between gap-3">
        <h3 className="font-black text-white">{row.method}</h3>
        <span className="text-xs text-slate-400">TP {row.tp} / FP {row.fp} / FN {row.fn}</span>
      </div>
      <div className="grid grid-cols-3 gap-3 text-center">
        <SmallMetric label="Precision" value={row.precision} />
        <SmallMetric label="Recall" value={row.recall} />
        <SmallMetric label="F1" value={row.f1} />
      </div>
    </div>
  );
}

function SmallMetric({ label, value }: { label: string; value: number }) {
  return (
    <div className="rounded-xl bg-slate-950/80 p-3 ring-1 ring-white/5">
      <div className="text-lg font-black text-cyan-100">{formatNumber(value)}</div>
      <div className="text-xs uppercase tracking-wide text-slate-500">{label}</div>
    </div>
  );
}

createRoot(document.getElementById('root')!).render(<App />);
