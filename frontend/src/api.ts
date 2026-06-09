import type { TripPlanResponse } from './types';

const API_BASE_URL = import.meta.env.VITE_API_BASE_URL ?? 'http://127.0.0.1:8000';
const PLAN_TIMEOUT_MS = 240_000;

export async function planTrip(message: string): Promise<TripPlanResponse> {
  const controller = new AbortController();
  const timeoutId = window.setTimeout(() => controller.abort(), PLAN_TIMEOUT_MS);

  let response: Response;
  try {
    response = await fetch(`${API_BASE_URL}/api/trips/plan`, {
      method: 'POST',
      headers: {
        'Content-Type': 'application/json',
      },
      body: JSON.stringify({ message, locale: 'zh-CN', max_tool_rounds: 2 }),
      signal: controller.signal,
    });
  } catch (error) {
    if (error instanceof DOMException && error.name === 'AbortError') {
      throw new Error('请求超过 240 秒。请稍后重试，或先生成较短行程。');
    }
    throw new Error('无法连接到本地后端。请确认 http://127.0.0.1:8000 正在运行。');
  } finally {
    window.clearTimeout(timeoutId);
  }

  if (!response.ok) {
    const payload = await response.json().catch(() => null);
    throw new Error(payload?.detail ?? `Request failed with ${response.status}`);
  }

  return response.json();
}
