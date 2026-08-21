import React, { useState } from "react";
import { useAuth } from "../context/AuthContext";
import { sendChatMessage, saveReport } from "../api";
import EconomicChart from "./EconomicChart";
import FormattedOutput from "./FormattedOutput";
import {
  Compass,
  Play,
  BookmarkPlus,
  FileDown,
  CheckCircle2,
  AlertCircle,
  FileText,
  TrendingUp,
  RefreshCw,
} from "lucide-react";

const RESEARCH_THEMES = [
  {
    id: "gdp-capex",
    title: "GDP Growth & Public Capex Trajectory",
    description: "Analyze how capital expenditure drove post-pandemic real GDP growth from 2021-22 to 2024-25.",
    query: "Provide a comprehensive comparative analysis of India's real GDP growth rates and Central Government Capital Expenditure (Capex in Lakh Crore) from 2021-22 to 2024-25. Include numerical figures, key policy drivers, and exact page citations.",
    years: ["2021-22", "2022-23", "2023-24", "2024-25"],
  },
  {
    id: "inflation-fiscal",
    title: "Inflation Dynamics & Fiscal Consolidation",
    description: "Compare headline CPI/WPI inflation and fiscal deficit consolidation path over recent years.",
    query: "Analyze India's fiscal deficit trajectory (% of GDP) and retail CPI inflation rates across 2021-22, 2022-23, 2023-24, and 2024-25. Discuss the fiscal glide path and inflation management measures cited in the surveys.",
    years: ["2021-22", "2022-23", "2023-24", "2024-25"],
  },
  {
    id: "sector-growth",
    title: "Sectoral Dynamics (Agriculture, Industry, Services)",
    description: "Compare the Gross Value Added (GVA) growth across Agriculture, Manufacturing, and Services.",
    query: "Compare the sectoral GVA growth rates of Agriculture & Allied, Industry (Manufacturing), and Services across the last 3 Economic Survey years. Highlight structural shifts and productivity drivers.",
    years: ["2022-23", "2023-24", "2024-25"],
  },
  {
    id: "external-trade",
    title: "External Sector & Forex Resilience",
    description: "Assess India's balance of payments, merchandise exports, and foreign exchange reserves.",
    query: "Evaluate India's external sector performance: Current Account Deficit (CAD % of GDP), Forex Reserves (USD Billion), and export performance across recent Economic Surveys.",
    years: ["2022-23", "2023-24", "2024-25"],
  },
];

export default function ResearchMode() {
  const { token, user } = useAuth();
  const [selectedTheme, setSelectedTheme] = useState(RESEARCH_THEMES[0].id);
  const [customQuery, setCustomQuery] = useState("");
  const [selectedYears, setSelectedYears] = useState(["2022-23", "2023-24", "2024-25"]);
  const [loading, setLoading] = useState(false);
  const [result, setResult] = useState(null);
  const [error, setError] = useState("");
  const [saveSuccess, setSaveSuccess] = useState("");

  const handleSelectTheme = (theme) => {
    setSelectedTheme(theme.id);
    setCustomQuery(theme.query);
    setSelectedYears(theme.years);
  };

  const handleRunResearch = async () => {
    const query = customQuery.trim() || RESEARCH_THEMES.find((t) => t.id === selectedTheme)?.query;
    if (!query || loading) return;

    setLoading(true);
    setError("");
    setSaveSuccess("");
    setResult(null);

    try {
      const response = await sendChatMessage(
        query,
        null, // new research session
        selectedYears,
        token
      );
      setResult(response);
    } catch (err) {
      setError(err.message || "Research synthesis failed.");
    } finally {
      setLoading(false);
    }
  };

  const handleSaveReport = async () => {
    if (!token || !user) {
      setError("Please sign in to save research reports.");
      return;
    }
    if (!result) return;

    try {
      const activeTheme = RESEARCH_THEMES.find((t) => t.id === selectedTheme);
      const title = activeTheme ? activeTheme.title : "Custom Economic Analysis";

      await saveReport(
        {
          title,
          summary: result.answer.slice(0, 180),
          content: result.answer,
          year_coverage: selectedYears,
        },
        token
      );
      setSaveSuccess("Report successfully saved to your Research Library!");
      setTimeout(() => setSaveSuccess(""), 4000);
    } catch (err) {
      setError(err.message || "Failed to save report.");
    }
  };

  const handleExportMarkdown = () => {
    if (!result) return;
    const blob = new Blob([result.answer], { type: "text/markdown;charset=utf-8" });
    const url = URL.createObjectURL(blob);
    const link = document.createElement("a");
    link.href = url;
    link.download = `economic-survey-research-${new Date().toISOString().slice(0, 10)}.md`;
    link.click();
    URL.revokeObjectURL(url);
  };

  return (
    <div className="research-mode-container">
      <div className="research-header">
        <div className="header-badge">
          <Compass size={20} />
          <span>Multi-Year Deep Research</span>
        </div>
        <h2>Economic Survey Research Studio</h2>
        <p className="subtitle">
          Synthesize multi-year policy trends, compare structural shifts across survey editions, and generate publication-ready policy briefs.
        </p>
      </div>

      {/* Preset Themes Grid */}
      <div className="theme-grid">
        {RESEARCH_THEMES.map((theme) => (
          <div
            key={theme.id}
            className={`theme-card ${selectedTheme === theme.id ? "active" : ""}`}
            onClick={() => handleSelectTheme(theme)}
          >
            <div className="theme-card-header">
              <TrendingUp size={18} className="theme-icon" />
              <h4>{theme.title}</h4>
            </div>
            <p className="theme-desc">{theme.description}</p>
            <div className="theme-years">
              {theme.years.map((y) => (
                <span key={y} className="badge badge-year text-xs">
                  {y}
                </span>
              ))}
            </div>
          </div>
        ))}
      </div>

      {/* Query Customizer */}
      <div className="card query-box">
        <div className="card-header">
          <h3>Research Objective & Prompt</h3>
        </div>

        <div className="form-group">
          <textarea
            className="research-textarea"
            rows={4}
            value={customQuery || RESEARCH_THEMES.find((t) => t.id === selectedTheme)?.query || ""}
            onChange={(e) => setCustomQuery(e.target.value)}
            placeholder="Customize your multi-year analytical inquiry..."
          />
        </div>

        <div className="research-controls">
          <div className="years-select-bar">
            <span className="text-xs text-muted">Surveys in Scope:</span>
            {["2021-22", "2022-23", "2023-24", "2024-25", "2025-26"].map((y) => (
              <button
                key={y}
                type="button"
                className={`year-pill ${selectedYears.includes(y) ? "active" : ""}`}
                onClick={() =>
                  setSelectedYears((prev) =>
                    prev.includes(y) ? prev.filter((item) => item !== y) : [...prev, y]
                  )
                }
              >
                {y}
              </button>
            ))}
          </div>

          <button
            className="btn btn-primary"
            onClick={handleRunResearch}
            disabled={loading}
          >
            {loading ? (
              <>
                <RefreshCw size={16} className="spin" />
                <span>Synthesizing Multi-Year Evidence...</span>
              </>
            ) : (
              <>
                <Play size={16} />
                <span>Execute Deep Research</span>
              </>
            )}
          </button>
        </div>
      </div>

      {saveSuccess && (
        <div className="auth-alert success">
          <CheckCircle2 size={16} />
          <span>{saveSuccess}</span>
        </div>
      )}

      {error && (
        <div className="auth-alert error">
          <AlertCircle size={16} />
          <span>{error}</span>
        </div>
      )}

      {/* Synthesis Output */}
      {result && (
        <div className="card synthesis-result-card">
          <div className="synthesis-header">
            <div>
              <span className="badge badge-success">Research Synthesis Complete</span>
              <h3>Executive Policy Findings</h3>
            </div>

            <div className="synthesis-actions">
              <button className="btn btn-outline btn-sm" onClick={handleExportMarkdown}>
                <FileDown size={15} />
                <span>Export Markdown</span>
              </button>
              <button className="btn btn-primary btn-sm" onClick={handleSaveReport}>
                <BookmarkPlus size={15} />
                <span>Save to Library</span>
              </button>
            </div>
          </div>

          {/* Dynamic Recharts Visualization */}
          {result.chart_data && (
            <div className="synthesis-chart-wrapper">
              <EconomicChart chartData={result.chart_data} />
            </div>
          )}

          {/* Report Body */}
          <div className="synthesis-body">
            <FormattedOutput content={result.answer} />
          </div>

          {/* Citations Matrix */}
          {result.sources && result.sources.length > 0 && (
            <div className="synthesis-citations">
              <h4>Verified Official Sources ({result.sources.length} pages):</h4>
              <div className="citations-grid">
                {result.sources.map((src, idx) => (
                  <div key={idx} className="citation-mini-card">
                    <div className="mini-card-header">
                      <span className="badge badge-year">{src.year}</span>
                      <span className="badge badge-page">Page {src.page_number}</span>
                    </div>
                    {src.chapter_title && <p className="mini-chapter">{src.chapter_title}</p>}
                    <p className="mini-text">"{src.text.slice(0, 160)}..."</p>
                  </div>
                ))}
              </div>
            </div>
          )}
        </div>
      )}
    </div>
  );
}
