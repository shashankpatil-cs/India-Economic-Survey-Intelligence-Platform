import React, { useState, useEffect, useCallback } from "react";
import { useAuth } from "../context/AuthContext";
import { listSavedReports, deleteSavedReport } from "../api";
import FormattedOutput from "./FormattedOutput";
import {
  Bookmark,
  FileDown,
  Trash2,
  Calendar,
  Layers,
  FileText,
  RefreshCw,
  ExternalLink,
} from "lucide-react";

export default function SavedReports() {
  const { token, user } = useAuth();
  const [reports, setReports] = useState([]);
  const [loading, setLoading] = useState(true);
  const [activeReport, setActiveReport] = useState(null);

  const fetchReports = useCallback(async () => {
    if (!token) {
      setLoading(false);
      return;
    }
    try {
      setLoading(true);
      const data = await listSavedReports(token);
      setReports(data);
    } catch (err) {
      console.error("Could not load reports:", err);
    } finally {
      setLoading(false);
    }
  }, [token]);

  useEffect(() => {
    fetchReports();
  }, [fetchReports]);

  const handleDelete = async (reportId, reportTitle) => {
    if (!window.confirm(`Delete report '${reportTitle}'?`)) return;
    try {
      await deleteSavedReport(reportId, token);
      setReports((prev) => prev.filter((r) => r.id !== reportId));
      if (activeReport?.id === reportId) setActiveReport(null);
    } catch (err) {
      alert("Failed to delete report.");
    }
  };

  const handleDownload = (report) => {
    const blob = new Blob([report.content], { type: "text/markdown;charset=utf-8" });
    const url = URL.createObjectURL(blob);
    const link = document.createElement("a");
    link.href = url;
    link.download = `${report.title.replace(/\s+/g, "-").toLowerCase()}.md`;
    link.click();
    URL.revokeObjectURL(url);
  };

  if (!user) {
    return (
      <div className="card text-center p-8">
        <Bookmark size={36} className="text-muted mx-auto mb-3" />
        <h3>Sign In to Access Your Saved Reports</h3>
        <p className="text-muted">
          Your saved research reports, cross-year syntheses, and policy briefs will be stored here.
        </p>
      </div>
    );
  }

  return (
    <div className="saved-reports-container">
      <div className="reports-header">
        <div>
          <h2>Research Reports Library</h2>
          <p className="subtitle">
            Saved macroeconomic policy briefs, multi-year comparisons, and verified survey excerpts.
          </p>
        </div>
        <button className="btn btn-secondary btn-sm" onClick={fetchReports} disabled={loading}>
          <RefreshCw size={15} className={loading ? "spin" : ""} />
          <span>Refresh</span>
        </button>
      </div>

      {loading && reports.length === 0 ? (
        <div className="table-loading">
          <RefreshCw size={24} className="spin" />
          <p>Loading your saved reports...</p>
        </div>
      ) : reports.length === 0 ? (
        <div className="card empty-state-card">
          <FileText size={36} className="text-muted mb-2" />
          <h3>No Saved Reports Yet</h3>
          <p>Run a query in Research Chat or Research Studio and click "Save as Report" to build your library.</p>
        </div>
      ) : (
        <div className="reports-layout">
          {/* Reports Grid */}
          <div className="reports-grid">
            {reports.map((report) => (
              <div
                key={report.id}
                className={`report-card ${activeReport?.id === report.id ? "active" : ""}`}
                onClick={() => setActiveReport(report)}
              >
                <div className="report-card-top">
                  <span className="report-date">
                    <Calendar size={13} />
                    {new Date(report.created_at).toLocaleDateString()}
                  </span>
                  <div className="report-card-actions">
                    <button
                      className="btn-icon"
                      title="Download Markdown"
                      onClick={(e) => {
                        e.stopPropagation();
                        handleDownload(report);
                      }}
                    >
                      <FileDown size={14} />
                    </button>
                    <button
                      className="btn-icon danger"
                      title="Delete Report"
                      onClick={(e) => {
                        e.stopPropagation();
                        handleDelete(report.id, report.title);
                      }}
                    >
                      <Trash2 size={14} />
                    </button>
                  </div>
                </div>

                <h4 className="report-title">{report.title}</h4>
                <p className="report-summary">{report.summary || report.content.slice(0, 120)}...</p>

                {report.year_coverage && report.year_coverage.length > 0 && (
                  <div className="report-years">
                    {report.year_coverage.map((y) => (
                      <span key={y} className="badge badge-year text-xs">
                        {y}
                      </span>
                    ))}
                  </div>
                )}
              </div>
            ))}
          </div>

          {/* Active Report Reader View */}
          {activeReport && (
            <div className="card report-reader-card">
              <div className="reader-header">
                <div>
                  <span className="badge badge-year">Saved Research Brief</span>
                  <h3>{activeReport.title}</h3>
                  <span className="text-xs text-muted">
                    Saved on {new Date(activeReport.created_at).toLocaleString()}
                  </span>
                </div>
                <button
                  className="btn btn-outline btn-sm"
                  onClick={() => handleDownload(activeReport)}
                >
                  <FileDown size={15} />
                  <span>Download .MD</span>
                </button>
              </div>

              <div className="reader-content">
                <FormattedOutput content={activeReport.content} />
              </div>
            </div>
          )}
        </div>
      )}
    </div>
  );
}
