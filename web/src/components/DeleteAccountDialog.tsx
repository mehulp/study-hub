import { useState } from "react";
import { useAuth } from "../auth/AuthContext";
import { ACCOUNT_DELETED_KEY } from "../pages/WelcomePage";

interface DeleteAccountDialogProps {
  onClose: () => void;
}

// "Delete my account" from the avatar menu. It says exactly what goes, asks for an explicit tick, and then deletes
// everything (see api/auth.ts). A failure part-way leaves the account in place and can simply be retried.
export function DeleteAccountDialog({ onClose }: DeleteAccountDialogProps) {
  const { deleteAccount } = useAuth();
  const [sure, setSure] = useState(false);
  const [deleting, setDeleting] = useState(false);
  const [error, setError] = useState<string | null>(null);

  async function handleDelete() {
    setDeleting(true);
    setError(null);
    try {
      await deleteAccount();
      // A fresh load of the welcome page, which says the account is gone. (Navigating inside the app raced with the
      // signed-out redirect of the page you were on, which could land on Log in instead.)
      try {
        sessionStorage.setItem(ACCOUNT_DELETED_KEY, "1");
      } catch {
        // storage blocked: the welcome page still shows, just without the notice
      }
      window.location.replace("/welcome");
    } catch {
      setError("Not everything could be deleted. Your account is still here: please try again.");
      setDeleting(false);
    }
  }

  return (
    <div className="dialog-backdrop">
      <div className="dialog" role="dialog" aria-labelledby="delete-account-title">
        <h3 id="delete-account-title">Delete my account</h3>
        <p>
          This permanently deletes your account and everything in it: your resources, your plans and their practice
          history, the boards you created, and your access to boards others shared with you. It cannot be undone.
        </p>
        <p className="dialog-hint">
          Your InterviewPal questions and history are not affected: they live only in your browser.
        </p>
        <label className="check-row">
          <input type="checkbox" checked={sure} onChange={(e) => setSure(e.target.checked)} disabled={deleting} />
          I understand that this deletes everything and cannot be undone.
        </label>
        {error && <p className="error">{error}</p>}
        <div className="dialog-actions">
          <button type="button" className="btn btn-secondary" onClick={onClose} disabled={deleting}>
            Cancel
          </button>
          <button type="button" className="btn btn-danger-solid" onClick={handleDelete} disabled={!sure || deleting}>
            {deleting ? "Deleting..." : "Delete my account"}
          </button>
        </div>
      </div>
    </div>
  );
}
