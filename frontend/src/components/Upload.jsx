import { useRef, useState } from "react";
import { uploadDocument } from "../api";

export default function Upload({ onUploaded }) {
  const inputRef = useRef();
  const [busy, setBusy] = useState(false);
  const [error, setError] = useState(null);

  async function handleFile(e) {
    const file = e.target.files[0];
    if (!file) return;
    setBusy(true);
    setError(null);
    try {
      await uploadDocument(file);
      onUploaded();
    } catch (err) {
      setError(err.message);
    } finally {
      setBusy(false);
      inputRef.current.value = "";
    }
  }

  return (
    <div className="panel">
      <h2>Upload a document</h2>
      <div className="upload-box">
        <p>.txt, .md, or .pdf — text is chunked and embedded automatically</p>
        <input
          ref={inputRef}
          type="file"
          accept=".txt,.md,.pdf"
          onChange={handleFile}
          disabled={busy}
        />
        {busy && <p>Uploading & embedding…</p>}
        {error && <p className="error">{error}</p>}
      </div>
    </div>
  );
}
