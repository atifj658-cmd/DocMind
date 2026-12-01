import "./Sidebar.css";
import { useState } from "react";
import {
  LayoutDashboard,
  Files,
  MessageSquare,
  Search,
  Settings,
  History,
  Plus,
  ChevronDown
} from "lucide-react";

import { NavLink, useNavigate } from "react-router-dom";

function Sidebar({
  conversations = [],
  setActiveConversationId,
  isMobileOpen,
  onClose
}) {
  const navigate = useNavigate();
  const [isHistoryOpen, setIsHistoryOpen] = useState(true);

  const menuItems = [
    { name: "Dashboard", path: "/", icon: LayoutDashboard },
    { name: "My Documents", path: "/documents", icon: Files },
    { name: "AI Chat", path: "/chat", icon: MessageSquare },
    { name: "AI Search", path: "/search", icon: Search },
    { name: "Settings", path: "/settings", icon: Settings }
  ];

  // Start a new conversation
 const handleNewChat = () => {
  setActiveConversationId(null);
  navigate("/chat");
  onClose();
};
  // Open an existing conversation
const handleOpenConversation = (conversationId) => {
  setActiveConversationId(conversationId);
  navigate("/chat");
  onClose();
};

  return (
    <aside className={`sidebar ${isMobileOpen ? "mobile-open" : ""}`}>

      <div className="sidebar-logo">
        <div className="logo-icon">D</div>
        <h2>DocMind</h2>
      </div>

      <p className="menu-heading">WORKSPACE</p>

      <nav className="sidebar-menu">
        {menuItems.map((item) => {
          const Icon = item.icon;

          return (
            <NavLink
  to={item.path}
  key={item.name}
  onClick={onClose}
  className={({ isActive }) =>
    isActive ? "menu-link active" : "menu-link"
  }
>
              <Icon size={19} />
              <span>{item.name}</span>
            </NavLink>
          );
        })}
      </nav>

      {/* Chat History Section */}
      <div className="chat-history-section">

        <div className="chat-history-header">

          <button
            type="button"
            className="new-chat-btn"
            onClick={handleNewChat}
          >
            <Plus size={18} />
            <span>New Chat</span>
          </button>

          <button
            type="button"
            className="history-toggle-btn"
            onClick={() => setIsHistoryOpen((prev) => !prev)}
          >
            <span>
              <History size={17} />
              Chat History
            </span>

            <ChevronDown
              size={17}
              className={isHistoryOpen ? "history-chevron open" : "history-chevron"}
            />
          </button>

        </div>

        {isHistoryOpen && (
          <div className="chat-history-list">

            {conversations.length === 0 ? (
              <p className="empty-history">
                No conversations yet
              </p>
            ) : (
              conversations.map((chat) => (
                <button
                  type="button"
                  key={chat.id}
                  className="history-chat-item"
                  onClick={() => handleOpenConversation(chat.id)}
                  title={chat.title}
                >
                  <MessageSquare size={16} />
                  <span>{chat.title}</span>
                </button>
              ))
            )}

          </div>
        )}

      </div>

      <div className="sidebar-footer">
        <p>AI Powered Document Workspace</p>
        <span>Version 1.0</span>
      </div>

    </aside>
  );
}

export default Sidebar;
