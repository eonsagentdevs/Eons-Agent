<div align="center">

<img src="https://capsule-render.vercel.app/api?type=waving&color=0:030712,100:4f46e5&height=200&section=header&text=Eons%20Agent&fontSize=52&fontColor=f9fafb&fontAlignY=38&desc=Multi-Epoch%20Momentum%20%26%20Regime%20Detection%20Engine&descAlignY=58&descSize=17" width="100%"/>

### `$EONS : 39h3xPPVAj9sSJYQY9fPBfC613kcjG1ESLm7uL6vpump`

[![Tests](https://github.com/eons-dev/EonsAgent/actions/workflows/test.yml/badge.svg)](https://github.com/eons-dev/EonsAgent/actions)
[![Python](https://img.shields.io/badge/Python-3.10%2B-4f46e5?style=flat-square&logo=python&logoColor=white)](https://www.python.org)
[![TypeScript](https://img.shields.io/badge/TypeScript-5.x-3178c6?style=flat-square&logo=typescript&logoColor=white)](https://www.typescriptlang.org)
[![License: MIT](https://img.shields.io/badge/License-MIT-374151?style=flat-square)](LICENSE)

</div>

---

Most momentum tools measure one timeframe. Eons Agent measures five layers simultaneously — how price has drifted across epochs (1h, 4h, 24h, 7d), whether recent momentum is accelerating or fading, how old the current regime is, how the short-term compares to the long-term, and what the current buying pressure looks like weighted by volume.

The output is a number, the **eons index**, and one of five states: Dormant, Awakening, Ascending, Peak, Declining.

---

ほとんどのモメンタムツールは1つの時間軸しか見ない。Eons Agentは5つの層を同時に計測する：複数エポックの価格ドリフト（1h/4h/24h/7d）、モメンタムの加速または減衰、現在のレジームの成熟度、短期と長期の乖離、出来高加重の買い圧力。

出力は数値（**Eons インデックス**）と5つの状態: Dormant / Awakening / Ascending / Peak / Declining。

---

## Signals

### 1. Epoch Drift (weight: 0.30)
```
timeframe weights: 1h(0.40), 4h(0.30), 24h(0.20), 7d(0.10)

per timeframe:
  contribution = clamp(50 + pct_change × 2.5, 0, 100)

score = Σ contribution × timeframe_weight
```
Measures trend persistence across four time horizons. Recency-weighted: 1h matters most.

4つの時間軸でトレンドの持続性を計測。直近の動きほど高いウェイトが付く。

---

### 2. Momentum Decay (weight: 0.25)
```
short_ret = (price_now - price_1h) / price_1h
long_ret  = (price_now - price_24h) / price_24h
ratio = short_ret / (|long_ret| + ε)

ratio ≥ 1.5  → score 85  (accelerating)
ratio 0–1.5  → score 40–85
reversal     → directional penalty applied
```
Detects whether short-term momentum is building or fading relative to the 24h trend.

短期モメンタムが24時間トレンドに対して加速しているか減衰しているかを検出。

---

### 3. Regime Age (weight: 0.20)
```
regime_age_hours → score:
  0–6h    → 40–50  (too fresh, uncertain)
  6–24h   → 50–80  (trend confirming)
  24–48h  → 80     (peak confidence window)
  48–72h  → 60–80  (aging, watch for reversal)
  72–120h → 30–60  (overdue for change)
  >120h   → 10–30  (high reversal risk)
```
How long the current price regime has been active. Regimes that have lasted 24–48h are most reliable; very old regimes are statistically overdue for a flip.

現在の価格レジームの経過時間。24〜48時間が最も信頼性が高く、古すぎるレジームは反転リスクが上昇。

---

### 4. Cross Epoch Divergence (weight: 0.15)
```
divergence = short_ret_1h_pct - long_ret_7d_pct

≥ +20%  → 85  (strong short-term breakout)
0–+20%  → 50–85
-10–0%  → 35–50
< -10%  → 10–35  (significant pullback signal)
```
Compares 1h return to 7d return. Positive divergence = short-term outperforming the macro trend.

1時間と7日間のリターンの乖離。正の乖離は短期の強さを、負の乖離は押し目を示す。

---

### 5. Temporal Pressure (weight: 0.10)
```
net_ratio = (buy - sell) / (buy + sell)
pressure_score = (net_ratio + 1) / 2 × 70
volume_score   = min(volume_1h / $500k, 1.0) × 30
score = pressure_score + volume_score
```
Recency-weighted buy/sell pressure, amplified by volume context. High buy pressure + high volume = confirmed signal.

出来高で重み付けされた買い売り圧力。高出来高での買い優勢は最も信頼性の高いシグナル。

---

## State Classification

```
State      Index    Interpretation
────────────────────────────────────────────────
PEAK       80-100   All epochs aligned, momentum accelerating
ASCENDING  60-79    Trend confirmed across multiple timeframes
AWAKENING  40-59    Early signal, regime forming
DECLINING  20-39    Momentum fading, regime aging
DORMANT    0-19     No directional signal, mixed or flat epochs
```

---

## Quick Start

```python
from eons import EonsEngine, EpochSnapshot

engine = EonsEngine()

snap = EpochSnapshot(
    timestamp=1700000000.0,
    price_1h=97.0,
    price_4h=93.0,
    price_24h=85.0,
    price_7d=70.0,
    price_now=100.0,
    volume_1h=400_000.0,
    volume_24h=6_000_000.0,
    regime_age_hours=28.0,
    buy_pressure_1h=0.68,
    sell_pressure_1h=0.32,
)

result = engine.analyze(snap)
print(result.eons_index)  # e.g. 71.4
print(result.state)       # e.g. ASCENDING
```

---

## Installation

```bash
git clone https://github.com/eons-dev/EonsAgent
cd EonsAgent
pip install -e .
```

## Testing

```bash
PYTHONPATH=. pytest tests/ -v
```

134 tests across 8 files.

---

## Architecture

```
EpochSnapshot
      ↓
EonsEngine
  ├── EpochDriftSignal           (0.30)
  ├── MomentumDecaySignal        (0.25)
  ├── RegimeAgeSignal            (0.20)
  ├── CrossEpochDivergenceSignal (0.15)
  └── TemporalPressureSignal     (0.10)
      ↓
EonsAnalysis
  • eons_index (0-100)
  • state (EonsState)
  • signals (list[SignalResult])
  • dominant_signal
  • bull_confidence
```

---

## Docker

```bash
docker build -t eons-agent .
docker run --rm eons-agent
```

<img src="https://capsule-render.vercel.app/api?type=waving&color=0:4f46e5,100:030712&height=100&section=footer" width="100%"/>