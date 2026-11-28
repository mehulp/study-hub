import { useEffect, useState } from "react";
import { useNavigate } from "react-router-dom";
import { listPlanTemplates, startPlanTemplate } from "../api/plans";
import type { PlanTemplateResponse } from "../types/api";

interface PlanTemplatesProps {
  // Shown above the cards; the Plans page and the home page word it differently.
  heading?: string;
}

// Curated study tracks. "Start this plan" creates an ordinary plan (resources and InterviewPal packs included) and
// opens it. Renders nothing if the templates can't be loaded: creating a plan by hand still works.
export function PlanTemplates({ heading = "Start from a curated track" }: PlanTemplatesProps) {
  const navigate = useNavigate();
  const [templates, setTemplates] = useState<PlanTemplateResponse[] | null>(null);
  const [starting, setStarting] = useState<string | null>(null);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    listPlanTemplates()
      .then(setTemplates)
      .catch(() => setTemplates([]));
  }, []);

  async function start(key: string) {
    setStarting(key);
    setError(null);
    try {
      const plan = await startPlanTemplate(key);
      navigate(`/plans/${plan.id}`);
    } catch {
      setError("We couldn't start that plan. Please try again.");
      setStarting(null);
    }
  }

  if (!templates || templates.length === 0) return null;

  return (
    <section className="dashboard-section" aria-label="Curated tracks">
      <h2 className="section-heading">{heading}</h2>
      {error && <p className="error">{error}</p>}
      <div className="board-cards">
        {templates.map((template) => {
          const minutes = template.resources.reduce((sum, r) => sum + r.minutes, 0);
          const packs = template.interviewpal_pack_keys.length;
          return (
            <div key={template.key} className="board-card template-card">
              <div className="board-card-name">{template.name}</div>
              <div className="board-card-count">
                {template.resources.length} resources · about {Math.round(minutes / 5) * 5} min reading
                {packs > 0 && ` · ${packs} practice session${packs === 1 ? "" : "s"}`}
              </div>
              <p className="plan-card-description">{template.description}</p>
              <button
                className="btn btn-primary"
                onClick={() => start(template.key)}
                disabled={starting !== null}
              >
                {starting === template.key ? "Starting..." : "Start this plan"}
              </button>
            </div>
          );
        })}
      </div>
    </section>
  );
}
