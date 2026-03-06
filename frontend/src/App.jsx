import { useState } from "react";
import BlueprintSelector from "./components/BlueprintSelector";
import PDFViewer from "./components/PDFViewer";

export default function App() {
  const [selected, setSelected] = useState(null);

  return (
    <div style={styles.app}>
      <header style={styles.header}>
        <h1 style={styles.title}>Blueprint Trainer</h1>
      </header>
      <div style={styles.body}>
        <aside style={styles.sidebar}>
          <BlueprintSelector selected={selected} onSelect={setSelected} />
        </aside>
        <main style={styles.main}>
          <PDFViewer blueprint={selected} />
        </main>
      </div>
    </div>
  );
}

const styles = {
  app: {
    minHeight:     "100vh",
    display:       "flex",
    flexDirection: "column",
  },
  header: {
    padding:      "16px 24px",
    borderBottom: "1px solid #1f2937",
    background:   "#111827",
  },
  title: {
    fontSize:   "18px",
    fontWeight: 700,
    color:      "#f9fafb",
  },
  body: {
    display: "flex",
    flex:    1,
  },
  sidebar: {
    width:       "300px",
    padding:     "20px",
    borderRight: "1px solid #1f2937",
    background:  "#111827",
    flexShrink:  0,
  },
  main: {
    flex:     1,
    padding:  "20px",
    overflow: "auto",
  },
};
