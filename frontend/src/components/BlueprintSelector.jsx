import { useEffect, useState } from "react";
import { fetchBlueprints } from "../api";
import ScanButton from "./ScanButton";

export default function BlueprintSelector({ selected, onSelect }) {
  const [blueprints, setBlueprints] = useState([]);
  const [loading, setLoading]       = useState(false);
  const [error, setError]           = useState("");

  async function load() {
    setLoading(true);
    setError("");
    try {
      const data = await fetchBlueprints();
      setBlueprints(data);
    } catch (err) {
      setError(err.message);
    } finally {
      setLoading(false);
    }
  }

  useEffect(() => { load(); }, []);

  return (
    <div style={styles.wrapper}>
      <div style={styles.row}>
        <label style={styles.label}>Blueprint</label>
        <ScanButton onScanComplete={load} />
      </div>

      {error && <p style={styles.error}>{error}</p>}

      <select
        value={selected?.id ?? ""}
        onChange={(e) => {
          const bp = blueprints.find((b) => b.id === Number(e.target.value));
          onSelect(bp ?? null);
        }}
        style={styles.select}
        disabled={loading}
      >
        <option value="">
          {loading ? "Loading…" : `— select a blueprint (${blueprints.length}) —`}
        </option>
        {blueprints.map((bp) => (
          <option key={bp.id} value={bp.id}>
            {bp.original_name}
          </option>
        ))}
      </select>
    </div>
  );
}

const styles = {
  wrapper: {
    display:       "flex",
    flexDirection: "column",
    gap:           "8px",
  },
  row: {
    display:    "flex",
    alignItems: "center",
    gap:        "12px",
    flexWrap:   "wrap",
  },
  label: {
    fontWeight: 600,
    color:      "#d1d5db",
    fontSize:   "14px",
  },
  select: {
    width:        "100%",
    padding:      "7px 10px",
    borderRadius: "6px",
    border:       "1px solid #374151",
    background:   "#111827",
    color:        "#f3f4f6",
    fontSize:     "14px",
  },
  error: {
    color:    "#f87171",
    fontSize: "12px",
    margin:   0,
  },
};
