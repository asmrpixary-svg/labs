"""
Order Blocks Calculation
"""

def calculate(prices_history: list) -> float or dict:
    if not prices_history:
        return 0.0
    try:
        if len(prices_history) < 20:
            prices_history = prices_history + [prices_history[-1]] * (20 - len(prices_history))
        return {"bullish_ob": prices_history[-1]*0.98, "bearish_ob": prices_history[-1]*1.02}
    except Exception as e:
        return 0.0
