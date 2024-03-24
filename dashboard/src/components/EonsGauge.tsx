import React from "react";
import { RadialBarChart, RadialBar, PolarAngleAxis } from "recharts";
import type { EonsState } from "../App";

const STATE_COLOR: Record<EonsState, string> = {
  PEAK:      "#a78bfa",
  ASCENDING: "#818cf8",
  AWAKENING: "#38bdf8",
  DECLINING: "#f59e0b",
  DORMANT:   "#64748b",
};

const STATE_LABEL: Record<EonsState, string> = {
  PEAK:      "Peak momentum",
  ASCENDING: "Trend confirmed",
  AWAKENING: "Signal emerging",
  DECLINING: "Momentum fading",
  DORMANT:   "No directional signal",
};

interface Props { index: number; state: EonsState; confidence: number }

export default function EonsGauge({ index, state, confidence }: Props) {
  const color = STATE_COLOR[state];
  return (
    <div style={{ background: "#0f172a", border: `1px solid ${color}33`, borderRadius: "0.75rem", padding: "1.5rem", display: "flex", flexDirection: "column", alignItems: "center" }}>
      <div style={{ fontSize: "0.75rem", color: "#94a3b8", letterSpacing: "0.05em", marginBottom: "0.75rem" }}>EONS INDEX</div>
      <div style={{ position: "relative" }}>
        <RadialBarChart width={160} height={160} cx={80} cy={80} innerRadius={54} outerRadius={70} barSize={13} data={[{ value: index, fill: color }]} startAngle={90} endAngle={-270}>
          <PolarAngleAxis type="number" domain={[0, 100]} angleAxisId={0} tick={false} />
          <RadialBar background={{ fill: "#1e293b" }} dataKey="value" angleAxisId={0} />
        </RadialBarChart>
        <div style={{ position: "absolute", top: "50%", left: "50%", transform: "translate(-50%,-50%)", textAlign: "center" }}>
          <div style={{ fontSize: "1.6rem", fontWeight: 700, color }}>{index.toFixed(1)}</div>
          <div style={{ fontSize: "0.6rem", color: "#64748b" }}>/ 100</div>
        </div>
      </div>
      <div style={{ marginTop: "0.75rem", textAlign: "center" }}>
        <div style={{ fontSize: "0.9rem", fontWeight: 700, color }}>{state}</div>
        <div style={{ fontSize: "0.7rem", color: "#94a3b8", marginTop: "0.2rem" }}>{STATE_LABEL[state]}</div>
        <div style={{ fontSize: "0.7rem", color: "#475569", marginTop: "0.4rem" }}>bull confidence: {(confidence * 100).toFixed(0)}%</div>
      </div>
    </div>
  );
}