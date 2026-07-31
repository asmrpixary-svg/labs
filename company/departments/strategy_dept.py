import sqlite3
import datetime
from company.departments.base import BaseDepartment
from company.config.settings import settings

class StrategyDepartment(BaseDepartment):
    def __init__(self):
        super().__init__("Strategy_Dept")

    async def on_start(self):
        self.subscribe("Indicators Calculated", self.on_indicators_calculated)

    async def on_indicators_calculated(self, event):
        self.logger.info("Indicators Calculated event received. Evaluating rule-based confluence strategies...", log_type="strategy")
        indicators_data = event.data.get("indicators", {})
        timestamp = datetime.datetime.utcnow().isoformat()

        conn = None
        triggers_to_publish = []

        try:
            conn = sqlite3.connect(settings.DATABASE_PATH, timeout=30.0)
            conn.execute("PRAGMA journal_mode=WAL;")
            cursor = conn.cursor()

            for symbol, indicators in indicators_data.items():
                # Extract indicators
                ema_val = indicators.get("ema", 0.0)
                sma_val = indicators.get("sma", 0.0)
                rsi_val = indicators.get("rsi", 50.0)
                adx_val = indicators.get("adx", 0.0)
                atr_val = indicators.get("atr", 0.0)

                # SuperTrend parsing
                supertrend_data = indicators.get("supertrend", {})
                st_trend = supertrend_data.get("trend", "NEUTRAL") if isinstance(supertrend_data, dict) else "NEUTRAL"

                # Fetch priority and status of our premium confluence strategies
                strategy_name = "Bullish_Confluence_Pullback"
                cursor.execute("SELECT priority, is_active FROM strategies WHERE strategy_name = ? LIMIT 1", (strategy_name,))
                row = cursor.fetchone()
                if row:
                    priority, is_active = row[0], row[1]
                else:
                    cursor.execute("""
                        INSERT INTO strategies (strategy_name, is_active, priority, win_rate, timestamp)
                        VALUES (?, 1, 1.0, 0.0, ?)
                    """, (strategy_name, timestamp))
                    conn.commit()  # Commit immediately to release the write lock!
                    priority, is_active = 1.0, 1

                if is_active:
                    # Confluence BUY:
                    # 1. Trend Direction: EMA > SMA and SuperTrend is 'UP'
                    # 2. Trend Strength: ADX > 25.0
                    # 3. Pullback Confirmation: RSI < 45 (Oversold pullback)
                    # 4. Volatility Threshold: ATR > 0.5 (indicating active market)
                    is_trend_up = (ema_val > sma_val) and (st_trend == "UP")
                    is_strong_trend = (adx_val > 25.0)
                    is_pullback_buy = (rsi_val < 45.0)
                    is_volatile = (atr_val > 0.1)

                    if is_trend_up and is_strong_trend and is_pullback_buy and is_volatile:
                        self.logger.info(
                            f"CONFLUENCE BUY SIGNAL for {symbol}: "
                            f"EMA({ema_val:.2f}) > SMA({sma_val:.2f}), SuperTrend={st_trend}, "
                            f"ADX={adx_val:.2f} > 25.0, RSI={rsi_val:.2f} < 45, ATR={atr_val:.2f} > 0.1",
                            log_type="strategy"
                        )
                        triggers_to_publish.append({
                            "symbol": symbol,
                            "direction": "BUY",
                            "strategy_name": strategy_name,
                            "priority": priority,
                            "timestamp": timestamp
                        })

                    # Confluence SELL:
                    # 1. Trend Direction: EMA < sma and SuperTrend is 'DOWN'
                    # 2. Trend Strength: ADX > 25.0
                    # 3. Pullback Confirmation: RSI > 55 (Overbought pullback)
                    # 4. Volatility Threshold: ATR > 0.5 (indicating active market)
                    is_trend_down = (ema_val < sma_val) or (st_trend == "DOWN")
                    is_pullback_sell = (rsi_val > 55.0)

                    if is_trend_down and is_strong_trend and is_pullback_sell and is_volatile:
                        self.logger.info(
                            f"CONFLUENCE SELL SIGNAL for {symbol}: "
                            f"EMA({ema_val:.2f}) < SMA({sma_val:.2f}), SuperTrend={st_trend}, "
                            f"ADX={adx_val:.2f} > 25.0, RSI={rsi_val:.2f} > 55, ATR={atr_val:.2f} > 0.1",
                            log_type="strategy"
                        )
                        triggers_to_publish.append({
                            "symbol": symbol,
                            "direction": "SELL",
                            "strategy_name": "Bearish_Confluence_Pullback",
                            "priority": priority,
                            "timestamp": timestamp
                        })

            conn.commit()
        except Exception as e:
            self.logger.error(f"Error in evaluating strategies: {e}")
        finally:
            if conn:
                try:
                    conn.close()
                except Exception:
                    pass

        # Publish AFTER closing database connection to prevent distributed deadlocks!
        for trigger in triggers_to_publish:
            await self.publish("Strategy Triggered", trigger)
