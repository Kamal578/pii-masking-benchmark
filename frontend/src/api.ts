export type Entity = {
  start: number;
  end: number;
  label: string;
  text: string;
};

export type MethodResult = {
  method: string;
  entities: Entity[];
  masked_text: string;
  elapsed_seconds: number;
  model?: string | null;
  spacy_model?: string | null;
  api_error?: string | null;
  token_count?: number | null;
  estimated_cost_usd?: number | null;
};

export type AnalyzeResponse = {
  input_text: string;
  presidio: MethodResult;
  gemini: MethodResult | null;
};

export type HealthResponse = {
  ok: boolean;
  gemini_configured: boolean;
  pilot_metrics_available: boolean;
};

export type MetricRow = {
  method: string;
  category?: string | null;
  tp?: number | null;
  fp?: number | null;
  fn?: number | null;
  precision: number;
  recall: number;
  f1: number;
};

export type MetricsResponse = {
  overall: MetricRow[];
  by_category: MetricRow[];
};

export type Example = {
  id: string;
  row_index: number;
  source_text: string;
  gold_entities: Entity[];
};

export type Score = {
  tp: number;
  fp: number;
  fn: number;
  precision: number;
  recall: number;
  f1: number;
};

export type Showcase = {
  id: string;
  row_index: number;
  title: string;
  summary: string;
  source_text: string;
  gold_entities: Entity[];
  presidio_entities: Entity[];
  gemini_entities: Entity[];
  presidio_masked_text: string;
  gemini_masked_text: string;
  presidio_score: Score;
  gemini_score: Score;
};

async function requestJson<T>(url: string, init?: RequestInit): Promise<T> {
  const response = await fetch(url, init);
  if (!response.ok) {
    const text = await response.text();
    throw new Error(text || `Request failed with ${response.status}`);
  }
  return response.json() as Promise<T>;
}

export function getHealth(): Promise<HealthResponse> {
  return requestJson<HealthResponse>('/api/health');
}

export function getMetrics(): Promise<MetricsResponse> {
  return requestJson<MetricsResponse>('/api/metrics');
}

export function getExamples(): Promise<Example[]> {
  return requestJson<Example[]>('/api/examples?limit=8');
}

export function getShowcases(): Promise<Showcase[]> {
  return requestJson<Showcase[]>('/api/showcases');
}

export function analyzeText(text: string, runGemini: boolean): Promise<AnalyzeResponse> {
  return requestJson<AnalyzeResponse>('/api/analyze', {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({ text, run_gemini: runGemini }),
  });
}
