# COS Signal Accuracy (Sinyal Doğruluğu) Improvement Design

## Overview
To dramatically improve signal accuracy and minimize false entries (whipsaws) in rule-based systems, we implement **Multi-Indicator Confluence Filters**. Instead of relying on a single indicator crossover, multiple market conditions must align before a trade is approved.

## Confluence Logic Matrix

### 1. Trend Filter (SuperTrend)
- **Concept:** Only take trades in the direction of the dominant trend.
- **Rule:**
  - **BUY:** SuperTrend direction must be `"UP"`.
  - **SELL:** SuperTrend direction must be `"DOWN"`.

### 2. Trend Strength Filter (ADX)
- **Concept:** Avoid trading in ranging or low-liquidity/flat markets.
- **Rule:** ADX must be `> 25.0`, indicating a strong trending environment.

### 3. Volatility Filter (ATR)
- **Concept:** Ensure there is enough market volatility to achieve take-profit levels.
- **Rule:** ATR must be greater than a minimum percentage threshold of the current price (e.g., `ATR > 0.01 * Current Price`).

### 4. Pullback Entry Confirmation (RSI & EMA/SMA)
- **Concept:** Enter on pullback in a strong trend, buying low and selling high.
- **Rules:**
  - **BUY (Bullish Pullback):** EMA > SMA AND SuperTrend is `"UP"` AND ADX > 25.0 AND RSI < 45 (pullback/oversold).
  - **SELL (Bearish Pullback):** EMA < SMA AND SuperTrend is `"DOWN"` AND ADX > 25.0 AND RSI > 55 (pullback/overbought).
