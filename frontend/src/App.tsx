import {
  AlertCircle,
  CalendarDays,
  CheckCircle2,
  CloudSun,
  Copy,
  FileText,
  Loader2,
  Map,
  Navigation,
  Sparkles,
} from 'lucide-react';
import { useMemo, useState } from 'react';
import ReactMarkdown from 'react-markdown';
import remarkGfm from 'remark-gfm';

import { planTrip } from './api';
import type { TripPlanResponse } from './types';

const EXAMPLE =
  '我想 2026 年 6 月 15 日出发，5 天去东京，预算 8000 元，喜欢动漫和美食，希望交通不要太折腾。';

const PROMPT_CHIPS = ['东京 5 天', '预算 8000 元', '动漫与美食', '交通少折腾'];

export function App() {
  const [message, setMessage] = useState(EXAMPLE);
  const [response, setResponse] = useState<TripPlanResponse | null>(null);
  const [error, setError] = useState<string | null>(null);
  const [isLoading, setIsLoading] = useState(false);
  const [copied, setCopied] = useState(false);

  const canSubmit = useMemo(() => message.trim().length >= 3 && !isLoading, [message, isLoading]);

  async function handleSubmit() {
    if (!canSubmit) return;
    setError(null);
    setCopied(false);
    setIsLoading(true);
    try {
      const result = await planTrip(message.trim());
      setResponse(result);
    } catch (err) {
      setError(err instanceof Error ? err.message : '生成失败，请检查后端是否已启动。');
    } finally {
      setIsLoading(false);
    }
  }

  async function handleCopy() {
    if (!response?.markdown) return;
    await navigator.clipboard.writeText(response.markdown);
    setCopied(true);
    window.setTimeout(() => setCopied(false), 1600);
  }

  return (
    <main className="min-h-screen overflow-hidden bg-canvasWarm text-ink">
      <div className="pointer-events-none fixed inset-0 travel-backdrop" />
      <div className="relative mx-auto flex min-h-screen w-full max-w-7xl flex-col px-4 py-5 sm:px-6 lg:px-8">
        <header className="flex flex-col gap-4 border-b border-line/70 pb-4 md:flex-row md:items-center md:justify-between">
          <div className="flex items-center gap-3.5">
            <TraLevLogo />
            <div>
              <h1 className="text-2xl font-semibold tracking-normal">TraLev</h1>
              <p className="text-sm text-muted">Local-first travel planning workspace</p>
            </div>
          </div>
          <div className="hidden items-center gap-2 rounded-md border border-line bg-panel/80 px-3 py-2 text-sm text-muted shadow-sm md:flex">
            <CalendarDays size={16} className="text-accent" />
            <span>先确认日期，再生成可执行攻略</span>
          </div>
        </header>

        <section className="mt-5 grid flex-1 items-start gap-5 lg:grid-cols-[410px_minmax(0,1fr)]">
          <aside className="self-start rounded-md border border-line bg-panel shadow-panel lg:sticky lg:top-5">
            <div className="relative overflow-hidden rounded-t-md border-b border-line bg-night px-5 py-5 text-white">
              <div className="absolute inset-0 route-map" />
              <div className="relative">
                <p className="text-xs font-semibold uppercase tracking-[0.18em] text-white/55">
                  Trip Brief
                </p>
                <h2 className="mt-2 text-xl font-semibold tracking-normal">把旅行想法整理成路线</h2>
                <p className="mt-2 text-sm leading-6 text-white/70">
                  写下目的地、日期、预算和偏好，TraLev 会生成一份适合分享和继续编辑的 Markdown 行程。
                </p>
              </div>
            </div>
            <div className="flex max-h-[calc(100vh-210px)] min-h-[470px] flex-col gap-4 overflow-auto p-5">
              <div className="flex flex-wrap gap-2" aria-label="Prompt examples">
                {PROMPT_CHIPS.map((chip) => (
                  <button
                    key={chip}
                    type="button"
                    onClick={() => setMessage((current) => `${current} ${chip}`.trim())}
                    className="rounded-md border border-line bg-canvas px-2.5 py-1.5 text-xs text-muted transition hover:border-accent hover:text-accent"
                  >
                    {chip}
                  </button>
                ))}
              </div>

              <label className="text-sm font-medium" htmlFor="trip-message">
                旅行需求
              </label>
              <textarea
                id="trip-message"
                value={message}
                onChange={(event) => setMessage(event.target.value)}
                className="h-[210px] min-h-[210px] resize-none rounded-md border border-line bg-white px-3 py-3 text-sm leading-6 outline-none transition focus:border-accent focus:ring-2 focus:ring-accent/15"
                placeholder="例如：我想 2026 年 10 月 3 日出发，5 天去东京，预算 8000 元，喜欢动漫和美食。"
              />

              <div className="rounded-md border border-amber/25 bg-[#fff8ea] px-3 py-3">
                <div className="flex items-center gap-2 text-sm font-semibold text-ink">
                  <AlertCircle size={16} className="text-amber" />
                  日期是必填条件
                </div>
                <p className="mt-2 text-sm leading-6 text-muted">
                  请尽量写清出发日期和天数。缺少日期时，TraLev 会先追问，再继续规划。
                </p>
              </div>

              <button
                type="button"
                onClick={handleSubmit}
                disabled={!canSubmit}
                className="mt-auto inline-flex h-11 items-center justify-center gap-2 rounded-md bg-accent px-4 text-sm font-semibold text-white shadow-sm transition hover:bg-accent/90 disabled:cursor-not-allowed disabled:bg-muted"
              >
                {isLoading ? <Loader2 size={18} className="animate-spin" /> : <Sparkles size={18} />}
                {isLoading ? '正在生成攻略' : '生成旅行攻略'}
              </button>

              {error ? (
                <div className="rounded-md border border-red-200 bg-red-50 px-3 py-3 text-sm text-red-700">
                  {error}
                </div>
              ) : null}
            </div>
          </aside>

          <section className="flex min-h-[calc(100vh-150px)] min-w-0 flex-col overflow-hidden rounded-md border border-line bg-panel shadow-panel">
            <div className="flex flex-col gap-3 border-b border-line px-5 py-4 sm:flex-row sm:items-center sm:justify-between">
              <div className="flex items-center gap-3">
                <div className="grid h-10 w-10 place-items-center rounded-md bg-canvas text-accent">
                  <FileText size={19} />
                </div>
                <div>
                  <h2 className="text-base font-semibold">Structured Itinerary</h2>
                  <p className="mt-1 text-sm text-muted">生成后可直接复制为 Markdown。</p>
                </div>
              </div>
              <button
                type="button"
                onClick={handleCopy}
                disabled={!response?.markdown}
                className="inline-flex h-9 items-center justify-center gap-2 rounded-md border border-line px-3 text-sm font-medium transition hover:bg-canvas disabled:cursor-not-allowed disabled:text-muted"
                title="Copy Markdown"
              >
                {copied ? <CheckCircle2 size={16} className="text-accent" /> : <Copy size={16} />}
                {copied ? '已复制' : '复制'}
              </button>
            </div>

            <div className="min-h-0 flex-1 overflow-auto px-5 py-5">
              {isLoading ? <LoadingState /> : <Output response={response} />}
            </div>
          </section>
        </section>
      </div>
    </main>
  );
}

function TraLevLogo() {
  return (
    <div className="tralev-logo" aria-label="TraLev logo">
      <div className="tralev-logo-mark">
        <span className="tralev-logo-letters">TL</span>
        <span className="tralev-logo-pin" />
        <span className="tralev-logo-path" />
      </div>
      <span className="sr-only">TraLev logo</span>
    </div>
  );
}

function LoadingState() {
  return (
    <div className="flex h-full min-h-[520px] flex-col items-center justify-center text-center">
      <div className="relative grid h-24 w-24 place-items-center">
        <div className="absolute inset-0 rounded-full border border-accent/15" />
        <div className="absolute h-16 w-16 rounded-full border border-coral/20" />
        <Loader2 size={34} className="animate-spin text-accent" />
      </div>
      <p className="mt-5 text-sm font-semibold">正在生成完整行程</p>
      <p className="mt-2 max-w-sm text-sm leading-6 text-muted">
        TraLev 会尽量完成每日安排、预算、天气调整和行前提示。长行程可能需要稍等片刻。
      </p>
    </div>
  );
}

function Output({ response }: { response: TripPlanResponse | null }) {
  if (!response) {
    return (
      <div className="empty-state">
        <div className="empty-map">
          <span />
          <span />
          <span />
        </div>
        <div className="mt-6 flex items-center justify-center gap-3 text-muted">
          <Map size={18} />
          <Navigation size={18} />
          <CloudSun size={18} />
        </div>
        <p className="mt-5 text-sm font-semibold text-ink">等待旅行需求</p>
        <p className="mt-2 text-sm leading-6 text-muted">
          在左侧写下目的地、日期、预算和偏好，右侧会呈现一份结构清晰的 Markdown 攻略。
        </p>
      </div>
    );
  }

  if (response.status === 'needs_clarification') {
    return (
      <div className="rounded-md border border-amber-200 bg-amber-50 px-5 py-5">
        <p className="text-sm font-semibold text-amber-900">需要补充信息</p>
        <p className="mt-2 text-sm leading-6 text-amber-800">{response.clarification_question}</p>
      </div>
    );
  }

  return (
    <article className="markdown-body">
      <ReactMarkdown remarkPlugins={[remarkGfm]}>{response.markdown ?? ''}</ReactMarkdown>
    </article>
  );
}
