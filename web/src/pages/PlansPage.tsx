import { useEffect, useState } from "react";
import { useNavigate } from "react-router-dom";
import { AppLayout } from "../layout/AppLayout";
import { listPlans } from "../api/plans";
import type { PlanResponse } from "../types/api";
import { PlanCards } from "../components/PlanCards";
import { PlanFormDialog } from "../components/PlanFormDialog";
import { PlanTemplates } from "../components/PlanTemplates";
import { PlusIcon } from "../lib/icons";

// Dedicated Plans destination (roadmap Phase 1, Decision #85) -- same
// "give it real visual prominence, not a buried section" reasoning as
// BoardsPage (redesign spec section 24).
export function PlansPage() {
  const [plans, setPlans] = useState<PlanResponse[] | null>(null);
  const [error, setError] = useState<string | null>(null);
  const [createOpen, setCreateOpen] = useState(false);
  const navigate = useNavigate();

  useEffect(() => {
    listPlans()
      .then(setPlans)
      .catch(() => setError("We couldn't load your plans. Please try again."));
  }, []);

  return (
    <AppLayout>
      <div className="section-header">
        <div className="page-heading">
          <h1>Plans</h1>
          <p>Sequenced study plans, with a status for each resource.</p>
        </div>
        {plans && plans.length > 0 && (
          <button className="btn btn-primary" onClick={() => setCreateOpen(true)}>
            <PlusIcon size={16} />
            New Plan
          </button>
        )}
      </div>

      {error && <p className="error">{error}</p>}
      {!plans && !error && <p className="loading-state">Loading plans...</p>}

      {/* A new account sees the curated tracks first; once there are plans, they come after them. */}
      {plans && plans.length === 0 && <PlanTemplates heading="Start with a curated track" />}
      {plans && <PlanCards plans={plans} onCreateFirst={() => setCreateOpen(true)} />}
      {plans && plans.length > 0 && <PlanTemplates heading="Start another curated track" />}

      {createOpen && (
        <PlanFormDialog
          onClose={() => setCreateOpen(false)}
          onSaved={(plan) => navigate(`/plans/${plan.id}`)} // straight into the new plan, to add resources
        />
      )}
    </AppLayout>
  );
}
