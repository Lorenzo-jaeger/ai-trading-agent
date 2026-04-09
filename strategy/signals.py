"""
Geração de Sinal Base — regras determinísticas.
A IA valida este sinal antes de qualquer execução.
"""
from loguru import logger


def generate_signal(indicators: dict) -> str:
    """
    Estratégia conservadora multi-condição.
    Retorna: BUY | SELL | HOLD
    """
    rsi = indicators["rsi"]
    trend = indicators["trend"]
    macd_hist = indicators["macd_histogram"]
    vol_ratio = indicators["volume_ratio"]

    buy_conditions = [
        rsi < 40,               # Oversold
        trend == "UP",          # EMA9 > EMA21
        macd_hist > 0,          # MACD bullish
        vol_ratio > 1.2,        # Volume acima da média
    ]

    sell_conditions = [
        rsi > 65,               # Overbought
        trend == "DOWN",        # EMA9 < EMA21
        macd_hist < 0,          # MACD bearish
        vol_ratio > 1.2,        # Confirmação de volume
    ]

    buy_score = sum(buy_conditions)
    sell_score = sum(sell_conditions)

    if buy_score >= 3:
        signal = "BUY"
    elif sell_score >= 3:
        signal = "SELL"
    else:
        signal = "HOLD"

    logger.info(
        f"🎯 Sinal base: {signal} "
        f"(compra={buy_score}/4 | venda={sell_score}/4) "
        f"| RSI={rsi} | Trend={trend}"
    )
    return signal
