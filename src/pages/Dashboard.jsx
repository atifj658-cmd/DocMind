import "./Dashboard.css";
import {
  FileText,
  MessageSquare,
  HardDrive,
  Upload,
  CalendarDays
} from "lucide-react";
import { useNavigate } from "react-router-dom";

function Dashboard({ files = [], conversations = [] }) {
  const navigate = useNavigate();

  // File size ko readable format mein convert karta hai.
  const formatFileSize = (bytes = 0) => {
    if (bytes < 1024) return `${bytes} B`;
    if (bytes < 1024 * 1024) return `${(bytes / 1024).toFixed(1)} KB`;
    if (bytes < 1024 ** 3) {
      return `${(bytes / (1024 * 1024)).toFixed(1)} MB`;
    }

    return `${(bytes / 1024 ** 3).toFixed(2)} GB`;
  };

  // Total storage ko KB, MB ya GB mein show karta hai.
  const totalStorage = files.reduce(
    (total, file) => total + (file.size || 0),
    0
  );

  const formatStorage = (bytes) => {
    if (bytes === 0) return "0 MB";
    if (bytes < 1024 * 1024) {
      return `${(bytes / 1024).toFixed(1)} KB`;
    }
    if (bytes < 1024 ** 3) {
      return `${(bytes / (1024 * 1024)).toFixed(1)} MB`;
    }

    return `${(bytes / 1024 ** 3).toFixed(2)} GB`;
  };

  // Files array mein newest uploads end par add hote hain.
  // Is liye last 5 files ko reverse karke latest first show karte hain.
  const recentFiles = [...files].slice(-5).reverse();

  const stats = [
    {
      title: "Total Documents",
      value: files.length,
      icon: FileText
    },
    {
      title: "AI Conversations",
      value: conversations.length,
      icon: MessageSquare
    },
    {
      title: "Storage Used",
      value: formatStorage(totalStorage),
      icon: HardDrive
    }
  ];

  const getFileType = (fileName) => {
    return fileName.split(".").pop().toUpperCase();
  };

  const formatUploadDate = (timestamp) => {
    if (!timestamp) return "Date unavailable";

    const date = new Date(timestamp);

    if (Number.isNaN(date.getTime())) return "Date unavailable";

    return date.toLocaleDateString("en-GB", {
      day: "2-digit",
      month: "short",
      year: "numeric"
    });
  };

  return (
    <div className="dashboard">
      <div className="welcome-section">
        <div>
          <h1>Welcome to DocMind 👋</h1>
          <p>Your intelligent document workspace.</p>
        </div>

        <button
          className="upload-btn"
          onClick={() => navigate("/documents")}
        >
          <Upload size={18} />
          Upload Document
        </button>
      </div>

      <div className="stats-grid">
        {stats.map((item) => {
          const Icon = item.icon;

          return (
            <div className="stat-card" key={item.title}>
              <div className="stat-icon">
                <Icon size={22} />
              </div>

              <p>{item.title}</p>
              <h2>{item.value}</h2>
            </div>
          );
        })}
      </div>

      <div className="recent-section">
        <div className="recent-heading">
          <div>
            <h2>Recent Documents</h2>
            <p>Your latest uploaded documents.</p>
          </div>

          {files.length > 0 && (
            <button
              className="view-all-btn"
              onClick={() => navigate("/documents")}
            >
              View all
            </button>
          )}
        </div>

        {recentFiles.length === 0 ? (
          <div className="recent-empty">
            <FileText size={34} />
            <h3>No documents yet</h3>
            <p>
              Upload your first document to start building your workspace.
            </p>

            <button
              className="empty-upload-btn"
              onClick={() => navigate("/documents")}
            >
              <Upload size={16} />
              Upload Document
            </button>
          </div>
        ) : (
          <div className="recent-document-list">
            {recentFiles.map((file) => (
              <div className="recent-document-item" key={file.id}>
                <div className="recent-file-icon">
                  <FileText size={21} />
                </div>

                <div className="recent-document-info">
                  <h3 title={file.name}>{file.name}</h3>

                  <div className="recent-document-meta">
                    <span className="recent-file-type">
                      {getFileType(file.name)}
                    </span>

                    <span>{formatFileSize(file.size)}</span>

                    <span className="recent-upload-date">
                      <CalendarDays size={13} />
                      {formatUploadDate(file.uploadedAt)}
                    </span>
                  </div>
                </div>
              </div>
            ))}
          </div>
        )}
      </div>
    </div>
  );
}

export default Dashboard;
