import { useEffect, useRef, useState } from "react";
import * as pdfjsLib from "pdfjs-dist";
import { pdfUrl } from "../api";

// Point pdf.js at its worker (served from node_modules via Vite)
pdfjsLib.GlobalWorkerOptions.workerSrc = new URL(
  "pdfjs-dist/build/pdf.worker.mjs",
  import.meta.url
).toString();

export default function PDFViewer({ blueprint, page = 1 }) {
  const canvasRef             = useRef(null);
  const [total, setTotal]     = useState(0);
  const [current, setCurrent] = useState(page);
  const [error, setError]     = useState("");

  useEffect(() => {
    if (!blueprint) return;
    setCurrent(1);
    setError("");
  }, [blueprint]);

  useEffect(() => {
    if (!blueprint) return;
    let cancelled = false;

    async function render() {
      try {
        const url     = pdfUrl(blueprint.filename);
        const doc     = await pdfjsLib.getDocument(url).promise;
        if (cancelled) return;
        setTotal(doc.numPages);

        const pageObj = await doc.getPage(current);
        if (cancelled) return;

        const viewport = pageObj.getViewport({ scale: 1.4 });
        const canvas   = canvasRef.current;
        if (!canvas) return;
        canvas.height  = viewport.height;
        canvas.width   = viewport.width;

        await pageObj.render({
          canvasContext: canvas.getContext("2d"),
          viewport,
        }).promise;
      } catch (err) {
        if (!cancelled) setError(`Failed to render PDF: ${err.message}`);
      }
    }

    render();
    return () => { cancelled = true; };
  }, [blueprint, current]);

  if (!blueprint) {
    return (
      <div style={styles.placeholder}>
        Select a blueprint to view it here
      </div>
    );
  }

  return (
    <div style={styles.wrapper}>
      <div style={styles.nav}>
        <button
          style={styles.navBtn}
          disabled={current <= 1}
          onClick={() => setCurrent((p) => Math.max(1, p - 1))}
        >
          ‹ Prev
        </button>
        <span style={styles.pageInfo}>
          Page {current} / {total || "…"}
        </span>
        <button
          style={styles.navBtn}
          disabled={current >= total}
          onClick={() => setCurrent((p) => Math.min(total, p + 1))}
        >
          Next ›
        </button>
      </div>

      {error && <p style={styles.error}>{error}</p>}

      <div style={styles.canvasWrapper}>
        <canvas ref={canvasRef} />
      </div>
    </div>
  );
}

const styles = {
  wrapper: {
    display:       "flex",
    flexDirection: "column",
    gap:           "10px",
  },
  placeholder: {
    padding:      "40px",
    textAlign:    "center",
    color:        "#6b7280",
    fontSize:     "14px",
    border:       "1px dashed #374151",
    borderRadius: "8px",
  },
  nav: {
    display:    "flex",
    alignItems: "center",
    gap:        "12px",
  },
  navBtn: {
    padding:      "4px 12px",
    borderRadius: "4px",
    border:       "1px solid #4b5563",
    background:   "#1f2937",
    color:        "#d1d5db",
    cursor:       "pointer",
    fontSize:     "13px",
  },
  pageInfo: {
    color:    "#9ca3af",
    fontSize: "13px",
  },
  canvasWrapper: {
    overflow:     "auto",
    border:       "1px solid #374151",
    borderRadius: "6px",
    background:   "#fff",
  },
  error: {
    color:    "#f87171",
    fontSize: "12px",
    margin:   0,
  },
};
