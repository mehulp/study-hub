import { practiceLinksFor } from "../lib/interviewpalPacks";
import { formatDate } from "../lib/formatDate";
import type { PlanResponse, PracticeSummary } from "../types/api";

interface PracticeButtonsProps {
  plan: PlanResponse;
  // On the plan page, a plan without resources explains that practising still works.
  showEmptyHint?: boolean;
}

// "Practised 2× · last 28 Nov 2026 · 5 of 6 answered, 3 got it"
function describePractice(summary: PracticeSummary): string {
  const times = summary.sessions === 1 ? "once" : `${summary.sessions}×`;
  const marked = summary.last_got + summary.last_partly + summary.last_missed;
  const marks = marked ? `, ${summary.last_got} got it` : "";
  return `Practised ${times} · last ${formatDate(summary.last_practised_at)} · ${summary.last_answered} of ${summary.last_questions} answered${marks}`;
}

// One InterviewPal button per supported pack saved on the plan, in the saved order, each with how it has been practised
// so far (recorded when the learner comes back with "Back to study plan"). Nothing at all for an unpaired plan.
export function PracticeButtons({ plan, showEmptyHint = false }: PracticeButtonsProps) {
  const links = practiceLinksFor(plan);
  if (links.length === 0) return null;
  const practised = new Map((plan.practice ?? []).map((summary) => [summary.pack_key, summary]));
  return (
    <div className="plan-practise">
      <ul className="plan-practise-list">
        {links.map(({ pack, url }) => {
          const summary = practised.get(pack.key);
          return (
            <li key={pack.key} className="plan-practise-row">
              <a className="btn btn-secondary" href={url}>
                {links.length === 1 ? "Practise in InterviewPal" : `Practise: ${pack.shortLabel}`}
              </a>
              <span className="plan-practise-status">{summary ? describePractice(summary) : "Not practised yet"}</span>
            </li>
          );
        })}
      </ul>
      {showEmptyHint && plan.items.length === 0 && (
        <p className="plan-practise-hint">
          This plan has no resources yet, but you can still practise the curated questions.
        </p>
      )}
    </div>
  );
}
