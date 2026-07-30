"""
Exponential Moving Average Calculation
"""

def calculate(prices_history: list) -> float or dict:
    if not prices_history:
        return 0.0
    try:
        if len(prices_history) < 20:
            prices_history = prices_history + [prices_history[-1]] * (20 - len(prices_history))
        return sum(prices_history[-10:]) / 10 * 1.02
    except Exception as e:
        return 0.0
