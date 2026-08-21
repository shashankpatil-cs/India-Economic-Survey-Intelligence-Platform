import React, { useState } from "react";
import ReactMarkdown from "react-markdown";
import remarkGfm from "remark-gfm";
import {
  Copy,
  Check,
  FileText,
  Clock,
  Sparkles,
  BookOpen,
} from "lucide-react";

/**
 * Preprocesses markdown text to enhance inline citation tags
 * Converts [Survey 2023-24, Chapter 1, Page 14] to styled citation anchors.
 */
function preprocessCitations(text) {
  if (!text) return "";
  // Highlight inline citation patterns like [Survey 2023-24, Chapter..., Page...]
  return text.replace(
    /\[(Survey\s+[\d-]+[^\]]*Page\s+\d+[^\]]*)\]/gi,
    "`🔖 $1`"
  );
}

export default function FormattedOutput({ content, className = "" }) {
  const [copied, setCopied] = useState(false);

  if (!content) return null;

  const handleCopy = async () => {
    try {
      await navigator.clipboard.writeText(content);
      setCopied(true);
      setTimeout(() => setCopied(false), 2000);
    } catch (err) {
      console.warn("Failed to copy text:", err);
    }
  };

  // Approximate reading time calculation
  const words = content.trim().split(/\s+/).length;
  const readingTimeMinutes = Math.max(1, Math.ceil(words / 200));

  const processedText = preprocessCitations(content);

  return (
    <div className={`formatted-output-container ${className}`}>
      {/* Top Meta Bar */}
      <div className="output-meta-bar">
        <div className="meta-info">
          <span className="meta-badge">
            <Clock size={12} />
            <span>{readingTimeMinutes} min read</span>
          </span>
          <span className="meta-badge">
            <BookOpen size={12} />
            <span>{words} words</span>
          </span>
        </div>

        <button
          className="btn-copy-output"
          onClick={handleCopy}
          title="Copy analysis to clipboard"
        >
          {copied ? (
            <>
              <Check size={13} className="text-emerald" />
              <span className="text-emerald">Copied</span>
            </>
          ) : (
            <>
              <Copy size={13} />
              <span>Copy Analysis</span>
            </>
          )}
        </button>
      </div>

      {/* Rendered Markdown Body */}
      <div className="markdown-prose">
        <ReactMarkdown
          remarkPlugins={[remarkGfm]}
          components={{
            h1: ({ node, ...props }) => (
              <h1 className="prose-h1" {...props} />
            ),
            h2: ({ node, ...props }) => (
              <div className="prose-h2-wrapper">
                <span className="h2-indicator" />
                <h2 className="prose-h2" {...props} />
              </div>
            ),
            h3: ({ node, ...props }) => (
              <h3 className="prose-h3" {...props} />
            ),
            h4: ({ node, ...props }) => (
              <h4 className="prose-h4" {...props} />
            ),
            p: ({ node, ...props }) => (
              <p className="prose-p" {...props} />
            ),
            strong: ({ node, ...props }) => (
              <strong className="prose-strong" {...props} />
            ),
            em: ({ node, ...props }) => (
              <em className="prose-em" {...props} />
            ),
            ul: ({ node, ...props }) => (
              <ul className="prose-ul" {...props} />
            ),
            ol: ({ node, ...props }) => (
              <ol className="prose-ol" {...props} />
            ),
            li: ({ node, ...props }) => (
              <li className="prose-li" {...props} />
            ),
            blockquote: ({ node, ...props }) => (
              <blockquote className="prose-blockquote" {...props} />
            ),
            table: ({ node, ...props }) => (
              <div className="prose-table-container">
                <table className="prose-table" {...props} />
              </div>
            ),
            thead: ({ node, ...props }) => (
              <thead className="prose-thead" {...props} />
            ),
            th: ({ node, ...props }) => (
              <th className="prose-th" {...props} />
            ),
            td: ({ node, ...props }) => (
              <td className="prose-td" {...props} />
            ),
            code: ({ node, inline, ...props }) => {
              const text = String(props.children);
              if (text.startsWith("🔖")) {
                return (
                  <span className="inline-citation-tag">
                    <FileText size={11} />
                    <span>{text.replace("🔖", "").trim()}</span>
                  </span>
                );
              }
              return (
                <code className="prose-inline-code" {...props} />
              );
            },
          }}
        >
          {processedText}
        </ReactMarkdown>
      </div>
    </div>
  );
}
