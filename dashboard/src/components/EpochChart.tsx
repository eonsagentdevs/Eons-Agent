import React from "react";
import { BarChart, Bar, XAxis, YAxis, Tooltip, ReferenceLine, Cell } from "recharts";
import type { SignalData } from "../App";

const BIAS_COLOR = { BULLISH: "#818cf8", NEUTRAL: "#38bdf8", BEARISH: "#f59e0b" };
const LABELS: Record<string, string> = {
  epoch_drift:            "Epoch Drift",
  momentum_decay:         "Momentum",
  regime_age:             "Regime Age",
  cross_epoch_divergence: "Divergence",
  temporal_pressure:      "Pressure",
};

export default function EpochChart({ signals }: { signals: SignalData[] }) {
  const data = signals.map(s => ({ name: LABELS[s.name] ?? s.name, score: s.score, bias: s.bias }));
  return (
    <div style={{ background: "#0f172a", border: "1px solid #1e293b", borderRadius: "0.75rem", padding: "1.5rem" }}>
      <div style={{ fontSize: "0.75rem", color: "#94a3b8", letterSpacing: "0.05em", marginBottom: "0.75rem" }}>EPOCH SIGNALS</div>
      <BarChart width={500} height={180} data={data} barSize={38}>
        <XAxis dataKey="name" tick={{ fill: "#94a3b8", fontSize: 11 }} axisLine={false} tickLine={false} />
        <YAxis domain={[0, 100]} tick={{ fill: "#475569", fontSize: 11 }} axisLine={false} tickLine={false} />
        <Tooltip contentStyle={{ background: "#1e293b", border: "none", borderRadius: "0.5rem", color: "#f9fafb" }} formatter={(v: number) => [`${v.toFixed(1)}`, "Score"]} />
        <ReferenceLine y={60} stroke="#818cf822" strokeDasharray="4 4" />
        <ReferenceLine y={40} stroke="#f59e0b22" strokeDasharray="4 4" />
        <Bar dataKey="score" radius={[4, 4, 0, 0]}>
          {data.map((d, i) => <Cell key={i} fill={BIAS_COLOR[d.bias]} fillOpacity={0.85} />)}
        </Bar>
      </BarChart>
      <div style={{ display: "flex", gap: "1.25rem", marginTop: "0.5rem" }}>
        {Object.entries(BIAS_COLOR).map(([b, c]) => (
          <span key={b} style={{ fontSize: "0.7rem", color: "#64748b", display: "flex", alignItems: "center", gap: "0.3rem" }}>
            <span style={{ width: 7, height: 7, borderRadius: "50%", background: c, display: "inline-block" }} />{b}
          </span>
        ))}
      </div>
    </div>
  );
}