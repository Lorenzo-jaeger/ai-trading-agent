"""
AI Brain — Integração com OpenRouter
Responsável por validar sinais e tomar decisões.
"""
import json
from openai import AsyncOpenAI
from loguru import logger
from tenacity import retry, stop_after_attempt, wait_exponential
from app.config import settings

client = AsyncOpenAI(
    api_key=settings.openrouter_api_key,
    base_url=settings.openrouter_base_url,
)

SYSTEM_PROMPT = """You are a professional quantitative trader and risk manager.

Your job is to analyze market data and technical indicators, then make a precise trading decision.

STRICT RULES:
- Be conservative. When in doubt, always HOLD.
- Only BUY when at least 2 strong indicators align.
- Only SELL when there is clear overextension or reversal signal.
- Never speculate — base everything on provided data.
- Confidence must reflect real certainty, not optimism.

ALWAYS respond in valid JSON, exactly this format:
{
  "action": "BUY" or "SELL" or "HOLD",
  "confidence": 0.0 to 1.0,
  "reason": "brief explanation (max 100 chars)",
  "risk_level": "LOW" or "MEDIUM" or "HIGH"
}
"""


class AIBrain:
    def __init__(self):
        self.model = settings.model_fast
        logger.info(f"🧠 AI Brain inicializado | Modelo: {self.model}")

    @retry(stop=stop_after_attempt(3), wait=wait_exponential(multiplier=1, min=4, max=10))
    async def decide(self, context: dict) -> dict:
        indicators = context["indicators"]

        prompt = f"""
Market Analysis — Cycle #{context.get('cycle', '?')}

Pair: {context['pair']}
Current Price: ${context['price']:,.2f}
Base Strategy Signal: {context['signal']}

Technical Indicators:
  RSI (14):         {indicators['rsi']}
  Trend (EMA9/21):  {indicators['trend']}
  EMA 9:            ${indicators['ema_9']:,.2f}
  EMA 21:           ${indicators['ema_21']:,.2f}
  SMA 50:           ${indicators['sma_50']:,.2f}
  MACD Histogram:   {indicators['macd_histogram']}
  Volume Ratio:     {indicators['volume_ratio']}x (vs 20-period avg)

The base strategy suggests: {context['signal']}

Analyze this data. Should we BUY, SELL, or HOLD?
Respond in JSON only.
"""

        try:
            response = await client.chat.completions.create(
                model=self.model,
                messages=[
                    {"role": "system", "content": SYSTEM_PROMPT},
                    {"role": "user", "content": prompt},
                ],
                response_format={"type": "json_object"},
                temperature=0.1,
                max_tokens=200,
            )

            content = response.choices[0].message.content
            decision = json.loads(content)

            action = decision.get("action", "HOLD")
            confidence = decision.get("confidence", 0)
            reason = decision.get("reason", "")
            risk = decision.get("risk_level", "HIGH")

            emoji = "🟢" if action == "BUY" else "🔴" if action == "SELL" else "⚪"
            logger.info(f"{emoji} IA decidiu: {action} | Confiança: {confidence:.0%} | Risco: {risk}")
            logger.info(f"   📝 Motivo: {reason}")

            return decision

        except json.JSONDecodeError as e:
            logger.error(f"❌ Resposta inválida da IA (JSON): {e}")
            return self._safe_hold("Resposta inválida da IA")
        except Exception as e:
            logger.error(f"❌ Erro no AI Brain: {e}")
            return self._safe_hold(str(e))

    def _safe_hold(self, reason: str) -> dict:
        return {
            "action": "HOLD",
            "confidence": 0.0,
            "reason": f"Fallback HOLD: {reason}",
            "risk_level": "HIGH",
        }
