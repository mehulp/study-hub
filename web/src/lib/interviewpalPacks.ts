// InterviewPal practice packs a plan can be paired with, and the links that open them.
//
// The pairing is saved on the plan (learning_plans.interviewpal_pack_keys, edited in the plan form): an ordered list, so a
// week can have several daily practice sessions, one pack each. It stores the packs' stable KEYS, never their display
// names, so renaming a pack or a plan breaks nothing. The supported options are explicit here and in the backend (items
// service, schemas.InterviewPalPackKey): to add a pack, add it in both places and ship the pack in InterviewPal
// (src/packs.js). The shared contract is in docs/interviewpal-integration.md.

export interface PracticePack {
  key: string; // what is stored, and what the link carries as ?pack=
  label: string; // the full name, in the plan form
  shortLabel: string; // on the plan page's buttons
}

// In the order they are offered (and saved).
export const PRACTICE_PACKS: PracticePack[] = [
  { key: "system-design-consistent-hashing", label: "System Design — Consistent Hashing", shortLabel: "Consistent hashing" },
  { key: "system-design-cap-consistency", label: "System Design — CAP and Consistency", shortLabel: "CAP and consistency" },
  { key: "system-design-week-1", label: "System Design — Week 1 (mixed review)", shortLabel: "Week 1 review" },
  { key: "system-design-caching", label: "System Design — Caching", shortLabel: "Caching" },
  { key: "system-design-message-queues", label: "System Design — Message Queues", shortLabel: "Message queues" },
  { key: "system-design-rate-limiting", label: "System Design — Rate Limiting", shortLabel: "Rate limiting" },
  { key: "behavioural-star", label: "Behavioural — STAR Stories", shortLabel: "STAR stories" },
  { key: "engineering-leadership", label: "Engineering Leadership", shortLabel: "Engineering leadership" },
];

export const packByKey = (key: string): PracticePack | null => PRACTICE_PACKS.find((pack) => pack.key === key) ?? null;
export const isSupportedPack = (key: string): boolean => packByKey(key) !== null;

// Where InterviewPal runs. Read when the app is built (Vite), like VITE_GATEWAY_URL. If VITE_INTERVIEWPAL_URL is unset
// or blank the default depends on the build: `npm run dev` points at local InterviewPal, a production build (`npm run
// build`, which is what a hosted deploy runs) points at the published one, so a deploy works without extra settings.
//   local dev  http://localhost:8010/                  (where scripts/interviewpal.sh serves it)
//   hosted     https://mehulp.github.io/interview-pal/ (keep the base path, and the trailing slash)
// Set VITE_INTERVIEWPAL_URL in web/.env.local (local runs) or as a build variable (a hosted build) to override either.
const DEFAULT_INTERVIEWPAL_URL = import.meta.env.PROD ? "https://mehulp.github.io/interview-pal/" : "http://localhost:8010/";
export const INTERVIEWPAL_URL: string = import.meta.env.VITE_INTERVIEWPAL_URL || DEFAULT_INTERVIEWPAL_URL;

export interface PracticeLink {
  pack: PracticePack;
  url: string;
}

// One link per supported saved pack, in the saved order. Unsupported keys and a badly written base URL give no link (show
// nothing rather than a broken button). InterviewPal gets the pack key and the plan ID, and builds its own way back from
// the plan ID. The link contract stays one pack per link.
export function practiceLinksFor(plan: { id: string; interviewpal_pack_keys: string[] }): PracticeLink[] {
  const links: PracticeLink[] = [];
  for (const key of plan.interviewpal_pack_keys ?? []) {
    const pack = packByKey(key);
    if (!pack) continue;
    try {
      const url = new URL(INTERVIEWPAL_URL); // keeps any base path
      if (!url.pathname.endsWith("/")) url.pathname += "/";
      url.search = "";
      url.hash = "";
      url.searchParams.set("pack", pack.key);
      url.searchParams.set("plan", plan.id.toLowerCase());
      links.push({ pack, url: url.toString() });
    } catch {
      return [];
    }
  }
  return links;
}

// "Back to study plan" from a finished InterviewPal session arrives as
//   /plans/<id>?practised=<pack key>&session=<InterviewPal session ID>&questions=6&answered=5&got=3&partly=1&missed=1
// (counts only, never answers). Returns what to record, or null if the address carries no valid report. The backend
// checks it again; this only avoids sending nonsense.
export function parsePracticeReturn(search: string): {
  pack_key: string;
  session_ref: string;
  questions: number;
  answered: number;
  got: number;
  partly: number;
  missed: number;
} | null {
  const params = new URLSearchParams(search);
  const packKey = params.get("practised") ?? "";
  const session = params.get("session") ?? "";
  if (!isSupportedPack(packKey) || !/^[A-Za-z0-9-]{8,64}$/.test(session)) return null;
  const count = (name: string): number | null => {
    const raw = params.get(name) ?? "0";
    return /^\d{1,3}$/.test(raw) && Number(raw) <= 100 ? Number(raw) : null;
  };
  const [questions, answered, got, partly, missed] = ["questions", "answered", "got", "partly", "missed"].map(count);
  if (questions === null || answered === null || got === null || partly === null || missed === null) return null;
  if (questions < 1 || answered > questions || got + partly + missed > answered) return null;
  return { pack_key: packKey, session_ref: session, questions, answered, got, partly, missed };
}

// The query parameters above, so the plan page can remove them once the report has been recorded.
export const PRACTICE_RETURN_PARAMS = ["practised", "session", "questions", "answered", "got", "partly", "missed"];
