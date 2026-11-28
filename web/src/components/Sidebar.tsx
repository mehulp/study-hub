import { useLocation, useNavigate } from "react-router-dom";
import { BookIcon, BoardsIcon, ChecklistIcon, HomeIcon } from "../lib/icons";

interface SidebarProps {
  className?: string;
}

// The main destinations: Today (what to study now), your plans, every saved resource, and shared boards. (Synced browser bookmarks, when an account has any, show at the
// foot of the Library page.)
export function Sidebar({ className }: SidebarProps) {
  const location = useLocation();
  const navigate = useNavigate();

  const isToday = location.pathname === "/";
  const isLibrary = location.pathname === "/library";
  const isBoards = location.pathname.startsWith("/board");
  const isPlans = location.pathname.startsWith("/plans");

  return (
    <nav className={`app-sidebar${className ? ` ${className}` : ""}`}>
      <div className="app-sidebar-section">
        <button
          className={`app-sidebar-link${isToday ? " active" : ""}`}
          onClick={() => navigate("/")}
        >
          <HomeIcon size={16} />
          Today
        </button>
        <button
          className={`app-sidebar-link${isPlans ? " active" : ""}`}
          onClick={() => navigate("/plans")}
        >
          <ChecklistIcon size={16} />
          Plans
        </button>
        <button
          className={`app-sidebar-link${isLibrary ? " active" : ""}`}
          onClick={() => navigate("/library")}
        >
          <BookIcon size={16} />
          Library
        </button>
        <button
          className={`app-sidebar-link${isBoards ? " active" : ""}`}
          onClick={() => navigate("/boards")}
        >
          <BoardsIcon size={16} />
          Boards
        </button>
      </div>
    </nav>
  );
}
