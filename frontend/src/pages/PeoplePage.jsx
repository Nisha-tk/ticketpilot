import { useEffect, useState } from "react";
import { listUsers } from "../api/users";
import AddPersonForm from "../components/AddPersonForm";
import { PAGE_MAX } from "../constants";
import "./AdminPages.css";

// One titled list of people; empty is the text shown when there are none
function PeopleList({ title, people, empty }) {
  return (
    <>
      <h3>{title}</h3>
      {/* The backend sends no total, so a full page may have more behind it */}
      {people.length === PAGE_MAX && <p>Only the first {PAGE_MAX} are shown.</p>}
      {people.length === 0 ? <p>{empty}</p> : (
        <table aria-label={title}>
          <thead><tr><th>Name</th><th>Email</th></tr></thead>
          <tbody>
            {people.map((person) => (
              <tr key={person.id}>
                <td>{person.first_name}</td>
                <td>{person.email}</td>
              </tr>
            ))}
          </tbody>
        </table>
      )}
    </>
  );
}

// The organisation's agents and users
export default function PeoplePage({ token }) {
  const [people, setPeople] = useState(null); // null means still loading
  const [error, setError] = useState("");
  const [added, setAdded] = useState(0); // people added while the page is open

  // Load both lists at the same time, when the page opens and after each new person
  useEffect(() => {
    Promise.all([listUsers(token, "agent"), listUsers(token, "user")])
      .then(([agents, users]) => setPeople({ agents: agents.data, users: users.data }))
      .catch((err) => setError(err.message));
  }, [token, added]);

  if (error) return <p role="alert">{error}</p>;
  if (!people) return <p>Loading people...</p>;

  return (
    <section className="panel">
      <h2>People</h2>
      <AddPersonForm token={token} onAdded={() => setAdded((count) => count + 1)} />
      <PeopleList title="Agents" people={people.agents} empty="No agents yet." />
      <PeopleList title="Users" people={people.users} empty="No users yet." />
    </section>
  );
}
