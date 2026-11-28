// Pure helpers for the Today page: a plan's progress and the one resource to study next.
import type { PlanItemResponse, PlanResponse } from "../types/api";

// Skipped resources don't count towards the total.
export function planProgress(plan: Pick<PlanResponse, "items">): { done: number; total: number; remaining: number } {
  const counted = plan.items.filter((item) => item.status !== "skipped");
  const done = counted.filter((item) => item.status === "completed").length;
  return { done, total: counted.length, remaining: counted.length - done };
}

// What to study next: a resource already in progress (the earliest in the plan's order), otherwise the first one not
// started. The items arrive in the plan's own order (position first, then when they were added).
export function nextUp(plan: Pick<PlanResponse, "items">): PlanItemResponse | null {
  return (
    plan.items.find((item) => item.status === "in_progress") ??
    plan.items.find((item) => item.status === "not_started") ??
    null
  );
}
