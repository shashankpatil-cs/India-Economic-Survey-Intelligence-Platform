import React, { useState, useRef, useEffect } from "react";
import { useAuth } from "../context/AuthContext";
import { sendChatMessage, saveReport } from "../api";
import EconomicChart from "./EconomicChart";
import FormattedOutput from "./FormattedOutput";
import {
  Send,
  Bot,
  User,
  Sparkles,
  BookmarkPlus,
  ChevronDown,
  ChevronUp,
  FileText,
  Filter,
  CheckCircle2,
  AlertCircle,
  Plus,
} from "lucide-react";

const AVAILABLE_YEARS = ["2025-26", "2024-25", "2023-24", "2022-23", "2021-22", "2020-21", "2019-20"];

const STARTER_PROMPTS = [
  "What was India's real GDP growth rate in 2023-24 and what drove it?",
  "Compare capital expenditure (Capex) trends between 2021-22 and 2023-24.",
  "What are the major highlights and growth metrics of the Services sector?",
  "How has headline CPI retail inflation trended across recent surveys?",
];

export default function UserChat({ activeSessionId, onSessionCreated }) {
  const { token, user } = useAuth();
  const [messages, setMessages] = useState([]);
  const [input, setInput] = useState("");
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState("");
  const [selectedYears, setSelectedYears] = useState(["2023-24", "2024-25"]);
  const [expandedSources, setExpandedSources] = useState({});
  const [saveSuccess, setSaveSuccess] = useState("");
  const [sessionId, setSessionId] = useState(activeSessionId || null);

  const messagesEndRef = useRef(null);

  const scrollToBottom = () => {
    messagesEndRef.current?.scrollIntoView({ behavior: "smooth" });
  };

  useEffect(() => {
    scrollToBottom();
  }, [messages, loading]);

  const toggleYear = (y) => {
    setSelectedYears((prev) =>
      prev.includes(y) ? prev.filter((item) => item !== y) : [...prev, y]
    );
  };

  const toggleSources = (idx) => {
    setExpandedSources((prev) => ({
      ...prev,
      [idx]: !prev[idx],
    }));
  };

  const handleSend = async (questionToSend) => {
    const query = questionToSend || input.trim();
    if (!query || loading) return;

    setError("");
    setSaveSuccess("");

    // Append user message immediately
    const userMsg = {
      id: Date.now().toString(),
      role: "user",
      content: query,
      created_at: new Date().toISOString(),
    };

    setMessages((prev) => [...prev, userMsg]);
    setInput("");
    setLoading(true);

    try {
      const response = await sendChatMessage(
        query,
        sessionId,
        selectedYears,
        token
      );

      const assistantMsg = {
        id: (Date.now() + 1).toString(),
        role: "assistant",
        content: response.answer,
        sources: response.sources || [],
        chart_data: response.chart_data || null,
        created_at: new Date().toISOString(),
      };

      setMessages((prev) => [...prev, assistantMsg]);

      if (response.session_id && response.session_id !== sessionId) {
        setSessionId(response.session_id);
        if (onSessionCreated) onSessionCreated(response.session_id);
      }
    } catch (err) {
      setError(err.message || "Failed to get response from Claude Agent.");
    } finally {
      setLoading(false);
    }
  };

  const handleSaveAsReport = async (msg) => {
    if (!token || !user) {
      setError("Please sign in to save research reports.");
      return;
    }

    try {
      await saveReport(
        {
          title: `Research Report: ${msg.content.slice(0, 45)}...`,
          summary: msg.content.slice(0, 160),
          content: msg.content,
          year_coverage: selectedYears,
        },
        token
      );
      setSaveSuccess("Report saved to your Research Library!");
      setTimeout(() => setSaveSuccess(""), 3500);
    } catch (err) {
      setError(err.message || "Could not save report.");
    }
  };

  const handleResetChat = () => {
    setMessages([]);
    setSessionId(null);
    setError("");
  };

  return (
    <div className="chat-container">
      {/* Top Filter Bar */}
      <div className="chat-filter-bar">
        <div className="filter-label">
          <Filter size={15} />
          <span>Target Surveys:</span>
        </div>
        <div className="year-pills">
          {AVAILABLE_YEARS.map((y) => (
            <button
              key={y}
              type="button"
              className={`year-pill ${selectedYears.includes(y) ? "active" : ""}`}
              onClick={() => toggleYear(y)}
            >
              {y}
            </button>
          ))}
          {selectedYears.length === 0 && (
            <span className="text-warning text-xs">(Searching all years)</span>
          )}
        </div>
        <button
          className="btn btn-outline btn-xs new-chat-btn"
          onClick={handleResetChat}
          title="Start fresh conversation"
        >
          <Plus size={14} />
          <span>New Query</span>
        </button>
      </div>

      {saveSuccess && (
        <div className="auth-alert success top-banner">
          <CheckCircle2 size={16} />
          <span>{saveSuccess}</span>
        </div>
      )}

      {error && (
        <div className="auth-alert error top-banner">
          <AlertCircle size={16} />
          <span>{error}</span>
        </div>
      )}

      {/* Messages Scroll Area */}
      <div className="chat-messages-scroll">
        {messages.length === 0 ? (
          <div className="chat-welcome">
            <div className="welcome-icon">
              <Sparkles size={36} />
            </div>
            <h2>India Economic Survey Intelligence</h2>
            <p className="welcome-subtitle">
              Ask multi-year macroeconomic questions, compare fiscal metrics, explore sectoral trends,
              and verify claims with exact official page citations.
            </p>

            <div className="starter-prompts">
              <p className="starter-title">Suggested Research Topics:</p>
              <div className="starter-grid">
                {STARTER_PROMPTS.map((prompt, idx) => (
                  <button
                    key={idx}
                    className="starter-card"
                    onClick={() => handleSend(prompt)}
                  >
                    <span>{prompt}</span>
                  </button>
                ))}
              </div>
            </div>
          </div>
        ) : (
          messages.map((msg, idx) => (
            <div key={msg.id || idx} className={`chat-bubble-row ${msg.role}`}>
              <div className="chat-avatar">
                {msg.role === "assistant" ? <Bot size={18} /> : <User size={18} />}
              </div>

              <div className="chat-bubble-content">
                <div className="chat-bubble-header">
                  <span className="bubble-author">
                    {msg.role === "assistant" ? "Claude Economic Agent" : "You"}
                  </span>
                </div>

                {msg.role === "assistant" ? (
                  <div className="bubble-text assistant-prose-bubble">
                    <FormattedOutput content={msg.content} />
                  </div>
                ) : (
                  <div className="bubble-text user-bubble">{msg.content}</div>
                )}

                {/* Recharts dynamic visualization */}
                {msg.chart_data && (
                  <div className="bubble-chart-area">
                    <EconomicChart chartData={msg.chart_data} />
                  </div>
                )}

                {/* Evidence & Official Citations */}
                {msg.role === "assistant" && msg.sources && msg.sources.length > 0 && (
                  <div className="citations-box">
                    <button
                      className="citations-toggle"
                      onClick={() => toggleSources(idx)}
                    >
                      <FileText size={14} />
                      <span>
                        Official Citations & Sources ({msg.sources.length} pages verified)
                      </span>
                      {expandedSources[idx] ? <ChevronUp size={14} /> : <ChevronDown size={14} />}
                    </button>

                    {expandedSources[idx] && (
                      <div className="citations-list">
                        {msg.sources.map((src, sIdx) => (
                          <div key={sIdx} className="citation-card">
                            <div className="citation-card-header">
                              <span className="badge badge-year">{src.year}</span>
                              <span className="badge badge-page">Page {src.page_number}</span>
                              {src.score > 0 && (
                                <span className="badge badge-score">
                                  {Math.round(src.score * 100)}% match
                                </span>
                              )}
                            </div>
                            {src.chapter_title && (
                              <p className="citation-chapter">
                                <strong>Chapter:</strong> {src.chapter_title}
                              </p>
                            )}
                            <p className="citation-text">"{src.text}"</p>
                          </div>
                        ))}
                      </div>
                    )}
                  </div>
                )}

                {/* Action Bar */}
                {msg.role === "assistant" && (
                  <div className="bubble-actions">
                    <button
                      className="btn-action"
                      onClick={() => handleSaveAsReport(msg)}
                      title="Save this analysis as a Report"
                    >
                      <BookmarkPlus size={14} />
                      <span>Save as Report</span>
                    </button>
                  </div>
                )}
              </div>
            </div>
          ))
        )}

        {loading && (
          <div className="chat-bubble-row assistant">
            <div className="chat-avatar">
              <Bot size={18} />
            </div>
            <div className="chat-bubble-content loading-bubble">
              <div className="typing-indicator">
                <span></span>
                <span></span>
                <span></span>
              </div>
              <p className="thinking-text">
                Claude Agent researching Economic Surveys and verifying page citations...
              </p>
            </div>
          </div>
        )}

        <div ref={messagesEndRef} />
      </div>

      {/* Input Area */}
      <div className="chat-input-area">
        <form
          onSubmit={(e) => {
            e.preventDefault();
            handleSend();
          }}
          className="chat-input-form"
        >
          <input
            type="text"
            className="chat-input"
            placeholder="Ask about GDP growth, fiscal deficit, inflation, capex, or sector trends..."
            value={input}
            onChange={(e) => setInput(e.target.value)}
            disabled={loading}
          />
          <button
            type="submit"
            className="btn btn-primary btn-icon-round"
            disabled={loading || !input.trim()}
          >
            <Send size={16} />
          </button>
        </form>
      </div>
    </div>
  );
}
