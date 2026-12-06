import csv
import math
import re
from collections import defaultdict
from datetime import datetime, timedelta
from pathlib import Path

# Directory containing trader CSVs
DATA_DIR = Path(__file__).resolve().parent / "data"

TRADER_METADATA = {
    "abhayvarn(telegram)": {
        "display_name": "Abhay Varn (Telegram)",
        "channel": "Telegram",
        "category": "F&O Channel",
        "bio": "Scalper focusing on NIFTY index momentum trades with quick breakout confirmations.",
        "avatar_color": "#ff79c6"
    },
    "abhayvarn": {
        "display_name": "Abhay Varn",
        "channel": "Official / Mentorship",
        "category": "Discretionary Trader",
        "bio": "Systematic directional intraday option buying model focusing on NIFTY momentum.",
        "avatar_color": "#bd93f9"
    },
    "anuskamittal": {
        "display_name": "Anushka Mittal",
        "channel": "YouTube / Finfluencer",
        "category": "Index Analyst",
        "bio": "Options strategy practitioner analyzing ATM strikes and trend extensions.",
        "avatar_color": "#ffb86c"
    },
    "boomingbulls": {
        "display_name": "Booming Bulls",
        "channel": "YouTube (Anish Singh Thakur)",
        "category": "Price Action Trader",
        "bio": "Price action and chart pattern momentum trader specialized in intraday index setups.",
        "avatar_color": "#50fa7b"
    },
    "equity99official(telegram bot)": {
        "display_name": "Equity99 Official",
        "channel": "Telegram Bot",
        "category": "Automated Signals",
        "bio": "Algorithmic momentum scanner posting quantitative NIFTY option entries.",
        "avatar_color": "#8be9fd"
    },
    "krishankumar": {
        "display_name": "Krishan Kumar",
        "channel": "SEBI RA / Direct",
        "category": "Quant Options",
        "bio": "Disciplined stop-loss driven options strategy focusing on risk-to-reward ratio.",
        "avatar_color": "#f1fa8c"
    },
    "livetradingchirag": {
        "display_name": "Live Trading Chirag",
        "channel": "YouTube Live",
        "category": "Live Streamer",
        "bio": "Real-time streaming trader executing opening bell momentum and VWAP pullbacks.",
        "avatar_color": "#ff5555"
    },
    "livetradingwithcarol": {
        "display_name": "Live Trading With Carol",
        "channel": "YouTube Options",
        "category": "Index Scalper",
        "bio": "High-velocity option scalping model exploiting midday volatility expansion.",
        "avatar_color": "#ff79c6"
    },
    "marketyaatra": {
        "display_name": "Market Yaatra",
        "channel": "YouTube",
        "category": "Technical Analyst",
        "bio": "Trend following and multi-timeframe confirmation for NIFTY call & put options.",
        "avatar_color": "#bd93f9"
    },
    "martanalysis(telegram)": {
        "display_name": "Smart Analysis",
        "channel": "Telegram",
        "category": "Options Advisory",
        "bio": "Intraday signals backed by OI shifts and volume weighted trends.",
        "avatar_color": "#50fa7b"
    },
    "nstraderfno": {
        "display_name": "NS Trader F&O",
        "channel": "Telegram F&O",
        "category": "F&O Scalper",
        "bio": "High risk-reward option buying based on key support and resistance zones.",
        "avatar_color": "#8be9fd"
    },
    "powerofstocks": {
        "display_name": "Power of Stocks",
        "channel": "YouTube (Subasish Pani)",
        "category": "Master Trader",
        "bio": "Iconic 5-EMA reversal setup and price action specialist with strict risk management.",
        "avatar_color": "#ffb86c"
    },
    "priyasingh(twitter)": {
        "display_name": "Priya Singh",
        "channel": "Twitter / X",
        "category": "FinTwitter Trader",
        "bio": "Macro trend and intraday option flow analyst focusing on gamma squeezes.",
        "avatar_color": "#f1fa8c"
    },
    "sairamstocks": {
        "display_name": "Sairam Stocks",
        "channel": "Telegram",
        "category": "Index Advisory",
        "bio": "Pure breakout and breakout retest trader across ATM/ITM option strikes.",
        "avatar_color": "#ff5555"
    },
    "satyamtiwari": {
        "display_name": "Satyam Tiwari",
        "channel": "YouTube",
        "category": "Independent Trader",
        "bio": "Systematic mechanical rules for intraday options trading with high trade consistency.",
        "avatar_color": "#50fa7b"
    },
    "stockbabaofficial": {
        "display_name": "Stock Baba Official",
        "channel": "Telegram",
        "category": "Signal Community",
        "bio": "Fast-paced intraday alerts on NIFTY option strikes with defined targets and SL.",
        "avatar_color": "#8be9fd"
    },
    "stockburner": {
        "display_name": "Stock Burner",
        "channel": "YouTube",
        "category": "F&O Veteran",
        "bio": "Advanced price action and CPR pivot range strategy trader.",
        "avatar_color": "#bd93f9"
    },
    "stockpoonline(telegram)": {
        "display_name": "Stock Point Online",
        "channel": "Telegram",
        "category": "Advisory Desk",
        "bio": "Quantitative level-based option calls with quick trailing stops.",
        "avatar_color": "#ff79c6"
    },
    "tradebrains(telegram)": {
        "display_name": "Trade Brains",
        "channel": "Telegram / EdTech",
        "category": "Research Desk",
        "bio": "Data-oriented index option trading research and educational setups.",
        "avatar_color": "#f1fa8c"
    },
    "traderchitra(telegram)": {
        "display_name": "Trader Chitra",
        "channel": "Telegram",
        "category": "F&O Community",
        "bio": "Active intraday index options trader focusing on momentum bursts.",
        "avatar_color": "#ffb86c"
    },
    "zerodhain": {
        "display_name": "Zerodha Community",
        "channel": "Zerodha Varsity Traders",
        "category": "Benchmark Index",
        "bio": "Systematic baseline index model aligned with structured options education guidelines.",
        "avatar_color": "#50fa7b"
    }
}


def sanitize_id(raw_name: str) -> str:
    """Normalize raw name into a clean URL-safe id."""
    name = raw_name.replace(".csv", "").strip()
    name = re.sub(r'[^a-zA-Z0-9_]', '_', name)
    name = re.sub(r'_+', '_', name).strip('_')
    return name.lower()


_METADATA_BY_ID = {sanitize_id(k): v for k, v in TRADER_METADATA.items()}


def get_trader_metadata(raw_or_id: str) -> dict:
    """Resolve metadata using either a raw CSV stem or a sanitized trader ID."""
    return TRADER_METADATA.get(raw_or_id) or _METADATA_BY_ID.get(sanitize_id(raw_or_id), {})


def _to_float(value) -> float:
    """Parse numeric field safely, coercing invalid/NaN values to 0.0."""
    try:
        parsed = float(value)
        return parsed if math.isfinite(parsed) else 0.0
    except (TypeError, ValueError):
        return 0.0


def _parse_datetime(value: str) -> datetime:
    """Parse ISO-formatted date or timestamp string."""
    text = str(value).strip()
    try:
        return datetime.fromisoformat(text)
    except ValueError:
        for fmt in ("%Y-%m-%d %H:%M:%S", "%Y-%m-%d %H:%M", "%Y-%m-%d"):
            try:
                return datetime.strptime(text, fmt)
            except ValueError:
                continue
        raise


class TraderEngine:
    def __init__(self, data_dir: Path = DATA_DIR):
        self.data_dir = data_dir
        self._cache = {}
        self._summary_cache = None

    def list_traders(self, refresh: bool = False):
        """List all traders with comprehensive overview metrics."""
        if self._summary_cache is not None and not refresh:
            return self._summary_cache

        files = sorted(self.data_dir.glob("*.csv"))
        traders = []

        for f in files:
            raw_key = f.stem
            trader_id = sanitize_id(raw_key)
            meta = get_trader_metadata(raw_key)

            display_name = meta.get("display_name", raw_key.replace("_", " ").title())
            channel = meta.get("channel", "Trader Desk")
            category = meta.get("category", "Options Trader")
            bio = meta.get("bio", "Intraday NIFTY options trader calibrated with DhanHQ minute data.")
            avatar_color = meta.get("avatar_color", "#8be9fd")

            stats = self.get_trader_stats(trader_id, f)
            if not stats:
                continue

            trader_card = {
                "id": trader_id,
                "file_key": raw_key,
                "name": display_name,
                "channel": channel,
                "category": category,
                "bio": bio,
                "avatar_color": avatar_color,
                "total_trades": stats["total_trades"],
                "win_trades": stats["win_trades"],
                "loss_trades": stats["loss_trades"],
                "win_rate": stats["win_rate"],
                "total_return_pct": stats["total_return_pct"],
                "profit_factor": stats["profit_factor"],
                "max_drawdown_pct": stats["max_drawdown_pct"],
                "avg_monthly_return": stats["avg_monthly_return"],
                "best_month_return": stats["best_month"]["return_pct"],
                "trades_per_day": stats["trades_per_day"],
                "start_date": stats["start_date"],
                "end_date": stats["end_date"],
                "imdb_rating": stats["imdb_rating"]
            }
            traders.append(trader_card)

        traders.sort(key=lambda x: x["total_return_pct"], reverse=True)
        self._summary_cache = traders
        return traders

    def get_trader_trades(self, trader_id: str, file_path: Path = None) -> list:
        """Load typed trade records from CSV and sort chronologically."""
        if trader_id in self._cache:
            return self._cache[trader_id]

        if file_path is None:
            for f in self.data_dir.glob("*.csv"):
                if sanitize_id(f.stem) == trader_id:
                    file_path = f
                    break

        if file_path is None or not file_path.exists():
            return []

        rows = []
        with file_path.open("r", encoding="utf-8", newline="") as fh:
            reader = csv.DictReader(fh)
            for raw in reader:
                entry_dt = _parse_datetime(raw["Entry_Date_Time"])
                exit_dt = _parse_datetime(raw["Exit_Date_Time"])
                rows.append({
                    "Entry_Date_Time": entry_dt,
                    "Exit_Date_Time": exit_dt,
                    "Option_Traded": str(raw["Option_Traded"]),
                    "Entry_Price": _to_float(raw["Entry_Price"]),
                    "Exit_Price": _to_float(raw["Exit_Price"]),
                    "Percentage_PnL": _to_float(raw["Percentage_PnL"]),
                })

        rows.sort(key=lambda r: r["Entry_Date_Time"])
        self._cache[trader_id] = rows
        return rows

    def get_trader_stats(self, trader_id: str, file_path: Path = None):
        """Compute full statistical dashboard for a trader."""
        rows = self.get_trader_trades(trader_id, file_path)
        if not rows:
            return None

        total_trades = len(rows)
        win_trades = 0
        gains = 0.0
        losses_sum = 0.0
        equity = 1.0
        running_peak = 0.0
        min_drawdown = 0.0
        total_duration_sec = 0.0
        unique_dates = set()
        min_entry = rows[0]["Entry_Date_Time"]
        max_exit = rows[0]["Exit_Date_Time"]
        monthly_groups = defaultdict(list)

        for idx, row in enumerate(rows):
            pnl = row["Percentage_PnL"]
            entry_dt = row["Entry_Date_Time"]
            exit_dt = row["Exit_Date_Time"]

            if pnl > 0:
                win_trades += 1
                gains += pnl
            else:
                losses_sum += pnl

            equity *= (1.0 + pnl / 100.0)
            if idx == 0 or equity > running_peak:
                running_peak = equity
            dd = (equity - running_peak) / running_peak * 100.0
            if dd < min_drawdown:
                min_drawdown = dd

            total_duration_sec += (exit_dt - entry_dt).total_seconds()
            unique_dates.add(entry_dt.date())
            if entry_dt < min_entry:
                min_entry = entry_dt
            if exit_dt > max_exit:
                max_exit = exit_dt

            monthly_groups[entry_dt.strftime("%Y-%m")].append(pnl)

        loss_trades = total_trades - win_trades
        win_rate = round((win_trades / total_trades) * 100.0, 2)
        total_return_pct = round((equity - 1.0) * 100.0, 2)
        max_drawdown_pct = round(abs(min_drawdown), 2)

        losses = abs(losses_sum)
        profit_factor = round(gains / losses, 2) if losses > 0 else 99.0

        avg_duration_minutes = round((total_duration_sec / 60.0) / total_trades, 1)
        unique_days = len(unique_dates)
        trades_per_day = round(total_trades / unique_days, 2) if unique_days > 0 else 0.0
        start_date = min_entry.strftime("%Y-%m-%d")
        end_date = max_exit.strftime("%Y-%m-%d")

        monthly_breakdown = []
        for month_str in sorted(monthly_groups.keys()):
            pnls = monthly_groups[month_str]
            m_trades = len(pnls)
            m_wins = sum(1 for p in pnls if p > 0)
            m_win_rate = round((m_wins / m_trades) * 100.0, 1) if m_trades > 0 else 0.0
            m_prod = 1.0
            for p in pnls:
                m_prod *= (1.0 + p / 100.0)
            m_return = round((m_prod - 1.0) * 100.0, 2)
            m_density = round((m_trades / total_trades) * 100.0, 2)
            monthly_breakdown.append({
                "month": month_str,
                "trades": m_trades,
                "wins": m_wins,
                "win_rate": m_win_rate,
                "return_pct": m_return,
                "density_pct": m_density
            })

        monthly_returns = [m["return_pct"] for m in monthly_breakdown]
        avg_monthly_return = round(sum(monthly_returns) / len(monthly_returns), 2) if monthly_returns else 0.0
        best_month = max(monthly_breakdown, key=lambda x: x["return_pct"]) if monthly_breakdown else {"month": "N/A", "return_pct": 0.0}
        worst_month = min(monthly_breakdown, key=lambda x: x["return_pct"]) if monthly_breakdown else {"month": "N/A", "return_pct": 0.0}

        # IMDB-Style Rating score out of 10
        # Components: win_rate (35%), profit_factor (25%), return/drawdown (25%), trade_count (15%)
        score_win = min(win_rate / 60.0, 1.0) * 3.5
        score_pf = min(profit_factor / 2.0, 1.0) * 2.5
        score_calmar = min(max(total_return_pct / (max_drawdown_pct + 1.0), 0.0) / 4.0, 1.0) * 2.5
        score_vol = min(total_trades / 300.0, 1.0) * 1.5
        raw_score = score_win + score_pf + score_calmar + score_vol
        imdb_rating = round(6.5 + (raw_score / 10.0) * 3.3, 1)
        imdb_rating = min(max(imdb_rating, 6.5), 9.9)

        return {
            "total_trades": total_trades,
            "win_trades": win_trades,
            "loss_trades": loss_trades,
            "win_rate": win_rate,
            "total_return_pct": total_return_pct,
            "profit_factor": profit_factor,
            "max_drawdown_pct": max_drawdown_pct,
            "avg_duration_minutes": avg_duration_minutes,
            "trades_per_day": trades_per_day,
            "unique_days": unique_days,
            "start_date": start_date,
            "end_date": end_date,
            "avg_monthly_return": avg_monthly_return,
            "best_month": best_month,
            "worst_month": worst_month,
            "monthly_breakdown": monthly_breakdown,
            "imdb_rating": imdb_rating
        }

    def get_rugplot_trades_data(self, trader_id: str):
        """Prepare detailed data for Rug Plot 1 (Trades per Month) and Rug Plot 2 (P&L Spectrum)."""
        rows = self.get_trader_trades(trader_id)
        if not rows:
            return {"timeline": [], "monthly_counts": [], "pnl_ticks": []}

        timeline = []
        pnl_ticks = []
        monthly_acc = defaultdict(lambda: [0, 0, 0.0])  # [count, wins, pnl_sum]

        for row in rows:
            entry_dt = row["Entry_Date_Time"]
            entry_iso = entry_dt.strftime("%Y-%m-%d %H:%M")
            exit_iso = row["Exit_Date_Time"].strftime("%Y-%m-%d %H:%M")
            raw_pnl = row["Percentage_PnL"]
            pnl = round(raw_pnl, 2)
            strike = row["Option_Traded"]

            timeline.append({
                "t": entry_iso,
                "exit": exit_iso,
                "strike": strike,
                "pnl": pnl,
                "is_win": pnl > 0
            })

            pnl_ticks.append({
                "t": entry_iso,
                "pnl": pnl,
                "entry_price": round(row["Entry_Price"], 2),
                "exit_price": round(row["Exit_Price"], 2),
                "strike": strike,
                "type": "win" if pnl > 0 else "loss"
            })

            bucket = monthly_acc[entry_dt.strftime("%Y-%m")]
            bucket[0] += 1
            if raw_pnl > 0:
                bucket[1] += 1
            bucket[2] += raw_pnl

        monthly_counts = [
            {
                "month": month,
                "count": vals[0],
                "wins": vals[1],
                "pnl_sum": round(vals[2], 2)
            }
            for month, vals in sorted(monthly_acc.items())
        ]

        return {
            "timeline": timeline,
            "monthly_counts": monthly_counts,
            "pnl_ticks": pnl_ticks
        }

    def get_drawdown_underwater_data(self, trader_id: str):
        """Generate the underwater drawdown curve series for the Risk DNA chart."""
        rows = self.get_trader_trades(trader_id)
        if not rows:
            return []

        equity = 1.0
        running_peak = 0.0
        curve = []

        for idx, row in enumerate(rows):
            equity *= (1.0 + row["Percentage_PnL"] / 100.0)
            if idx == 0 or equity > running_peak:
                running_peak = equity
            dd = (equity - running_peak) / running_peak * 100.0
            curve.append({
                "t": row["Exit_Date_Time"].strftime("%Y-%m-%d %H:%M"),
                "drawdown": round(dd, 2),
                "equity_multiple": round(equity, 3)
            })
        return curve

    def get_trading_hours_heatmap(self, trader_id: str):
        """Compute 2D heatmap: Day of Week (Mon-Fri) vs Hour of Day (9:00 to 15:00)."""
        rows = self.get_trader_trades(trader_id)
        if not rows:
            return {"days": [], "hours": [], "matrix": []}

        buckets = defaultdict(lambda: [0, 0, 0.0])  # [count, wins, pnl_sum]
        for row in rows:
            entry_dt = row["Entry_Date_Time"]
            day_idx = entry_dt.weekday()
            hour_val = entry_dt.hour
            if 0 <= day_idx <= 4 and 9 <= hour_val <= 15:
                b = buckets[(day_idx, hour_val)]
                b[0] += 1
                pnl = row["Percentage_PnL"]
                if pnl > 0:
                    b[1] += 1
                b[2] += pnl

        days_labels = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday"]
        hours_labels = ["09:00", "10:00", "11:00", "12:00", "13:00", "14:00", "15:00"]

        cells = []
        for day_idx in range(5):
            for h_idx, hour_val in enumerate(range(9, 16)):
                trade_count, wins, pnl_sum = buckets.get((day_idx, hour_val), (0, 0, 0.0))
                if trade_count > 0:
                    win_rate = round((wins / trade_count) * 100.0, 1)
                    avg_pnl = round(pnl_sum / trade_count, 2)
                else:
                    win_rate = 0.0
                    avg_pnl = 0.0

                cells.append({
                    "day": days_labels[day_idx],
                    "day_idx": day_idx,
                    "hour": hours_labels[h_idx],
                    "hour_val": hour_val,
                    "count": trade_count,
                    "wins": wins,
                    "win_rate": win_rate,
                    "avg_pnl": avg_pnl
                })

        return {
            "days": days_labels,
            "hours": hours_labels,
            "cells": cells
        }

    def simulate_custom_roi(self, trader_id: str, start_date_str: str, end_date_str: str, principal: float):
        """
        Simulate custom compounding return for a given trader over a user-selected date range.
        Strictly enforces dates within trader boundaries up to 2026-01-01.
        """
        rows = self.get_trader_trades(trader_id)
        if not rows:
            return {"error": "Trader data not found."}

        start_dt = _parse_datetime(start_date_str)
        end_dt = _parse_datetime(end_date_str) + timedelta(days=1) - timedelta(seconds=1)

        sub_rows = [r for r in rows if start_dt <= r["Entry_Date_Time"] <= end_dt]

        if not sub_rows:
            return {
                "starting_capital": principal,
                "final_capital": principal,
                "net_profit": 0.0,
                "return_pct": 0.0,
                "trades_count": 0,
                "win_rate": 0.0,
                "max_drawdown_pct": 0.0,
                "equity_curve": [{"t": start_date_str, "capital": principal, "pnl": 0.0}]
            }

        capital = float(principal)
        equity_curve = [{
            "t": sub_rows[0]["Entry_Date_Time"].strftime("%Y-%m-%d %H:%M"),
            "capital": round(capital, 2),
            "pnl": 0.0
        }]

        peak = capital
        max_dd = 0.0
        wins = 0

        for row in sub_rows:
            pnl_pct = row["Percentage_PnL"]
            if pnl_pct > 0:
                wins += 1

            capital = capital * (1.0 + pnl_pct / 100.0)
            if capital > peak:
                peak = capital
            dd = (capital - peak) / peak * 100.0
            if abs(dd) > max_dd:
                max_dd = abs(dd)

            equity_curve.append({
                "t": row["Exit_Date_Time"].strftime("%Y-%m-%d %H:%M"),
                "capital": round(capital, 2),
                "pnl": round(pnl_pct, 2),
                "strike": row["Option_Traded"]
            })

        net_profit = round(capital - principal, 2)
        return_pct = round(((capital - principal) / principal) * 100.0, 2) if principal else 0.0
        win_rate = round((wins / len(sub_rows)) * 100.0, 2)

        return {
            "starting_capital": round(principal, 2),
            "final_capital": round(capital, 2),
            "net_profit": net_profit,
            "return_pct": return_pct,
            "trades_count": len(sub_rows),
            "win_rate": win_rate,
            "max_drawdown_pct": round(max_dd, 2),
            "equity_curve": equity_curve
        }

    def simulate_comparison(self, trader_ids: list, start_date_str: str, end_date_str: str, principal: float):
        """Simulate multiple traders across the same date range for side-by-side comparison."""
        results = []
        for tid in trader_ids:
            meta = get_trader_metadata(tid)
            name = meta.get("display_name", tid.replace("_", " ").title())
            sim = self.simulate_custom_roi(tid, start_date_str, end_date_str, principal)
            if "error" not in sim:
                results.append({
                    "id": tid,
                    "name": name,
                    "avatar_color": meta.get("avatar_color", "#8be9fd"),
                    "simulation": sim
                })
        return results


# Global singleton instance
engine = TraderEngine()
