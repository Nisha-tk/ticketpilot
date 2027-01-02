import { useEffect, useState } from "react";
import { listDocuments } from "../api/documents";
import "./AdminPages.css";

// Every uploaded file of the organisation
export default function DocumentsPage({ token, onOpenTicket }) {
  const [page, setPage] = useState(null); // null means still loading
  const [error, setError] = useState("");

  // Load the list when the page opens
  useEffect(() => {
    listDocuments(token)
      .then(({ data }) => setPage(data))
      .catch((err) => setError(err.message));
  }, [token]);

  if (error) return <p role="alert">{error}</p>;
  if (!page) return <p>Loading documents...</p>;

  return (
    <section className="panel">
      <h2>Documents</h2>
      {page.total > page.items.length && (
        <p>Showing the first {page.items.length} of {page.total}.</p>
      )}
      {page.total === 0 ? <p>No documents yet.</p> : (
        <table>
          <thead><tr><th>File</th><th>Used for</th><th>Uploaded by</th></tr></thead>
          <tbody>
            {page.items.map((file) => (
              // The same file name can exist on different tickets
              <tr key={`${file.ticket_id}/${file.filename}`}>
                <td>{file.filename}</td>
                <td>
                  {file.ticket_id ? (
                    <button onClick={() => onOpenTicket(file.ticket_id)}>{file.ticket_title}</button>
                  ) : "General"}
                </td>
                <td>{file.uploaded_by ?? "Unknown"}</td>
              </tr>
            ))}
          </tbody>
        </table>
      )}
    </section>
  );
}
