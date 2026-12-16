# GuardAI — Agente Inteligente para Cibersegurança e Análise de Vulnerabilidades

> Projeto educacional que demonstra como configurar um agente de IA (via prompt de sistema) para atuar como analista de AppSec/SOC, auxiliando na triagem de vulnerabilidades em código e logs.

## 1. Visão Geral

**GuardAI** é um agente de IA configurável, baseado em um **prompt de sistema estruturado** (`system_prompt_guardai.md`), projetado para analisar:

- Trechos de **código-fonte** em busca de vulnerabilidades (ex: OWASP Top 10, CWE);
- **Logs** de aplicação, servidor ou segurança, buscando indícios de atividade maliciosa ou anômala;
- **Cenários descritivos** de infraestrutura/arquitetura, apontando riscos de configuração.

O agente funciona com qualquer LLM de uso geral (ChatGPT, Gemini, Claude, Copilot) — basta carregar o conteúdo de `system_prompt_guardai.md` como instrução de sistema (ou como primeira mensagem, em interfaces que não suportam system prompt nativo).

Além disso, o repositório inclui `guardai_analyzer.py`, um script de referência que demonstra como **integrar esse prompt programaticamente** com uma API de LLM, para automatizar análises em pipelines (ex: CI/CD, triagem de PRs).

> ⚠️ **Aviso**: O GuardAI é uma ferramenta de **apoio à decisão** para profissionais de segurança. Ele **não substitui** ferramentas de SAST/DAST/SCA dedicadas (ex: Semgrep, Snyk, SonarQube, Burp Suite), revisão de código humana, nem testes de penetração formais. Trate as saídas do modelo como **hipóteses a serem validadas**, não como verdade absoluta — LLMs podem produzir falsos positivos e falsos negativos.

## 2. Arquitetura do Agente

```
┌─────────────────────────┐
│   Entrada do Analista    │   (código, log ou descrição de cenário)
└────────────┬─────────────┘
             │
             ▼
┌─────────────────────────────────────┐
│  system_prompt_guardai.md            │
│  (persona + metodologia + formato    │
│   de saída estruturado)              │
└────────────┬──────────────────────────┘
             │
             ▼
┌─────────────────────────┐
│   LLM (ChatGPT / Gemini  │
│   / Claude / Copilot)    │
└────────────┬─────────────┘
             │
             ▼
┌─────────────────────────────────────┐
│  Relatório Estruturado:              │
│  - Classificação OWASP/CWE           │
│  - Severidade (Crítica/Alta/Média/   │
│    Baixa/Informativa)                │
│  - Explicação técnica                │
│  - Sugestão de correção              │
└───────────────────────────────────────┘
```

O "cérebro" do agente é inteiramente o **prompt de sistema** — não há fine-tuning nem modelo customizado. Isso torna o GuardAI replicável em qualquer plataforma de IA conversacional ou via API.

## 3. Casos de Uso

1. **Revisão assistida de Pull Requests**: colar um diff ou trecho de código alterado para triagem rápida de riscos antes da revisão humana.
2. **Análise de logs de incidente**: colar trechos de logs (ex: Apache, Nginx, autenticação) para identificar padrões de ataque (SQLi, brute force, path traversal).
3. **Threat modeling leve**: descrever uma arquitetura ou fluxo de dados e pedir ao agente que aponte riscos de design (ex: falta de validação de entrada, exposição de segredos).
4. **Treinamento/capacitação**: usar o agente para explicar, de forma didática, por que determinado código é vulnerável — útil em treinamentos de *secure coding*.
5. **Automação em pipeline (CI/CD)**: usar `guardai_analyzer.py` como base para rodar análises automatizadas em cada PR, gerando comentários ou relatórios.

## 4. Como Configurar

### 4.1 Uso conversacional (ChatGPT, Gemini, Claude, Copilot Chat)

1. Abra o conteúdo de `system_prompt_guardai.md`.
2. Cole o conteúdo como **mensagem de sistema** (em plataformas que suportam, como a API ou "Custom Instructions"/"Gems"/"Projects") **ou** como primeira mensagem da conversa, deixando claro que é a instrução que a IA deve seguir a partir daquele ponto.
3. Envie o código, log ou cenário que deseja analisar.
4. Receba o relatório estruturado conforme o formato definido no prompt.

### 4.2 Uso programático (via API gratuita — Google Gemini)

O script `guardai_analyzer.py` usa a **API do Google Gemini**, que oferece uma camada gratuita (free tier) para uso individual/educacional, **sem exigir cartão de crédito** no momento da criação da chave.

1. Crie uma chave de API gratuita em **https://aistudio.google.com/apikey** (faça login com uma conta Google e clique em "Create API key").
2. Instale a dependência: `pip install google-generativeai`.
3. Configure a variável de ambiente com sua chave (nunca a escreva diretamente no código):
   ```bash
   export GEMINI_API_KEY="sua-chave-aqui"       # Linux/Mac
   setx GEMINI_API_KEY "sua-chave-aqui"          # Windows (nova sessão)
   ```
4. Execute `guardai_analyzer.py`, que carrega `system_prompt_guardai.md` como instrução de sistema e envia um trecho de código de exemplo para análise.
5. Adapte o script para sua fonte de dados real (ex: ler diffs de um PR via API do GitHub/GitLab) ou para outro provedor de LLM (Groq, OpenAI, Claude), caso prefira — a lógica de carregamento do prompt não muda.

> ⚠️ **Importante**: limites de uso gratuito (requisições por minuto/dia, retenção de dados para treinamento do modelo) podem mudar com o tempo. Consulte sempre https://ai.google.dev/pricing e os Termos de Serviço do Google AI Studio antes de enviar código sensível/proprietário — evite enviar segredos reais ou dados de clientes para qualquer API externa, gratuita ou paga.

## 5. Como Interpretar os Relatórios Gerados

O GuardAI retorna relatórios no seguinte formato (detalhado em `system_prompt_guardai.md`):

| Campo | Significado |
|---|---|
| **ID do Achado** | Identificador sequencial do achado dentro do relatório |
| **Categoria (OWASP/CWE)** | Classificação segundo OWASP Top 10 e/ou CWE correspondente |
| **Severidade** | Crítica / Alta / Média / Baixa / Informativa |
| **Localização** | Arquivo/linha ou trecho de log relevante |
| **Descrição Técnica** | Explicação do porquê é uma vulnerabilidade/risco |
| **Impacto Potencial** | O que um atacante poderia fazer explorando o achado |
| **Recomendação de Correção** | Sugestão concreta e acionável de mitigação |
| **Confiança** | Nível de confiança do modelo na classificação (Alta/Média/Baixa) |

**Boas práticas de interpretação:**

- Trate achados de **confiança baixa** como pontos de investigação, não como fatos confirmados.
- Sempre valide achados críticos/altos manualmente ou com ferramentas SAST/DAST antes de agir.
- Use o relatório como **ponto de partida** para a investigação do analista humano, não como laudo final.

## 6. Estrutura do Repositório

```
.
├── README.md                     # Este documento
├── system_prompt_guardai.md      # Prompt de sistema completo do agente GuardAI
└── guardai_analyzer.py           # Script de integração com API de LLM (exemplo)
```

## 7. Limitações Conhecidas

- LLMs podem **alucinar** vulnerabilidades inexistentes ou deixar de identificar riscos reais.
- O agente não executa código nem realiza análise dinâmica (DAST) — é puramente análise estática/textual.
- Não substitui processos formais de **Security Code Review** e **Pentest**.
- A qualidade da análise depende diretamente do modelo de LLM utilizado e do contexto fornecido.

---

**Sugestão de nome para o repositório no GitHub**: `guardai-security-agent`
