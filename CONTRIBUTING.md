# Contributing to Eons Agent

## Setup

```bash
git clone https://github.com/eons-dev/EonsAgent
cd EonsAgent
PYTHONPATH=. pytest tests/ -v
```

## Signal Conventions

All signals live in `eons/signals/`. Each must:
- Accept `EpochSnapshot`, return `SignalResult`
- Score 0–100 (higher = more bullish/ascending momentum)
- Bias: `>= 60` → BULLISH, `<= 40` → BEARISH, else NEUTRAL
- Strength: `abs(score - 50) / 50`
- At least 10 tests covering boundaries

## Commit Style

```
feat(signals): add new_signal
fix(engine): correct weight renormalization
test(signals): add regime_age boundary cases
docs: update README timeframe table
```