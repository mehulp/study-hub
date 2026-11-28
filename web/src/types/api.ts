// Hand-written to mirror the backend's Pydantic response/request schemas
// (Decision #50) — no OpenAPI codegen in this pass, so these need to be
// kept in sync by hand if a backend schema changes.

export interface UserResponse {
  id: string;
  email: string;
  first_name: string | null;
  created_at: string;
}

export interface TokenResponse {
  access_token: string;
  refresh_token: string;
  token_type: string;
  expires_in: number;
}

// "twitter" retired (Decision #63) — manually-entered resources, including
// pasted tweet/thread links, use "manual" instead.
export type Source = "manual" | "chrome" | "firefox";

export interface ItemResponse {
  id: string;
  owner_user_id: string;
  source: Source;
  external_id: string;
  title: string;
  url: string;
  folder_path: string | null;
  preview_text: string | null;
  preview_media_url: string | null;
  favicon_url: string | null;
  notes: string | null;
  tags: string[];
  saved_at: string;
  created_at: string;
}

export interface BoardResponse {
  id: string;
  owner_user_id: string;
  owner_email: string | null;
  owner_first_name: string | null;
  name: string;
  // A shared plan (a snapshot of a learning plan): its description and InterviewPal packs, items in reading order.
  is_plan: boolean;
  description: string | null;
  pack_keys: string[];
  created_at: string;
}

export type BoardRole = "owner" | "viewer" | "editor";

export interface BoardItemResponse {
  item_id: string;
  title: string;
  url: string;
  favicon_url: string | null;
  preview_text: string | null;
  preview_media_url: string | null;
  tags: string[];
  added_at: string;
}

export interface BoardWithItemsResponse {
  id: string;
  owner_user_id: string;
  owner_email: string | null;
  owner_first_name: string | null;
  name: string;
  is_plan: boolean;
  description: string | null;
  pack_keys: string[];
  created_at: string;
  role: BoardRole;
  items: BoardItemResponse[];
}

export interface InviteResponse {
  board_id: string;
  invited_email: string;
  role: BoardRole;
  invite_token: string;
  expires_at: string;
}

export interface AccessGrantSummary {
  invited_email: string;
  status: "pending" | "accepted";
  role: BoardRole;
  created_at: string;
  accepted_at: string | null;
}

export interface OwnedBoardResponse {
  id: string;
  name: string;
  is_plan: boolean;
  created_at: string;
  item_count: number;
  grants: AccessGrantSummary[];
}

export interface SharedBoardResponse {
  id: string;
  name: string;
  is_plan: boolean;
  owner_user_id: string;
  owner_email: string | null;
  owner_first_name: string | null;
  role: BoardRole;
  accepted_at: string;
  item_count: number;
}

// Learning Plans (roadmap Phase 1, Decision #85).
export type PlanItemStatus = "not_started" | "in_progress" | "completed" | "skipped";
export type Priority = "low" | "medium" | "high";

export interface PlanItemResponse {
  plan_id: string;
  item_id: string;
  title: string;
  url: string;
  tags: string[];
  status: PlanItemStatus;
  order_index: number | null;
  priority: Priority | null;
  target_date: string | null;
  estimated_effort_minutes: number | null;
  added_at: string;
}

// How one of a plan's packs has been practised in InterviewPal (counts only).
export interface PracticeSummary {
  pack_key: string;
  sessions: number;
  last_practised_at: string;
  last_questions: number;
  last_answered: number;
  last_got: number;
  last_partly: number;
  last_missed: number;
}

// A curated study track (items service app/templates.py). Starting one creates an ordinary plan the user owns.
export interface PlanTemplateResponse {
  key: string;
  name: string;
  description: string;
  interviewpal_pack_keys: string[];
  resources: { title: string; url: string; tags: string[]; notes: string; minutes: number }[];
}

export interface PlanResponse {
  id: string;
  owner_user_id: string;
  name: string;
  description: string | null;
  // Stable keys of the InterviewPal practice packs this plan is paired with, in order; [] = none (lib/interviewpalPacks.ts)
  interviewpal_pack_keys: string[];
  created_at: string;
  items: PlanItemResponse[];
  practice: PracticeSummary[];
}
