import { practiceLinksFor } from "../lib/interviewpalPacks";
import type { PlanResponse } from "../types/api";

interface PracticeButtonsProps {
  plan: PlanResponse;
  // On the plan page, a plan without resources explains that practising still works.
  showEmptyHint?: boolean;
}

// One InterviewPal button per supported pack saved on the plan, in the saved order. Nothing at all for an unpaired plan.
export function PracticeButtons({ plan, showEmptyHint = false }: PracticeButtonsProps) {
  const links = practiceLinksFor(plan);
  if (links.length === 0) return null;
  return (
    <div className="plan-practise">
      <div className="plan-practise-buttons">
        {links.map(({ pack, url }) => (
          <a key={pack.key} className="btn btn-secondary" href={url}>
            {links.length === 1 ? "Practise in InterviewPal" : `Practise: ${pack.shortLabel}`}
          </a>
        ))}
      </div>
      {showEmptyHint && plan.items.length === 0 && (
        <p className="plan-practise-hint">
          This plan has no resources yet, but you can still practise the curated questions.
        </p>
      )}
    </div>
  );
}
