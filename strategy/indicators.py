"""
Indicadores Técnicos
RSI, EMAs, MACD, Volume — calculados com pandas puro.
"""
import pandas as pd
from loguru import logger


def calculate_indicators(klines: list) -> dict:
    """
    Recebe klines da Binance (lista de listas) e retorna dict com indicadores.
    """
    df = pd.DataFrame(klines, columns=[
        'open_time', 'open', 'high', 'low', 'close', 'volume',
        'close_time', 'quote_volume', 'trades',
        'taker_buy_base', 'taker_buy_quote', 'ignore'
    ])

    for col in ['open', 'high', 'low', 'close', 'volume']:
        df[col] = df[col].astype(float)

    close = df['close']

    # RSI (14)
    delta = close.diff()
    gain = delta.where(delta > 0, 0.0).rolling(14).mean()
    loss = (-delta.where(delta < 0, 0.0)).rolling(14).mean()
    rs = gain / loss
    rsi = 100 - (100 / (1 + rs))

    # EMAs
    ema_9 = close.ewm(span=9, adjust=False).mean()
    ema_21 = close.ewm(span=21, adjust=False).mean()
    sma_50 = close.rolling(50).mean()

    # MACD
    ema_12 = close.ewm(span=12, adjust=False).mean()
    ema_26 = close.ewm(span=26, adjust=False).mean()
    macd = ema_12 - ema_26
    macd_signal = macd.ewm(span=9, adjust=False).mean()
    macd_hist = macd - macd_signal

    # Volume
    vol_sma = df['volume'].rolling(20).mean()
    vol_ratio = df['volume'].iloc[-1] / vol_sma.iloc[-1] if vol_sma.iloc[-1] > 0 else 1.0

    # Tendência
    trend = "UP" if ema_9.iloc[-1] > ema_21.iloc[-1] else "DOWN"

    indicators = {
        "price":          round(float(close.iloc[-1]), 2),
        "rsi":            round(float(rsi.iloc[-1]), 2),
        "ema_9":          round(float(ema_9.iloc[-1]), 2),
        "ema_21":         round(float(ema_21.iloc[-1]), 2),
        "sma_50":         round(float(sma_50.iloc[-1]), 2),
        "macd":           round(float(macd.iloc[-1]), 4),
        "macd_signal":    round(float(macd_signal.iloc[-1]), 4),
        "macd_histogram": round(float(macd_hist.iloc[-1]), 4),
        "volume_ratio":   round(float(vol_ratio), 2),
        "trend":          trend,
    }

    logger.debug(
        f"📊 RSI={indicators['rsi']} | Trend={trend} | "
        f"MACD_hist={indicators['macd_histogram']} | Vol={indicators['volume_ratio']}x"
    )

    return indicators
