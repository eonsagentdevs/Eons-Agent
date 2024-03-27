import React, { useState } from "react";
import EonsGauge from "./components/EonsGauge";
import EpochChart from "./components/EpochChart";
import RegimePanel from "./components/RegimePanel";

export type EonsState = "DORMANT" | "AWAKENING" | "ASCENDING" | "PEAK" | "DECLINING";
export interface SignalData { name: string; score: number; bias: "BULLISH" | "NEUTRAL" | "BEARISH" }
export interface EonsResult {
  eons_index: number; state: EonsState;
  signals: SignalData[]; dominant_signal: string; bull_confidence: number;
}

const MOCK: EonsResult = {
  eons_index: 66.2,
  state: "ASCENDING",
  signals: [
    { name: "epoch_drift",            score: 72.0, bias: "BULLISH" },
    { name: "momentum_decay",         score: 65.0, bias: "BULLISH" },
    { name: "regime_age",             score: 80.0, bias: "BULLISH" },
    { name: "cross_epoch_divergence", score: 57.5, bias: "NEUTRAL" },
    { name: "temporal_pressure",      score: 58.0, bias: "NEUTRAL" },
  ],
  dominant_signal: "regime_age",
  bull_confidence: 0.6,
};

export default function App() {
  const [result] = useState<EonsResult>(MOCK);
  return (
    <div style={{ background: "#030712", minHeight: "100vh", color: "#f9fafb", fontFamily: "monospace", padding: "2rem" }}>
      <h1 style={{ fontSize: "1.75rem", fontWeight: 700, color: "#818cf8", margin: "0 0 0.25rem" }}>Eons Agent</h1>
      <p style={{ color: "#6b7280", margin: "0 0 1.5rem", fontSize: "0.875rem" }}>Multi-Epoch Momentum & Regime Detection Engine</p>
      <div style={{ display: "grid", gridTemplateColumns: "auto 1fr", gap: "1.5rem", maxWidth: "820px" }}>
        <EonsGauge index={result.eons_index} state={result.state} confidence={result.bull_confidence} />
        <RegimePanel signals={result.signals} dominant={result.dominant_signal} state={result.state} />
      </div>
      <div style={{ marginTop: "1.5rem", maxWidth: "820px" }}>
        <EpochChart signals={result.signals} />
      </div>
    </div>
  );
}