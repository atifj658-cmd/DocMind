
import "./Settings.css";
import {
  Palette,
  MessageSquare,
  Info,
  Check
} from "lucide-react";

function Settings({ theme, setTheme }) {
  const themes = [
    { name: "Light", value: "light", color: "#F8FAFC" },
    { name: "Midnight Blue", value: "midnight", color: "#2563EB" },
    { name: "Emerald Green", value: "emerald", color: "#059669" },
    { name: "Royal Purple", value: "purple", color: "#8B5CF6" },
    { name: "Warm Graphite", value: "graphite", color: "#D97706" }
  ];

  return (
    <div className="settings-page">
      <div className="settings-heading">
        <h1>Settings</h1>
        <p>Customize your DocMind workspace.</p>
      </div>

      <section className="settings-card">
        <div className="settings-card-heading">
          <Palette size={20} />
          <div>
            <h2>Appearance</h2>
            <p>Choose your preferred workspace theme.</p>
          </div>
        </div>

        <div className="settings-theme-options">
          {themes.map((item) => (
            <button
              key={item.value}
              className={`settings-theme-option ${
                theme === item.value ? "selected" : ""
              }`}
              onClick={() => setTheme(item.value)}
            >
              <span
                className="settings-theme-color"
                style={{ background: item.color }}
              />
              <span>{item.name}</span>
              {theme === item.value && <Check size={17} />}
            </button>
          ))}
        </div>
      </section>

      <section className="settings-card">
        <div className="settings-card-heading">
          <MessageSquare size={20} />
          <div>
            <h2>Chat Preferences</h2>
            <p>AI response preferences will be available here.</p>
          </div>
        </div>
        <p className="settings-note">
          More chat customization options will be introduced
          with the AI backend integration.
        </p>
      </section>

      <section className="settings-card">
        <div className="settings-card-heading">
          <Info size={20} />
          <div>
            <h2>About DocMind</h2>
            <p>AI-powered smart document workspace.</p>
          </div>
        </div>
        <div className="settings-about-info">
          <span>Application</span>
          <strong>DocMind</strong>
          <span>Version</span>
          <strong>1.0</strong>
          <span>Technology</span>
          <strong>React · AI · RAG</strong>
        </div>
      </section>
    </div>
  );
}

export default Settings;
