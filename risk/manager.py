"""
Risk Manager — proteção do capital.
Valida toda decisão antes de qualquer execução.
"""
from loguru import logger
from app.config import settings


class RiskManager:
    def __init__(self):
        self.max_risk = settings.max_risk_per_trade
        logger.info(f"🛡️  Risk Manager: máx {self.max_risk * 100:.1f}% do saldo por trade")

    def validate(self, decision: dict, price: float, balance: float) -> bool:
        """
        Retorna True se o trade pode ser executado, False se deve ser bloqueado.
        """
        action = decision.get("action", "HOLD")
        confidence = decision.get("confidence", 0.0)
        risk_level = decision.get("risk_level", "HIGH")

        # HOLD não executa
        if action == "HOLD":
            return False

        # Confiança mínima: 65%
        if confidence < 0.65:
            logger.warning(f"🚫 Bloqueado: confiança baixa ({confidence:.0%} < 65%)")
            return False

        # Risco alto bloqueia
        if risk_level == "HIGH":
            logger.warning(f"🚫 Bloqueado: risco alto ({risk_level})")
            return False

        # Saldo mínimo: $10 USDT
        if balance < 10:
            logger.warning(f"🚫 Bloqueado: saldo insuficiente (${balance:.2f})")
            return False

        logger.info(f"✅ Risk check OK: {action} | confiança={confidence:.0%} | risco={risk_level}")
        return True

    def calculate_quantity(self, price: float, balance: float) -> float:
        """
        Calcula a quantidade a comprar com base no % de risco por trade.
        """
        usdt_to_use = balance * self.max_risk
        quantity = usdt_to_use / price
        logger.info(f"💰 ${usdt_to_use:.2f} USDT → {quantity:.6f} BTC @ ${price:,.2f}")
        return round(quantity, 6)
