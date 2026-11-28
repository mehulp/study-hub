import { useEffect, useState } from "react";
import { useParams, Link, useNavigate } from "react-router-dom";
import { getBoard, removeItemFromBoard } from "../api/board";
import { listItems, createItem } from "../api/items";
import { copyPlan } from "../api/plans";
import { packByKey } from "../lib/interviewpalPacks";
import type { BoardWithItemsResponse, BoardItemResponse } from "../types/api";
import { AppLayout } from "../layout/AppLayout";
import { BoardItemsList } from "../components/BoardItemsList";
import { AddItemsToBoardDialog } from "../components/AddItemsToBoardDialog";
import { InviteToBoardDialog } from "../components/InviteToBoardDialog";
import { EyeIcon, PlusIcon, UserPlusIcon } from "../lib/icons";

export function BoardPage() {
  const { boardId } = useParams<{ boardId: string }>();
  const [board, setBoard] = useState<BoardWithItemsResponse | null>(null);
  const [error, setError] = useState<string | null>(null);
  const [addDialogOpen, setAddDialogOpen] = useState(false);
  const [inviteDialogOpen, setInviteDialogOpen] = useState(false);
  // Which of the viewer's own Library URLs already exist — checked once so
  // "Save to My Resources" can show an already-saved state instead of
  // failing after a click (Decision #89).
  const [savedUrls, setSavedUrls] = useState<Set<string>>(new Set());
  const [copying, setCopying] = useState(false);
  const navigate = useNavigate();

  function refetch() {
    if (!boardId) return;
    getBoard(boardId)
      .then(setBoard)
      .catch(() => setError("We couldn't load this board. Please try again."));
  }

  useEffect(refetch, [boardId]);

  // Only a non-owner viewer can save a copy (the owner already owns every
  // item on their own board) — skip the extra fetch entirely for owners.
  // Depends on just the role, not the whole `board` object, so this doesn't
  // re-fetch every time refetch() runs a new board object through state.
  const role = board?.role;
  useEffect(() => {
    if (!role || role === "owner") return;
    listItems()
      .then((items) => setSavedUrls(new Set(items.map((item) => item.url))))
      .catch(() => {
        // Non-fatal: the button just won't show an "already saved" state
        // up front, and a genuine idempotent re-save still no-ops safely.
      });
  }, [role]);

  async function handleSaveToLibrary(item: BoardItemResponse) {
    try {
      // A duplicate URL isn't rejected — Items treats re-ingesting a known
      // (owner, source, external_id) as idempotent success (Decision #33),
      // so this never needs special-case duplicate handling here.
      await createItem({
        title: item.title,
        url: item.url,
        imageUrl: item.preview_media_url,
        tags: item.tags,
      });
      setSavedUrls((prev) => new Set(prev).add(item.url));
    } catch {
      setError("We couldn't save that resource. Please try again.");
    }
  }

  async function handleRemove(itemId: string) {
    if (!board || !boardId) return;
    if (!window.confirm("Remove this item from the board?")) return;
    try {
      await removeItemFromBoard(boardId, itemId);
      setBoard({ ...board, items: board.items.filter((item) => item.item_id !== itemId) });
    } catch {
      setError("We couldn't remove that item. Please try again.");
    }
  }

  // A shared plan: copy it into your own plans (its resources in order, its packs), then open your copy.
  async function handleCopyPlan() {
    if (!board) return;
    setCopying(true);
    setError(null);
    try {
      const plan = await copyPlan({
        name: board.name,
        description: board.description,
        interviewpal_pack_keys: board.pack_keys,
        resources: board.items.map((item) => ({ title: item.title, url: item.url, tags: item.tags })),
      });
      navigate(`/plans/${plan.id}`);
    } catch {
      setError("We couldn't copy this plan. Please try again.");
      setCopying(false);
    }
  }

  const isOwner = board?.role === "owner";
  const packNames = (board?.pack_keys ?? []).map((key) => packByKey(key)?.label).filter(Boolean);

  return (
    <AppLayout>
      <Link to="/boards" className="board-page-back">
        ‹ Boards
      </Link>

      {error && <p className="error">{error}</p>}
      {!board && !error && <p className="loading-state">Loading board...</p>}

      {board && (
        <>
          <div className="page-heading">
            <h1>{board.name}</h1>
            <p>
              {board.is_plan ? "Shared plan · " : ""}
              {board.items.length} resource{board.items.length === 1 ? "" : "s"}
              {board.is_plan && board.items.length > 0 ? ", in reading order" : ""}
            </p>
            {board.description && <p className="plan-description">{board.description}</p>}
            {packNames.length > 0 && (
              <p className="plan-description">Practice in InterviewPal: {packNames.join(", ")}</p>
            )}
            {board.is_plan && !isOwner && (
              <div className="plan-practise">
                <button className="btn btn-primary" onClick={handleCopyPlan} disabled={copying}>
                  {copying ? "Copying..." : "Copy to my plans"}
                </button>
                <p className="plan-practise-hint">
                  Your copy is yours to follow: your own progress and practice, nothing shared back.
                </p>
              </div>
            )}
          </div>

          {/* RBAC made visible, not just enforced: an owner can manage this
              board's contents; a Viewer (Decision #10) sees a read-only
              banner and never sees a mutation control rendered at all, not
              a disabled one. */}
          {isOwner ? (
            <div className="board-status-banner owner">You own this board</div>
          ) : (
            <div className="board-status-banner">
              <EyeIcon size={16} />
              Read-only board — Shared with you by{" "}
              {board.owner_first_name ?? board.owner_email ?? "the owner"}
            </div>
          )}

          {isOwner && (
            <div className="section-header">
              <span />
              <div className="board-page-actions">
                <button className="btn btn-secondary" onClick={() => setInviteDialogOpen(true)}>
                  <UserPlusIcon size={16} />
                  Invite
                </button>
                <button className="btn btn-secondary" onClick={() => setAddDialogOpen(true)}>
                  <PlusIcon size={16} />
                  Add Resources
                </button>
              </div>
            </div>
          )}

          <BoardItemsList
            items={board.items}
            onRemove={isOwner ? handleRemove : undefined}
            onSaveToLibrary={isOwner ? undefined : handleSaveToLibrary}
            savedUrls={savedUrls}
          />
        </>
      )}

      {addDialogOpen && board && (
        <AddItemsToBoardDialog
          boardId={board.id}
          boardName={board.name}
          existingItemIds={new Set(board.items.map((item) => item.item_id))}
          onClose={() => setAddDialogOpen(false)}
          onAdded={refetch}
        />
      )}

      {inviteDialogOpen && board && (
        <InviteToBoardDialog
          boardId={board.id}
          boardName={board.name}
          onClose={() => setInviteDialogOpen(false)}
        />
      )}
    </AppLayout>
  );
}
