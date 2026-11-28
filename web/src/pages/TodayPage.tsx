import { useEffect, useState } from "react";
import { Link } from "react-router-dom";
import { useAuth } from "../auth/AuthContext";
import { listPlans, updatePlanItem } from "../api/plans";
import { listSharedWithMe } from "../api/board";
import type { PlanItemResponse, PlanItemStatus, PlanResponse } from "../types/api";
import { AppLayout } from "../layout/AppLayout";
import { AffirmationWidget } from "../components/AffirmationWidget";
import { PlanTemplates } from "../components/PlanTemplates";
import { PracticeButtons } from "../components/PracticeButtons";
import { nextUp, planProgress } from "../lib/today";
import { formatDate } from "../lib/formatDate";

const SHOWN_PLANS = 3; // the most recent plans that still have something to do

// The home page: what to study now. Each recent plan shows its progress, the one resource to read next (with buttons
// to mark it started or done) and its InterviewPal practice buttons. A new account starts from a curated track.
export function TodayPage() {
  const { currentUser } = useAuth();
  const [plans, setPlans] = useState<PlanResponse[] | null>(null);
  const [sharedCount, setSharedCount] = useState(0);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    listPlans()
      .then(setPlans)
      .catch(() => setError("We couldn't load your plans. Please try again."));
    listSharedWithMe()
      .then((boards) => setSharedCount(boards.length))
      .catch(() => {});
  }, []);

  async function setStatus(plan: PlanResponse, item: PlanItemResponse, status: PlanItemStatus) {
    try {
      const updated = await updatePlanItem(plan.id, item.item_id, { status });
      setPlans((current) =>
        current?.map((p) =>
          p.id === plan.id ? { ...p, items: p.items.map((i) => (i.item_id === item.item_id ? updated : i)) } : p,
        ) ?? current,
      );
    } catch {
      setError("We couldn't update that resource. Please try again.");
    }
  }

  const isNewAccount = plans?.length === 0;
  const name = currentUser?.first_name;
  const active = (plans ?? []).filter((plan) => planProgress(plan).remaining > 0 || plan.items.length === 0);
  const finished = (plans ?? []).length - active.length;

  return (
    <AppLayout>
      <div className="page-heading">
        <h1>{`${isNewAccount ? "Welcome" : "Welcome back"}${name ? `, ${name}` : ""}!`}</h1>
        <p>{isNewAccount ? "Pick a track to start, or build your own plan." : "Here's what to study next."}</p>
      </div>

      <AffirmationWidget />

      {error && <p className="error">{error}</p>}
      {!plans && !error && <p className="loading-state">Loading your plans...</p>}

      {isNewAccount && (
        <>
          <PlanTemplates heading="Start with a curated track" />
          <p className="today-own-plan">
            Prefer your own material? Save resources in the <Link to="/library">Library</Link>, then{" "}
            <Link to="/plans">build a plan</Link>.
          </p>
        </>
      )}

      {plans && plans.length > 0 && (
        <section className="dashboard-section" aria-label="Your plans">
          <div className="today-plans">
            {active.slice(0, SHOWN_PLANS).map((plan) => (
              <TodayPlanCard key={plan.id} plan={plan} onStatus={setStatus} />
            ))}
          </div>
          {active.length === 0 && (
            <p className="empty-state">
              Every plan is finished. Well done! <Link to="/plans">Start another track</Link> to keep going.
            </p>
          )}
          <p className="today-more">
            {active.length > SHOWN_PLANS && `${active.length - SHOWN_PLANS} more plan(s) in progress. `}
            {finished > 0 && `${finished} finished. `}
            <Link to="/plans">All plans</Link>
          </p>
        </section>
      )}

      {sharedCount > 0 && (
        <p className="today-more">
          {sharedCount} board{sharedCount === 1 ? " is" : "s are"} shared with you. <Link to="/boards">Open boards</Link>
        </p>
      )}
    </AppLayout>
  );
}

interface TodayPlanCardProps {
  plan: PlanResponse;
  onStatus: (plan: PlanResponse, item: PlanItemResponse, status: PlanItemStatus) => void;
}

function TodayPlanCard({ plan, onStatus }: TodayPlanCardProps) {
  const { done, total } = planProgress(plan);
  const next = nextUp(plan);
  const percent = total ? Math.round((done / total) * 100) : 0;
  return (
    <article className="today-plan">
      <div className="today-plan-head">
        <Link to={`/plans/${plan.id}`} className="today-plan-name">
          {plan.name}
        </Link>
        <span className="today-plan-count">
          {total ? `${done} of ${total} done` : "No resources yet"}
        </span>
      </div>
      {total > 0 && (
        <div
          className="today-progress"
          role="progressbar"
          aria-label={`${plan.name} progress`}
          aria-valuemin={0}
          aria-valuemax={100}
          aria-valuenow={percent}
        >
          <div className="today-progress-fill" style={{ width: `${percent}%` }} />
        </div>
      )}
      {next && (
        <div className="today-next">
          <span className="today-next-label">{next.status === "in_progress" ? "Continue" : "Next up"}</span>
          <a href={next.url} target="_blank" rel="noreferrer" className="today-next-title">
            {next.title}
          </a>
          <span className="today-next-meta">
            {next.estimated_effort_minutes ? `about ${next.estimated_effort_minutes} min` : ""}
            {next.estimated_effort_minutes && next.target_date ? " · " : ""}
            {next.target_date ? `due ${formatDate(next.target_date)}` : ""}
          </span>
          <div className="today-next-actions">
            {next.status === "not_started" && (
              <button className="btn btn-secondary btn-sm" onClick={() => onStatus(plan, next, "in_progress")}>
                Mark started
              </button>
            )}
            <button className="btn btn-secondary btn-sm" onClick={() => onStatus(plan, next, "completed")}>
              Mark done
            </button>
          </div>
        </div>
      )}
      <PracticeButtons plan={plan} />
    </article>
  );
}
