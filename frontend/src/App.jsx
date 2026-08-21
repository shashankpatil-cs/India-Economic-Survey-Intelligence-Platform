import React, { useState } from "react";
import { AuthProvider, useAuth } from "./context/AuthContext";
import UserChat from "./components/UserChat";
import ResearchMode from "./components/ResearchMode";
import SavedReports from "./components/SavedReports";
import AdminDashboard from "./components/AdminDashboard";
import AuthModal from "./components/AuthModal";
import {
  MessageSquare,
  Compass,
  Bookmark,
  Shield,
  LogIn,
  LogOut,
  User as UserIcon,
  Sparkles,
} from "lucide-react";

function MainLayout() {
  const { user, role, isAdmin, logout } = useAuth();
  const [activeTab, setActiveTab] = useState("chat");
  const [authModalOpen, setAuthModalOpen] = useState(false);

  return (
    <div className="platform-app">
      {/* Top Navbar */}
      <header className="navbar">
        <div className="navbar-brand">
          <div className="brand-flag">🇮🇳</div>
          <div>
            <h1 className="brand-title">India Economic Survey Intelligence</h1>
            <span className="brand-subtitle">
              Official Survey Retrieval • Claude Agent Reasoning • BAAI/bge-m3 Embeddings
            </span>
          </div>
        </div>

        {/* User / Auth Controls */}
        <div className="navbar-actions">
          {user ? (
            <div className="user-profile-badge">
              <UserIcon size={16} className="text-muted" />
              <span className="user-email">{user.email}</span>
              <span className={`role-pill ${isAdmin ? "admin" : "user"}`}>
                {isAdmin ? "Admin" : "Analyst"}
              </span>
              <button
                className="btn-icon"
                title="Sign Out"
                onClick={logout}
              >
                <LogOut size={16} />
              </button>
            </div>
          ) : (
            <button
              className="btn btn-outline btn-sm"
              onClick={() => setAuthModalOpen(true)}
            >
              <LogIn size={15} />
              <span>Sign In / Register</span>
            </button>
          )}
        </div>
      </header>

      {/* Main Container with Sidebar + Content */}
      <div className="platform-body">
        {/* Navigation Sidebar */}
        <nav className="sidebar">
          <div className="sidebar-section">
            <span className="sidebar-heading">Intelligence</span>
            <button
              className={`sidebar-nav-item ${activeTab === "chat" ? "active" : ""}`}
              onClick={() => setActiveTab("chat")}
            >
              <MessageSquare size={18} />
              <span>Research Chat</span>
            </button>

            <button
              className={`sidebar-nav-item ${activeTab === "research" ? "active" : ""}`}
              onClick={() => setActiveTab("research")}
            >
              <Compass size={18} />
              <span>Research Studio</span>
              <span className="tab-pill">Deep Dive</span>
            </button>

            <button
              className={`sidebar-nav-item ${activeTab === "reports" ? "active" : ""}`}
              onClick={() => setActiveTab("reports")}
            >
              <Bookmark size={18} />
              <span>Saved Reports</span>
            </button>
          </div>

          <div className="sidebar-section">
            <span className="sidebar-heading">Administration</span>
            <button
              className={`sidebar-nav-item ${activeTab === "admin" ? "active" : ""}`}
              onClick={() => {
                if (!user) {
                  setAuthModalOpen(true);
                } else {
                  setActiveTab("admin");
                }
              }}
            >
              <Shield size={18} />
              <span>Admin Portal</span>
              {isAdmin && <span className="tab-pill admin">Manager</span>}
            </button>
          </div>

          {/* Sidebar Footnote */}
          <div className="sidebar-footer">
            <div className="footer-stat">
              <Sparkles size={14} className="text-accent" />
              <span>Grounding: 100% Official Surveys</span>
            </div>
            <p className="text-muted text-xs">
              Powered by Supabase pgvector + Claude Tool Calling
            </p>
          </div>
        </nav>

        {/* Viewport Content */}
        <main className="content-area">
          {activeTab === "chat" && <UserChat />}
          {activeTab === "research" && <ResearchMode />}
          {activeTab === "reports" && <SavedReports />}
          {activeTab === "admin" && <AdminDashboard />}
        </main>
      </div>

      <AuthModal
        isOpen={authModalOpen}
        onClose={() => setAuthModalOpen(false)}
      />
    </div>
  );
}

export default function App() {
  return (
    <AuthProvider>
      <MainLayout />
    </AuthProvider>
  );
}
