import { apiRequest } from "./client";
import type { PlanItemResponse, PlanItemStatus, PlanResponse, PlanTemplateResponse, Priority } from "../types/api";

export interface CreatePlanInput {
  name: string;
  description?: string | null;
  interviewpal_pack_keys?: string[];
}

export async function createPlan(input: CreatePlanInput): Promise<PlanResponse> {
  return apiRequest<PlanResponse>("/items/plans", {
    method: "POST",
    body: input,
  });
}

export interface PracticeRecord {
  pack_key: string;
  session_ref: string;
  questions: number;
  answered: number;
  got: number;
  partly: number;
  missed: number;
}

// Records a finished InterviewPal session on the plan (the same session twice is ignored) and returns the plan.
export async function recordPractice(planId: string, record: PracticeRecord): Promise<PlanResponse> {
  return apiRequest<PlanResponse>(`/items/plans/${planId}/practice`, { method: "POST", body: record });
}

export interface PlanCopyInput {
  name: string;
  description: string | null;
  interviewpal_pack_keys: string[];
  resources: { title: string; url: string; tags: string[] }[];
}

// Copies a shared plan into the user's own plans (resources already saved are reused) and returns the new plan.
export async function copyPlan(input: PlanCopyInput): Promise<PlanResponse> {
  return apiRequest<PlanResponse>("/items/plans/copy", { method: "POST", body: input });
}

export async function listPlanTemplates(): Promise<PlanTemplateResponse[]> {
  return apiRequest<PlanTemplateResponse[]>("/items/plans/templates");
}

// Creates a plan from a template (resources the user already saved are reused) and returns it.
export async function startPlanTemplate(key: string): Promise<PlanResponse> {
  return apiRequest<PlanResponse>(`/items/plans/templates/${encodeURIComponent(key)}/start`, { method: "POST" });
}

export async function listPlans(): Promise<PlanResponse[]> {
  return apiRequest<PlanResponse[]>("/items/plans");
}

export async function getPlan(planId: string): Promise<PlanResponse> {
  return apiRequest<PlanResponse>(`/items/plans/${planId}`);
}

export interface UpdatePlanInput {
  name?: string;
  description?: string | null;
  // Omitted = keep the saved pairing; [] = remove it; a list of supported keys = set it.
  interviewpal_pack_keys?: string[];
}

export async function updatePlan(planId: string, input: UpdatePlanInput): Promise<PlanResponse> {
  return apiRequest<PlanResponse>(`/items/plans/${planId}`, {
    method: "PATCH",
    body: input,
  });
}

export async function deletePlan(planId: string): Promise<void> {
  await apiRequest<void>(`/items/plans/${planId}`, { method: "DELETE" });
}

export interface AddPlanItemInput {
  item_id: string;
  status?: PlanItemStatus;
  order_index?: number | null;
  priority?: Priority | null;
  target_date?: string | null;
  estimated_effort_minutes?: number | null;
}

export async function addPlanItem(planId: string, input: AddPlanItemInput): Promise<PlanItemResponse> {
  return apiRequest<PlanItemResponse>(`/items/plans/${planId}/items`, {
    method: "POST",
    body: input,
  });
}

export interface UpdatePlanItemInput {
  status?: PlanItemStatus;
  order_index?: number | null;
  priority?: Priority | null;
  target_date?: string | null;
  estimated_effort_minutes?: number | null;
}

export async function updatePlanItem(
  planId: string,
  itemId: string,
  input: UpdatePlanItemInput,
): Promise<PlanItemResponse> {
  return apiRequest<PlanItemResponse>(`/items/plans/${planId}/items/${itemId}`, {
    method: "PATCH",
    body: input,
  });
}

export async function removePlanItem(planId: string, itemId: string): Promise<void> {
  await apiRequest<void>(`/items/plans/${planId}/items/${itemId}`, { method: "DELETE" });
}
