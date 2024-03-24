import React from "react";
import type { SignalData, EonsState } from "../App";

const BIAS_COLOR = { BULLISH: "#818cf8", NEUTRAL: "#38bdf8", BEARISH: "#f59e0b" };
const STATE_COLOR: Record<EonsState, string> = {
  PEAK: "#a78bfa", ASCENDING: "#818cf8", AWAKENING: "#38bdf8", DECLINING: "#f59e0b", DORMANT: "#64748b",
};

interface Props { signals: SignalData[]; dominant: string; state: EonsState }

export default function RegimePanel({ signals, dominant, state }: Props) {
  const color = STATE_COLOR[state];
  return (
    <div style={{ background: "#0f172a", border: "1px solid #1e293b", borderRadius: "0.75rem", padding: "1.5rem" }}>
      <div style={{ fontSize: "0.75rem", color: "#94a3b8", letterSpacing: "0.05em", marginBottom: "0.75rem" }}>SIGNAL DETAIL</div>
      <div style={{ display: "flex", flexDirection: "column", gap: "0.7rem" }}>
        {signals.map(s => (
          <div key={s.name}>
            <div style={{ display: "flex", justifyContent: "space-between", marginBottom: "0.2rem" }}>
              <span style={{ fontSize: "0.75rem", color: s.name === dominant ? "#f9fafb" : "#94a3b8", fontWeight: s.name === dominant ? 600 : 400 }}>
                {s.name.replace(/_/g, " ")}
                {s.name === dominant && <span style={{ marginLeft: "0.3rem", fontSize: "0.6rem", color }}> ▲</span>}
              </span>
              <span style={{ fontSize: "0.75rem", color: BIAS_COLOR[s.bias], fontWeight: 600 }}>{s.score.toFixed(1)}</span>
            </div>
            <div style={{ height: 4, background: "#1e293b", borderRadius: 2 }}>
              <div style={{ width: `${s.score}%`, height: "100%", background: BIAS_COLOR[s.bias], borderRadius: 2 }} />
            </div>
          </div>
        ))}
      </div>
    </div>
  );
}