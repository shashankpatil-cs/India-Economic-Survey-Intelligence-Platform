import React, { useState, useEffect, useCallback } from "react";
import { useAuth } from "../context/AuthContext";
import {
  listAdminSurveys,
  uploadAdminSurvey,
  deleteAdminSurvey,
} from "../api";
import {
  UploadCloud,
  FileText,
  Trash2,
  RefreshCw,
  CheckCircle2,
  Clock,
  AlertTriangle,
  Layers,
  Calendar,
  ShieldCheck,
} from "lucide-react";

const PRESET_YEARS = [
  "2025-26",
  "2024-25",
  "2023-24",
  "2022-23",
  "2021-22",
  "2020-21",
  "2019-20",
];

export default function AdminDashboard() {
  const { token, isAdmin, user } = useAuth();
  const [surveys, setSurveys] = useState([]);
  const [loading, setLoading] = useState(true);
  const [uploading, setUploading] = useState(false);
  const [uploadError, setUploadError] = useState("");
  const [uploadSuccess, setUploadSuccess] = useState("");

  // Form states
  const [file, setFile] = useState(null);
  const [year, setYear] = useState("2024-25");
  const [customYear, setCustomYear] = useState("");
  const [volume, setVolume] = useState("Volume 1");
  const [title, setTitle] = useState("");

  const fetchSurveys = useCallback(async () => {
    if (!token) return;
    try {
      setLoading(true);
      const data = await listAdminSurveys(token);
      setSurveys(data);
    } catch (err) {
      console.error("Failed to load surveys:", err);
    } finally {
      setLoading(false);
    }
  }, [token]);

  useEffect(() => {
    fetchSurveys();
  }, [fetchSurveys]);

  // Auto-poll when any survey is in 'processing' status
  useEffect(() => {
    const hasProcessing = surveys.some((s) => s.status === "processing");
    if (!hasProcessing) return;

    const interval = setInterval(() => {
      listAdminSurveys(token)
        .then(setSurveys)
        .catch(() => {});
    }, 4000);

    return () => clearInterval(interval);
  }, [surveys, token]);

  const handleFileChange = (e) => {
    const selected = e.target.files[0];
    if (selected) {
      if (!selected.name.toLowerCase().endsWith(".pdf")) {
        setUploadError("Only PDF files are supported.");
        return;
      }
      setFile(selected);
      setUploadError("");
      const effectiveYear = year === "custom" ? customYear : year;
      if (!title) {
        setTitle(`Economic Survey ${effectiveYear} ${volume}`);
      }
    }
  };

  const handleUpload = async (e) => {
    e.preventDefault();
    if (!file) {
      setUploadError("Please select an Economic Survey PDF file.");
      return;
    }

    const effectiveYear = year === "custom" ? customYear.trim() : year;
    if (!effectiveYear) {
      setUploadError("Please specify a survey year (e.g. 2024-25).");
      return;
    }

    setUploading(true);
    setUploadError("");
    setUploadSuccess("");

    try {
      await uploadAdminSurvey(file, effectiveYear, title, volume, token);
      setUploadSuccess(
        `Survey '${file.name}' uploaded! Structure-aware extraction and BGE-M3 indexing started in the background.`
      );
      setFile(null);
      setTitle("");
      // Reset file input
      const fileInput = document.getElementById("admin-pdf-input");
      if (fileInput) fileInput.value = "";
      await fetchSurveys();
    } catch (err) {
      setUploadError(err.message || "Upload failed.");
    } finally {
      setUploading(false);
    }
  };

  const handleDelete = async (surveyId, surveyTitle) => {
    if (!window.confirm(`Are you sure you want to delete '${surveyTitle}' and all its indexed chunks?`)) {
      return;
    }
    try {
      await deleteAdminSurvey(surveyId, token);
      setSurveys((prev) => prev.filter((s) => s.id !== surveyId));
    } catch (err) {
      alert(err.message || "Failed to delete survey.");
    }
  };

  if (!isAdmin) {
    return (
      <div className="card admin-restricted">
        <AlertTriangle size={36} className="text-warning" />
        <h2>Admin Access Required</h2>
        <p>Your current role is '{user ? "user" : "guest"}'. Please sign in with an administrator account to upload and manage Economic Survey documents.</p>
      </div>
    );
  }

  return (
    <div className="admin-container">
      <div className="admin-header">
        <div>
          <h2>Economic Survey Document Management</h2>
          <p className="subtitle">
            Upload official Economic Survey PDFs, trigger page-aware chunking, and index with BAAI/bge-m3 embeddings.
          </p>
        </div>
        <button className="btn btn-secondary btn-sm" onClick={fetchSurveys} disabled={loading}>
          <RefreshCw size={16} className={loading ? "spin" : ""} />
          <span>Refresh</span>
        </button>
      </div>

      {/* Upload Box */}
      <div className="card upload-card">
        <div className="card-header">
          <div className="badge-icon">
            <UploadCloud size={20} />
          </div>
          <h3>Upload New Economic Survey</h3>
        </div>

        {uploadError && (
          <div className="auth-alert error">
            <AlertTriangle size={16} />
            <span>{uploadError}</span>
          </div>
        )}

        {uploadSuccess && (
          <div className="auth-alert success">
            <CheckCircle2 size={16} />
            <span>{uploadSuccess}</span>
          </div>
        )}

        <form onSubmit={handleUpload} className="admin-form">
          <div className="form-grid">
            <div className="form-group">
              <label htmlFor="survey-year">Survey Financial Year *</label>
              <select
                id="survey-year"
                value={year}
                onChange={(e) => {
                  setYear(e.target.value);
                  const effectiveYear = e.target.value === "custom" ? customYear : e.target.value;
                  setTitle(`Economic Survey ${effectiveYear} ${volume}`);
                }}
              >
                {PRESET_YEARS.map((y) => (
                  <option key={y} value={y}>
                    {y}
                  </option>
                ))}
                <option value="custom">Custom Year...</option>
              </select>
            </div>

            {year === "custom" && (
              <div className="form-group">
                <label htmlFor="custom-year">Enter Custom Year</label>
                <input
                  id="custom-year"
                  type="text"
                  placeholder="e.g. 2018-19"
                  value={customYear}
                  onChange={(e) => setCustomYear(e.target.value)}
                  required
                />
              </div>
            )}

            <div className="form-group">
              <label htmlFor="survey-volume">Volume / Part</label>
              <select
                id="survey-volume"
                value={volume}
                onChange={(e) => {
                  setVolume(e.target.value);
                  const effectiveYear = year === "custom" ? customYear : year;
                  setTitle(`Economic Survey ${effectiveYear} ${e.target.value}`);
                }}
              >
                <option value="Volume 1">Volume 1 (Macroeconomic Overview)</option>
                <option value="Volume 2">Volume 2 (Sectoral Developments)</option>
                <option value="Full Report">Full Combined Report</option>
                <option value="Statistical Appendix">Statistical Appendix</option>
              </select>
            </div>

            <div className="form-group">
              <label htmlFor="survey-title">Document Display Title</label>
              <input
                id="survey-title"
                type="text"
                value={title}
                placeholder="Economic Survey 2024-25 Volume 1"
                onChange={(e) => setTitle(e.target.value)}
              />
            </div>
          </div>

          <div className="file-dropzone">
            <input
              id="admin-pdf-input"
              type="file"
              accept=".pdf"
              onChange={handleFileChange}
              disabled={uploading}
            />
            <div className="dropzone-inner">
              <FileText size={32} className="dropzone-icon" />
              {file ? (
                <div>
                  <p className="file-name">{file.name}</p>
                  <p className="file-size">{(file.size / 1024 / 1024).toFixed(2)} MB</p>
                </div>
              ) : (
                <div>
                  <p className="dropzone-title">Click to browse or drop an official Economic Survey PDF</p>
                  <p className="dropzone-hint">Supports full volumes and statistical appendices</p>
                </div>
              )}
            </div>
          </div>

          <button
            type="submit"
            className="btn btn-primary"
            disabled={uploading || !file}
          >
            {uploading ? (
              <>
                <RefreshCw size={16} className="spin" />
                <span>Uploading & Starting Indexing...</span>
              </>
            ) : (
              <>
                <UploadCloud size={16} />
                <span>Upload & Index Survey</span>
              </>
            )}
          </button>
        </form>
      </div>

      {/* Surveys List */}
      <div className="card table-card">
        <div className="card-header">
          <div className="badge-icon">
            <Layers size={20} />
          </div>
          <h3>Indexed Economic Surveys ({surveys.length})</h3>
        </div>

        {loading && surveys.length === 0 ? (
          <div className="table-loading">
            <RefreshCw size={24} className="spin" />
            <p>Loading surveys...</p>
          </div>
        ) : surveys.length === 0 ? (
          <div className="table-empty">
            <p>No Economic Surveys uploaded yet. Upload your first PDF above!</p>
          </div>
        ) : (
          <div className="table-responsive">
            <table className="admin-table">
              <thead>
                <tr>
                  <th>Year</th>
                  <th>Title & Volume</th>
                  <th>Pages</th>
                  <th>Indexed Chunks</th>
                  <th>Status</th>
                  <th>Uploaded</th>
                  <th>Actions</th>
                </tr>
              </thead>
              <tbody>
                {surveys.map((s) => (
                  <tr key={s.id}>
                    <td>
                      <span className="badge badge-year">{s.year}</span>
                    </td>
                    <td>
                      <strong>{s.title}</strong>
                      {s.volume && <span className="text-muted"> ({s.volume})</span>}
                    </td>
                    <td>{s.total_pages || "—"}</td>
                    <td>
                      <span className="badge badge-chunks">{s.num_chunks} chunks</span>
                    </td>
                    <td>
                      {s.status === "ready" && (
                        <span className="status-badge ready">
                          <CheckCircle2 size={14} /> Ready
                        </span>
                      )}
                      {s.status === "processing" && (
                        <span className="status-badge processing">
                          <Clock size={14} className="spin" /> Indexing...
                        </span>
                      )}
                      {s.status === "error" && (
                        <span className="status-badge error">
                          <AlertTriangle size={14} /> Error
                        </span>
                      )}
                    </td>
                    <td className="text-muted">
                      {s.created_at ? new Date(s.created_at).toLocaleDateString() : "—"}
                    </td>
                    <td>
                      <button
                        className="btn-icon danger"
                        title="Delete survey"
                        onClick={() => handleDelete(s.id, s.title)}
                      >
                        <Trash2 size={16} />
                      </button>
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        )}
      </div>
    </div>
  );
}
