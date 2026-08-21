import { useEffect, useState, useCallback } from "react";
import Upload from "./components/Upload";
import DocumentList from "./components/DocumentList";
import Chat from "./components/Chat";
import { listDocuments } from "./api";

export default function App() {
  const [documents, setDocuments] = useState([]);

  const refresh = useCallback(() => {
    listDocuments().then(setDocuments).catch(() => {});
  }, []);

  useEffect(() => {
    refresh();
  }, [refresh]);

  return (
    <div className="app">
      <h1>RAG Chat</h1>
      <p className="subtitle">FastAPI + React + Supabase (pgvector) + HuggingFace models</p>
      <Upload onUploaded={refresh} />
      <DocumentList documents={documents} onChanged={refresh} />
      <Chat />
    </div>
  );
}
