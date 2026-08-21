import { deleteDocument } from "../api";

export default function DocumentList({ documents, onChanged }) {
  async function handleDelete(id) {
    await deleteDocument(id);
    onChanged();
  }

  return (
    <div className="panel">
      <h2>Documents ({documents.length})</h2>
      {documents.length === 0 && <p style={{ color: "#888", fontSize: 14 }}>No documents uploaded yet.</p>}
      {documents.map((doc) => (
        <div className="doc-row" key={doc.id}>
          <span>{doc.filename} — {doc.num_chunks} chunks</span>
          <button className="secondary" onClick={() => handleDelete(doc.id)}>Delete</button>
        </div>
      ))}
    </div>
  );
}
