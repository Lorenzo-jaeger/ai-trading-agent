"""
Execution Engine — responsável por executar ou simular ordens.
"""
from loguru import logger
from trading.binance_client import BinanceClient
from risk.manager import RiskManager
from app.config import settings


class ExecutionEngine:
    def __init__(self, binance: BinanceClient, risk_manager: RiskManager):
        self.binance = binance
        self.risk_manager = risk_manager

    async def execute(self, decision: dict, price: float):
        action = decision.get("action", "HOLD")

        if action == "HOLD":
            logger.info("💤 HOLD — nenhuma ação necessária")
            return

        # Busca saldo atual
        balance = await self.binance.get_balance("USDT")
        logger.info(f"💰 Saldo USDT disponível: ${balance:.2f}")

        # Valida risco
        if not self.risk_manager.validate(decision, price, balance):
            logger.info("🛡️  Trade bloqueado pelo Risk Manager")
            return

        # Calcula quantidade
        quantity = self.risk_manager.calculate_quantity(price, balance)

        if quantity <= 0:
            logger.warning("⚠️  Quantidade calculada = 0. Trade cancelado.")
            return

        # Executa (paper ou real)
        mode = settings.trading_mode.upper()
        logger.info(f"📤 [{mode}] {action} {quantity:.6f} {settings.trading_pair} @ ${price:,.2f}")

        result = await self.binance.create_order(
            symbol=settings.trading_pair,
            side=action,
            quantity=quantity,
        )

        logger.info(f"📋 Resultado: {result}")
