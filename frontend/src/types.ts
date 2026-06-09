export type TripPlanStatus = 'needs_clarification' | 'completed';

export interface ToolCallRecord {
  name: string;
  arguments: Record<string, unknown>;
  ok: boolean;
}

export interface TripPlanResponse {
  status: TripPlanStatus;
  markdown?: string | null;
  clarification_question?: string | null;
  tool_calls: ToolCallRecord[];
}
