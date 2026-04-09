import asyncio
import sys
import os

# Garante que o root do projeto está no path
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from loguru import logger
from app.config import settings
from trading.binance_client import BinanceClient
from strategy.indicators import calculate_indicators
from strategy.signals import generate_signal
from agent.brain import AIBrain
from risk.manager import RiskManager
from trading.execution import ExecutionEngine

# Configuração de logs
logger.remove()
logger.add(sys.stdout, format="<green>{time:HH:mm:ss}</green> | <level>{level: <8}</level> | {message}")
logger.add("logs/trading_{time:YYYY-MM-DD}.log", rotation="1 day", retention="7 days", level="DEBUG")


async def trading_loop():
    logger.info("=" * 60)
    logger.info("🚀  AI TRADING AGENT INICIADO")
    logger.info(f"📊  Par: {settings.trading_pair}")
    logger.info(f"🔧  Modo: {settings.trading_mode.upper()}")
    logger.info(f"⏱️   Loop: a cada {settings.loop_interval}s")
    logger.info(f"🧠  Modelo: {settings.model_fast}")
    logger.info("=" * 60)

    binance = BinanceClient()
    brain = AIBrain()
    risk_manager = RiskManager()
    executor = ExecutionEngine(binance, risk_manager)

    cycle = 0

    while True:
        cycle += 1
        logger.info(f"\n🔄 CICLO #{cycle}")
        logger.info("-" * 40)

        try:
            # 1. Dados de mercado
            logger.info("📡 Buscando dados da Binance...")
            klines = await binance.get_klines(settings.trading_pair, interval="15m", limit=100)
            price = await binance.get_price(settings.trading_pair)
            logger.info(f"💲 Preço atual: ${price:,.2f}")

            # 2. Indicadores técnicos
            indicators = calculate_indicators(klines)

            # 3. Sinal base (regras)
            signal = generate_signal(indicators)

            # 4. Validação via IA
            context = {
                "pair": settings.trading_pair,
                "price": price,
                "signal": signal,
                "indicators": indicators,
                "cycle": cycle,
            }
            ai_decision = await brain.decide(context)

            # 5. Execução
            await executor.execute(ai_decision, price)

            logger.info(f"✅ Ciclo #{cycle} concluído. Próximo em {settings.loop_interval}s")
            await asyncio.sleep(settings.loop_interval)

        except KeyboardInterrupt:
            logger.info("\n🛑 Agente parado pelo usuário.")
            break
        except Exception as e:
            logger.error(f"❌ Erro no ciclo #{cycle}: {e}")
            logger.info("⏳ Aguardando 30s antes de tentar novamente...")
            await asyncio.sleep(30)


if __name__ == "__main__":
    asyncio.run(trading_loop())
