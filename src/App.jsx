
import { useState } from "react";
import { BrowserRouter, Routes, Route } from "react-router-dom";

import MainLayout from "./layouts/MainLayout";
import Dashboard from "./pages/Dashboard";
import Documents from "./pages/Documents";
import Chat from "./pages/Chat";
import Search from "./pages/Search";
import Settings from "./pages/Settings";

// Shared application state
function App() {
  // Shared document library
  const [files, setFiles] = useState([]);

  // Chat conversations
  const [conversations, setConversations] = useState([]);

  // Currently active conversation
  const [activeConversationId, setActiveConversationId] = useState(null);
  //  Theme state for the entire application
  const [theme, setTheme] = useState("light");

  return (
    <BrowserRouter>
      <MainLayout
  conversations={conversations}
  setActiveConversationId={setActiveConversationId}
  theme={theme}
  setTheme={setTheme}
>
        <Routes>
          <Route
  path="/"
  element={
    <Dashboard
      files={files}
      conversations={conversations}
    />
  }
/>

          <Route
            path="/documents"
            element={
              <Documents
                files={files}
                setFiles={setFiles}
              />
            }
          />

          <Route
            path="/chat"
            element={
              <Chat
  key={activeConversationId || "new-chat"}
  files={files}
  setFiles={setFiles}
  conversations={conversations}
  setConversations={setConversations}
  activeConversationId={activeConversationId}
  setActiveConversationId={setActiveConversationId}
/>
            }
          />

          <Route path="/search" element={<Search />} />
         <Route
  path="/settings"
  element={
    <Settings
      theme={theme}
      setTheme={setTheme}
    />
  }
/>
        </Routes>
      </MainLayout>
    </BrowserRouter>
  );
}

export default App;
