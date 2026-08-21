import { useState } from "react";
import { askQuestion } from "../api";

export default function Chat() {
  const [messages, setMessages] = useState([]);
  const [input, setInput] = useState("");
  const [busy, setBusy] = useState(false);
  const [error, setError] = useState(null);

  async function handleSend(e) {
    e.preventDefault();
    const question = input.trim();
    if (!question || busy) return;

    setMessages((m) => [...m, { role: "user", text: question }]);
    setInput("");
    setBusy(true);
    setError(null);

    try {
      const res = await askQuestion(question);
      setMessages((m) => [...m, { role: "bot", text: res.answer, sources: res.sources }]);
    } catch (err) {
      setError(err.message);
    } finally {
      setBusy(false);
    }
  }

  return (
    <div className="panel">
      <h2>Ask your documents</h2>
      <div className="chat-window">
        {messages.map((m, i) => (
          <div key={i} className={`msg ${m.role}`}>
            {m.text}
            {m.sources && m.sources.length > 0 && (
              <div className="sources">
                <details>
                  <summary>{m.sources.length} source chunk(s)</summary>
                  {m.sources.map((s, j) => (
                    <div key={j} style={{ marginTop: 6 }}>
                      <strong>{s.filename}</strong> (chunk {s.chunk_index}, score {s.score.toFixed(2)})
                      <div>{s.text.slice(0, 200)}…</div>
                    </div>
                  ))}
                </details>
              </div>
            )}
          </div>
        ))}
        {busy && <div className="msg bot">Thinking…</div>}
      </div>
      <form className="chat-input" onSubmit={handleSend}>
        <input
          value={input}
          onChange={(e) => setInput(e.target.value)}
          placeholder="Ask a question about your uploaded documents…"
        />
        <button type="submit" disabled={busy}>Send</button>
      </form>
      {error && <p className="error">{error}</p>}
    </div>
  );
}
