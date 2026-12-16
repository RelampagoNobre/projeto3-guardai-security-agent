"""
guardai_analyzer.py

Script de exemplo demonstrando como integrar o prompt de sistema do GuardAI
(`system_prompt_guardai.md`) com uma API de LLM GRATUITA para automatizar a
análise de trechos de código/log vulneráveis.

API utilizada neste exemplo: Google Gemini (via Google AI Studio)
    - Possui camada gratuita (free tier) para uso individual/educacional,
      SEM necessidade de cartão de crédito no momento da criação da chave.
    - Consulte sempre os limites e termos atuais em: https://ai.google.dev/pricing
      (limites de requisições por minuto/dia podem mudar com o tempo).

FINALIDADE: EDUCACIONAL. Este script usa um trecho de código de exemplo
INTENCIONALMENTE vulnerável (uma consulta SQL vulnerável a SQL Injection)
apenas para demonstrar o fluxo de análise — não é código em produção.

Configuração necessária:
    1. Crie uma chave de API gratuita em:
         https://aistudio.google.com/apikey
       (faça login com uma conta Google e clique em "Create API key")

    2. Instale a SDK oficial do Google:
         pip install google-generativeai

    3. Defina a variável de ambiente com sua chave de API, por exemplo:
         export GEMINI_API_KEY="sua-chave-aqui"       (Linux/Mac)
         setx GEMINI_API_KEY "sua-chave-aqui"          (Windows, nova sessão)

   NUNCA escreva sua chave de API diretamente no código-fonte, nem a
   compartilhe publicamente (ex: em repositórios Git).
"""

import os
import sys
from pathlib import Path


# ------------------------------------------------------------------------
# 1. Carregamento do prompt de sistema do GuardAI a partir do arquivo .md
# ------------------------------------------------------------------------
def carregar_system_prompt() -> str:
    """
    Lê o conteúdo de system_prompt_guardai.md e extrai apenas o bloco de
    prompt (entre os delimitadores de bloco de código ```), que é a parte
    que deve ser enviada como instrução de sistema para o LLM.
    """
    caminho_prompt = Path(__file__).parent / "system_prompt_guardai.md"

    if not caminho_prompt.exists():
        raise FileNotFoundError(
            f"Arquivo não encontrado: {caminho_prompt}. "
            "Certifique-se de executar este script na pasta do projeto."
        )

    conteudo = caminho_prompt.read_text(encoding="utf-8")

    # Extrai o conteúdo entre o primeiro par de delimitadores ``` ... ```
    try:
        bloco = conteudo.split("```", 2)[1]
        return bloco.strip()
    except IndexError:
        raise ValueError(
            "Não foi possível extrair o bloco de prompt do arquivo "
            "system_prompt_guardai.md. Verifique o formato do arquivo."
        )


# ------------------------------------------------------------------------
# 2. Trecho de código de exemplo (vulnerável) para a demonstração
# ------------------------------------------------------------------------
CODIGO_VULNERAVEL_EXEMPLO = '''
# Exemplo didático de código Python vulnerável a SQL Injection (CWE-89)
import sqlite3

def buscar_usuario(nome_usuario, conexao):
    cursor = conexao.cursor()
    # VULNERÁVEL: concatenação direta de entrada do usuário na query SQL
    query = "SELECT * FROM usuarios WHERE nome = '" + nome_usuario + "'"
    cursor.execute(query)
    return cursor.fetchall()
'''


# ------------------------------------------------------------------------
# 3. Integração com a API gratuita do Google Gemini
# ------------------------------------------------------------------------
def analisar_com_llm(system_prompt: str, conteudo_para_analise: str) -> str:
    """
    Envia o conteúdo para análise ao Gemini, usando o GuardAI como instrução
    de sistema (system_instruction). Usa a camada gratuita da API do Google
    AI Studio.

    Caso prefira outro provedor gratuito/pago (ex: Groq, OpenAI, Claude),
    basta adaptar esta função mantendo o mesmo `system_prompt` — a lógica
    de carregamento do prompt (seção 1) não muda.
    """
    api_key = os.environ.get("GEMINI_API_KEY")
    if not api_key:
        raise EnvironmentError(
            "Variável de ambiente GEMINI_API_KEY não definida. "
            "Crie uma chave gratuita em https://aistudio.google.com/apikey "
            "e configure-a antes de executar o script."
        )

    try:
        import google.generativeai as genai
    except ImportError:
        raise ImportError(
            "SDK 'google-generativeai' não instalada. "
            "Execute: pip install google-generativeai"
        )

    genai.configure(api_key=api_key)

    # Modelo gratuito recomendado para esta demonstração. Verifique o
    # modelo mais atual disponível na camada gratuita em:
    # https://ai.google.dev/gemini-api/docs/models
    modelo = genai.GenerativeModel(
        model_name="gemini-2.0-flash",
        system_instruction=system_prompt,
    )

    resposta = modelo.generate_content(
        "Analise o seguinte trecho de código em busca de vulnerabilidades "
        f"de segurança:\n\n```python\n{conteudo_para_analise}\n```"
    )

    return resposta.text


# ------------------------------------------------------------------------
# 4. Execução principal
# ------------------------------------------------------------------------
def main() -> None:
    print("=== GuardAI Analyzer — Demonstração com API gratuita (Gemini) ===\n")

    try:
        system_prompt = carregar_system_prompt()
    except (FileNotFoundError, ValueError) as erro:
        print(f"[ERRO] {erro}")
        sys.exit(1)

    print("[INFO] Prompt de sistema do GuardAI carregado com sucesso.")
    print("[INFO] Enviando trecho de código de exemplo para análise...\n")

    try:
        resultado = analisar_com_llm(system_prompt, CODIGO_VULNERAVEL_EXEMPLO)
    except (EnvironmentError, ImportError) as erro:
        print(f"[ERRO] {erro}")
        print(
            "\n[INFO] Demonstração sem chamada real de API — exibindo apenas "
            "o código de exemplo que seria enviado para análise:\n"
        )
        print(CODIGO_VULNERAVEL_EXEMPLO)
        sys.exit(0)

    print("=== Relatório do GuardAI ===\n")
    print(resultado)


if __name__ == "__main__":
    main()
