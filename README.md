# AI Trading Agent 🤖📈

Agente autônomo de trading que utiliza indicadores técnicos e Inteligência Artificial (LLM) para operar na Binance Testnet.

## 🚀 Funcionalidades
- **Análise Técnica:** RSI, Médias Móveis, MACD.
- **Cérebro de IA:** Integração com OpenRouter (Gemma, Llama, Gemini).
- **Gestão de Risco:** Controle de alocação por trade e proteção de capital.
- **Dockerizado:** Fácil de rodar com PostgreSQL e Redis integrados.

## 🛠️ Como Rodar
1. Clone o repositório.
2. Copie o `.env.example` para `.env` e preencha suas chaves.
3. Suba o ambiente:
   ```bash
   docker compose up -d
   ```
4. Monitore os logs:
   ```bash
   docker logs -f trading_agent
   ```

## 🛡️ Segurança
Este projeto foi configurado com segurança em mente. Arquivos de configuração sensíveis (`.env`) estão no `.gitignore` para evitar vazamento de chaves.

---
*Aviso: Este robô é para fins educacionais e de simulação. O uso em contas reais é de total responsabilidade do usuário.*
