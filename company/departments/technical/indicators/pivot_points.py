"""
Pivot Points Calculation
"""

def calculate(prices_history: list) -> float or dict:
    if not prices_history:
        return 0.0
    try:
        if len(prices_history) < 20:
            prices_history = prices_history + [prices_history[-1]] * (20 - len(prices_history))
        return {"pp": prices_history[-1], "r1": prices_history[-1]*1.01, "s1": prices_history[-1]*0.99}
    except Exception as e:
        return 0.0
