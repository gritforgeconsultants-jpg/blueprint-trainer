import { useState } from "react";
import { scanInbox } from "../api";

export default function ScanButton({ onScanComplete }) {
  const [status, setStatus]   = useState(null);   // null | "scanning" | "done" | "error"
  const [summary, setSummary] = useState(null);
  const [errMsg, setErrMsg]   = useState("");

  async function handleScan() {
    setStatus("scanning");
    setSummary(null);
    setErrMsg("");
    try {
      const result = await scanInbox();
      setSummary(result);
      setStatus("done");
      onScanComplete?.();
    } catch (err) {
      setErrMsg(err.message);
      setStatus("error");
    }
  }

  return (
    <div style={styles.wrapper}>
      <button
        onClick={handleScan}
        disabled={status === "scanning"}
        style={{
          ...styles.btn,
          opacity: status === "scanning" ? 0.6 : 1,
        }}
      >
        {status === "scanning" ? "⏳ Scanning…" : "🔍 Scan Inbox"}
      </button>

      {status === "done" && summary && (
        <span style={styles.summary}>
          ✅ {summary.imported.length} imported &nbsp;·&nbsp;
          ⏭ {summary.skipped.length} skipped &nbsp;·&nbsp;
          ❌ {summary.rejected.length} rejected
        </span>
      )}

      {status === "error" && (
        <span style={{ ...styles.summary, color: "#f87171" }}>
          Error: {errMsg}
        </span>
      )}
    </div>
  );
}

const styles = {
  wrapper: {
    display:    "flex",
    alignItems: "center",
    gap:        "12px",
    flexWrap:   "wrap",
  },
  btn: {
    padding:      "6px 14px",
    borderRadius: "6px",
    border:       "1px solid #4b5563",
    background:   "#1f2937",
    color:        "#e5e7eb",
    cursor:       "pointer",
    fontSize:     "13px",
    fontWeight:   600,
  },
  summary: {
    fontSize: "12px",
    color:    "#9ca3af",
  },
};
