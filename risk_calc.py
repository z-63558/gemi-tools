"""仓位风险计算小工具（练习作品）。

输入账户、单笔风险比例、入场价、止损价，
算出最多亏多少、建议数量和名义仓位。
只做计算，不连接任何交易所，不下单。
"""

def position_size(account: float, risk_percent: float, entry: float, stop: float) -> dict:
    if account <= 0:
        raise ValueError("account must be positive")
    if not 0 < risk_percent < 1:
        raise ValueError("risk_percent must be between 0 and 1")
    if entry <= 0 or stop <= 0:
        raise ValueError("entry and stop must be positive")
    distance = abs(entry - stop)
    if distance == 0:
        raise ValueError("entry and stop must differ")
    max_loss = account * risk_percent
    quantity = max_loss / distance
    return {
        "max_loss": round(max_loss, 6),
        "quantity": round(quantity, 6),
        "notional": round(quantity * entry, 2),
        "stop_distance_percent": round(distance / entry * 100, 3),
    }

if __name__ == "__main__":
    print(position_size(account=3.72, risk_percent=0.005, entry=1454, stop=1400))
