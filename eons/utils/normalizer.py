def clamp(value: float, lo: float, hi: float) -> float:
    return max(lo, min(hi, value))


def weighted_average(scores: dict[str, float], weights: dict[str, float]) -> float:
    available = {k: v for k, v in scores.items() if k in weights}
    if not available:
        return 50.0
    total_w = sum(weights[k] for k in available)
    return sum(v * weights[k] for k, v in available.items()) / total_w


def signal_alignment(scores: list[float], threshold: float = 60.0) -> float:
    if not scores:
        return 0.0
    return sum(1 for s in scores if s >= threshold) / len(scores)


def epoch_return(price_now: float, price_past: float) -> float:
    """Percentage return from past to now. Returns 0.0 if past is zero."""
    if price_past <= 0:
        return 0.0
    return (price_now - price_past) / price_past * 100.0


def momentum_ratio(short_ret: float, long_ret: float, eps: float = 1e-6) -> float:
    """Ratio of short-term to long-term return magnitude."""
    return short_ret / (abs(long_ret) + eps)
