import sqlite3
import datetime
import math
from company.departments.base import BaseDepartment
from company.config.settings import settings

class LearningDepartment(BaseDepartment):
    def __init__(self):
        super().__init__("Learning_Dept")

    async def on_start(self):
        self.subscribe("Trade Closed", self.on_trade_closed)

    async def on_trade_closed(self, event):
        self.logger.info("Trade Closed event received. Analyzing trading performance...", log_type="learning")
        data = event.data
        strategy_name = data.get("strategy_name")
        timestamp = datetime.datetime.utcnow().isoformat()
        if not strategy_name:
            return

        conn = None
        deactivate = False
        win_rate = 0.0
        expectancy = 0.0

        try:
            conn = sqlite3.connect(settings.DATABASE_PATH, timeout=30.0)
            conn.execute("PRAGMA journal_mode=WAL;")
            cursor = conn.cursor()
            cursor.execute("""
                SELECT pnl, commission FROM trades
                WHERE strategy_name = ? AND status = 'CLOSED'
            """, (strategy_name,))
            rows = cursor.fetchall()
            if not rows:
                return
            total_trades = len(rows)
            winning_trades = 0
            total_gains = 0.0
            total_losses = 0.0
            pnls = []
            for pnl, comm in rows:
                net_pnl = pnl - (comm or 0)
                pnls.append(net_pnl)
                if net_pnl > 0:
                    winning_trades += 1
                    total_gains += net_pnl
                else:
                    total_losses += abs(net_pnl)
            win_rate = winning_trades / total_trades if total_trades > 0 else 0.0
            profit_factor = total_gains / total_losses if total_losses > 0 else (total_gains if total_gains > 0 else 1.0)
            avg_pnl = sum(pnls) / total_trades
            variance = sum((x - avg_pnl) ** 2 for x in pnls) / total_trades if total_trades > 1 else 0.0
            std_dev = math.sqrt(variance) if variance > 0 else 1.0
            sharpe = avg_pnl / std_dev if std_dev > 0 else 0.0
            downside_pnls = [x for x in pnls if x < 0]
            downside_variance = sum(x ** 2 for x in downside_pnls) / len(downside_pnls) if downside_pnls else 0.0
            downside_std_dev = math.sqrt(downside_variance) if downside_variance > 0 else 1.0
            sortino = avg_pnl / downside_std_dev if downside_std_dev > 0 else 0.0
            avg_win = total_gains / winning_trades if winning_trades > 0 else 0.0
            losing_trades = total_trades - winning_trades
            avg_loss = total_losses / losing_trades if losing_trades > 0 else 0.0
            expectancy = (win_rate * avg_win) - ((1 - win_rate) * avg_loss)
            cursor.execute("""
                INSERT INTO learning_stats (strategy_name, sharpe, sortino, expectancy, win_rate, timestamp)
                VALUES (?, ?, ?, ?, ?, ?)
            """, (strategy_name, sharpe, sortino, expectancy, win_rate, timestamp))

            if total_trades >= 5 and expectancy < -5.0:
                deactivate = True
                cursor.execute("UPDATE strategies SET is_active = 0 WHERE strategy_name = ?", (strategy_name,))
            else:
                new_priority = max(1.0, min(5.0, 1.0 + expectancy * 0.1))
                cursor.execute("UPDATE strategies SET priority = ?, win_rate = ? WHERE strategy_name = ?", (new_priority, win_rate, strategy_name))

            conn.commit()
        except Exception as e:
            self.logger.error(f"Error analyzing trade performance: {e}")
        finally:
            if conn:
                try:
                    conn.close()
                except Exception:
                    pass

        if win_rate > 0 or expectancy != 0:
            if deactivate:
                self.logger.warning(f"Strategy {strategy_name} has poor performance. DEACTIVATING.", log_type="learning")
            else:
                self.logger.info(f"Strategy {strategy_name} performance updated.", log_type="learning")

            await self.publish("Report Generated", {
                "strategy_name": strategy_name,
                "win_rate": win_rate,
                "expectancy": expectancy,
                "timestamp": timestamp
            })
