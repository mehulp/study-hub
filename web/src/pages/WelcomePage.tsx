import { useState } from "react";
import { Link, Navigate } from "react-router-dom";
import { useAuth } from "../auth/AuthContext";
import { BookIcon } from "../lib/icons";
import { INTERVIEWPAL_URL } from "../lib/interviewpalPacks";

// Set by Delete my account just before it reloads this page, so the page can say the account is gone (once).
export const ACCOUNT_DELETED_KEY = "study_hub.account_deleted";

function takeAccountDeleted(): boolean {
  try {
    const deleted = sessionStorage.getItem(ACCOUNT_DELETED_KEY) === "1";
    sessionStorage.removeItem(ACCOUNT_DELETED_KEY);
    return deleted;
  } catch {
    return false;
  }
}

// The front door for someone who is not signed in: what Study Hub is, how it works with InterviewPal, and what is stored.
// Signed-in visitors go straight to Today.
export function WelcomePage() {
  const { isAuthenticated } = useAuth();
  const [accountDeleted] = useState(takeAccountDeleted);
  if (isAuthenticated) return <Navigate to="/" replace />;

  return (
    <div className="welcome">
      <header className="welcome-header">
        <span className="app-header-brand">
          <BookIcon className="app-header-brand-icon" size={22} />
          <span className="app-header-brand-text">
            <span className="app-header-title">Study Hub</span>
            <span className="app-header-subtitle">Plan what to study. Practise it out loud.</span>
          </span>
        </span>
        <Link to="/login" className="btn btn-secondary">
          Log in
        </Link>
      </header>

      <main className="welcome-main">
        {accountDeleted && <p className="welcome-notice">Your account and everything in it have been deleted.</p>}

        <section className="welcome-hero">
          <h1>Prepare for interviews with a plan, not a pile of bookmarks.</h1>
          <p>
            Study Hub turns what you want to learn into a plan you work through in order. Each plan comes with practice
            sessions in InterviewPal, where you answer real interview questions out loud and see how you did.
          </p>
          <div className="welcome-actions">
            <Link to="/signup" className="btn btn-primary">
              Create a free account
            </Link>
            <a href={INTERVIEWPAL_URL} className="btn btn-secondary">
              Try InterviewPal, no account needed
            </a>
          </div>
        </section>

        <section className="welcome-video" aria-label="See it in action">
          <h2>See it in action</h2>
          <p>A 75-second walkthrough on a fresh account: start a track, practise in InterviewPal, see it on the plan.</p>
          <video src="/demo.webm" poster="/demo-poster.jpg" controls muted playsInline preload="none" width={1280} height={720}>
            <a href="/demo.webm">Download the walkthrough video</a>
          </video>
        </section>

        <section className="welcome-steps" aria-label="How it works">
          <div className="welcome-step">
            <span className="welcome-step-label">1 · Plan</span>
            <h2>Start a curated track</h2>
            <p>
              One click gives you a plan of hand-picked articles and papers, such as System Design Foundations, with a
              reading time for each. Or build your own from anything you save.
            </p>
          </div>
          <div className="welcome-step">
            <span className="welcome-step-label">2 · Read</span>
            <h2>Work through it in order</h2>
            <p>Today shows the next resource in each plan and your progress. Mark things started and done as you go.</p>
          </div>
          <div className="welcome-step">
            <span className="welcome-step-label">3 · Practise</span>
            <h2>Answer out loud</h2>
            <p>
              Each plan has practice sessions in InterviewPal. When you come back, the plan shows how the session went,
              so reading and practising stay together.
            </p>
          </div>
        </section>

        <section className="welcome-privacy" aria-label="Your data">
          <h2>Your data</h2>
          <p>
            Study Hub stores your name, email, and the resources and plans you create. Nothing is sold or shared, and
            Study Hub has no ads or tracking scripts. You can delete your account and everything in it at any time from the account
            menu. InterviewPal keeps your answers in your own browser; it has no accounts.
          </p>
        </section>
      </main>
    </div>
  );
}
