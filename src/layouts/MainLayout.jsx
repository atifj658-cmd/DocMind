import "./MainLayout.css";
import { useState } from "react";
import Sidebar from "../components/Sidebar";
import Navbar from "../components/Navbar";

function MainLayout({
  children,
  conversations,
  setActiveConversationId,
  theme,
  setTheme
}) {
  // Mobile aur tablet sidebar ki open/close state.
  const [isMobileSidebarOpen, setIsMobileSidebarOpen] = useState(false);

  const closeMobileSidebar = () => {
    setIsMobileSidebarOpen(false);
  };

  return (
    <div className={`app-shell ${theme}`}>
      {isMobileSidebarOpen && (
        <button
          type="button"
          className="sidebar-overlay"
          aria-label="Close navigation menu"
          onClick={closeMobileSidebar}
        />
      )}

      <Sidebar
        conversations={conversations}
        setActiveConversationId={setActiveConversationId}
        isMobileOpen={isMobileSidebarOpen}
        onClose={closeMobileSidebar}
      />

      <div className="main-content">
        <Navbar
          theme={theme}
          setTheme={setTheme}
          onMenuClick={() => setIsMobileSidebarOpen(true)}
        />

        <main className="page-content">
          {children}
        </main>
      </div>
    </div>
  );
}

export default MainLayout;