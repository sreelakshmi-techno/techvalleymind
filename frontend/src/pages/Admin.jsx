import React, { useEffect, useState } from "react";
import axios from "axios";

function Admin() {
  const [leads, setLeads] = useState([]);
  const [search, setSearch] = useState("");

  useEffect(() => {
    loadLeads();
  }, []);

  // LOAD DATA (SAFE)
  const loadLeads = async () => {
    try {
      const res = await axios.get(
        "http://localhost:8000/api/admin/leads"
      );

      const data = res.data?.data || [];

      const sorted = data.sort((a, b) => a.id - b.id);

      setLeads(sorted);
    } catch (error) {
      console.log("Error loading leads:", error);
      setLeads([]); // prevent crash
    }
  };

  // DELETE
  const deleteLead = async (id) => {
    if (!window.confirm("Delete this lead?")) return;

    try {
      await axios.delete(
        `http://localhost:8000/api/admin/lead/${id}`
      );
      loadLeads();
    } catch (error) {
      console.log("Delete error:", error);
    }
  };

  // FILTER
  const filteredLeads = leads.filter((item) =>
    (item.name + item.phone + item.course + item.mode)
      .toLowerCase()
      .includes(search.toLowerCase())
  );

  const online = leads.filter(l => l.mode === "Online").length;
  const offline = leads.filter(l => l.mode === "Offline").length;

  return (
    <div style={styles.page}>

      {/* HEADER */}
      <h1 style={styles.title}>Admin Dashboard</h1>

      {/* CARDS */}
      <div style={styles.cards}>
        <Card title="Total Leads" value={leads.length} />
        <Card title="Online" value={online} color="#16a34a" />
        <Card title="Offline" value={offline} color="#2563eb" />
      </div>

      {/* SEARCH */}
      <input
        placeholder="Search leads..."
        value={search}
        onChange={(e) => setSearch(e.target.value)}
        style={styles.search}
      />

      {/* TABLE */}
      <div style={styles.tableWrapper}>
        <table style={styles.table}>
          <thead>
            <tr style={styles.thead}>
              <th>Sl.No</th>
              <th>Name</th>
              <th>Phone</th>
              <th>Course</th>
              <th>Mode</th>
              <th>Action</th>
            </tr>
          </thead>

          <tbody>
            {filteredLeads.map((item, index) => (
              <tr key={item.id} style={styles.row}>
                <td>{index + 1}</td>
                <td>{item.name}</td>
                <td>{item.phone}</td>
                <td>{item.course}</td>

                <td>
                  <span
                    style={{
                      ...styles.badge,
                      background:
                        item.mode === "Online"
                          ? "#dcfce7"
                          : "#dbeafe",
                      color:
                        item.mode === "Online"
                          ? "#166534"
                          : "#1e40af"
                    }}
                  >
                    {item.mode}
                  </span>
                </td>

                <td>
                  <button
                    onClick={() => deleteLead(item.id)}
                    style={styles.deleteBtn}
                  >
                    Delete
                  </button>
                </td>
              </tr>
            ))}
          </tbody>
        </table>
      </div>

    </div>
  );
}

/* CARD */
function Card({ title, value, color = "#111" }) {
  return (
    <div style={styles.card}>
      <p style={styles.cardTitle}>{title}</p>
      <h2 style={{ ...styles.cardValue, color }}>{value}</h2>
    </div>
  );
}

/* STYLES */
const styles = {
  page: {
    padding: "30px",
    background: "#f5f7fb",
    minHeight: "100vh",
    fontFamily: "Segoe UI"
  },

  title: {
    fontSize: "28px",
    fontWeight: "600",
    marginBottom: "20px"
  },

  cards: {
    display: "flex",
    gap: "20px",
    marginBottom: "20px"
  },

  card: {
    flex: 1,
    background: "white",
    padding: "20px",
    borderRadius: "12px",
    boxShadow: "0 2px 10px rgba(0,0,0,0.05)"
  },

  cardTitle: {
    color: "#777"
  },

  cardValue: {
    fontSize: "24px",
    fontWeight: "bold"
  },

  search: {
    padding: "10px",
    width: "100%",
    borderRadius: "8px",
    border: "1px solid #ddd",
    marginBottom: "20px"
  },

  tableWrapper: {
    background: "white",
    borderRadius: "12px",
    overflow: "hidden",
    boxShadow: "0 2px 10px rgba(0,0,0,0.05)"
  },

  table: {
    width: "100%",
    borderCollapse: "collapse"
  },

  thead: {
    background: "#f1f5f9",
    textAlign: "left"
  },

  row: {
    borderBottom: "1px solid #eee"
  },

  badge: {
    padding: "4px 10px",
    borderRadius: "20px",
    fontSize: "12px"
  },

  deleteBtn: {
    padding: "6px 12px",
    background: "#ef4444",
    color: "white",
    border: "none",
    borderRadius: "6px",
    cursor: "pointer"
  }
};

export default Admin;