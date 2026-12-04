
import json
import os
import logging

from decimal import Decimal
from typing import Callable

import pandas as pd
from dotenv import load_dotenv
from openrouter import OpenRouter

from metrics import (
    pedidos_concluidos,
    receita_total,
    total_pedidos,
    produtos_vendidos,
    clientes_unicos,
    ticket_medio,
    taxa_cancelamento,
    receita_por_mes
)

# --------------------------------------------------
# CONFIGURAÇÕES
# --------------------------------------------------

DEFAULT_MODEL = "openai/gpt-4o-mini"
MAX_TOOL_ROUNDS = 3
logger = logging.getLogger(__name__)

logging.basicConfig(
    level=logging.INFO,
    format="%(levelname)s - %(message)s"
)

# --------------------------------------------------
# FERRAMENTAS DO AGENTE
# --------------------------------------------------

TOOLS = [
    {
        "type": "function",
        "function": {
            "name": "sales_summary",
            "description": (
                "Retorna os principais indicadores "
                "consolidados das vendas."
            ),
            "parameters": {
                "type": "object",
                "properties": {}
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "monthly_revenue",
            "description": (
                "Retorna a receita de pedidos concluídos "
                "agrupada por mês."
            ),
            "parameters": {
                "type": "object",
                "properties": {}
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "cancellation_rate",
            "description": (
                "Retorna a taxa de cancelamento dos pedidos, "
                "em percentual."
            ),
            "parameters": {
                "type": "object",
                "properties": {}
            }
        }
    }
]

# --------------------------------------------------
# EXECUTAR FERRAMENTAS
# --------------------------------------------------

def execute_tool(
    name: str,
    df: pd.DataFrame
) -> dict[str, object]:

    logger.info("Executando ferramenta: %s", name)
    
    tools: dict[str, Callable[[], dict[str, object]]] = {

        "sales_summary": lambda: {
            "completed_orders": len(pedidos_concluidos(df)),
            "total_revenue": float(receita_total(df)),
            "total_orders": total_pedidos(df),
            "products_sold": produtos_vendidos(df),
            "unique_clients": clientes_unicos(df),
            "average_ticket_value": float(ticket_medio(df))
        },

        "monthly_revenue": lambda: {
            "monthly_revenue": (
                receita_por_mes(df).to_dict(orient="records")
            )
        },

        "cancellation_rate": lambda: {
            "cancellation_rate": taxa_cancelamento(df)
        }
    }

    tool = tools.get(name)

    logger.info("Ferramenta executada com sucesso: %s", name)
    
    if tool is None:
        return {
            "error": f"Ferramenta desconhecida: {name}"
        }

    return tool()


# --------------------------------------------------
# AGENTE DE ANÁLISE DE VENDAS
# --------------------------------------------------

def run_agent(
    client: OpenRouter,
    question: str,
    df: pd.DataFrame
) -> str:

    messages = [
        {
            "role": "system",
            "content": (
                "Você é um agente de análise de vendas. "
                "Responda em português do Brasil. "
                "Não invente dados. "
                "Utilize as ferramentas disponíveis quando "
                "precisar consultar indicadores. "
                "As ferramentas são a única fonte permitida "
                "para obter dados de vendas."
            )
        },
        {
            "role": "user",
            "content": question
        }
    ]

    # Loop de chamadas das ferramentas
    for _ in range(MAX_TOOL_ROUNDS):

        # CORREÇÃO: utilizar client.chat.send()
        response = client.chat.send(
            model=os.getenv(
                "OPENROUTER_MODEL",
                DEFAULT_MODEL
            ),
            messages=messages,
            tools=TOOLS,
            tool_choice="auto",
            stream=False
        )

        message = response.choices[0].message

        tool_calls = message.tool_calls or []

        # Se não houver chamadas de ferramentas,
        # retornar a resposta final
        if not tool_calls:

            if isinstance(message.content, str):
                return message.content

            return (
                "O modelo não retornou uma resposta válida."
            )

        # Adicionar mensagem do assistente ao histórico
        messages.append(
            message.model_dump(exclude_none=True)
        )

        # Executar cada ferramenta solicitada
        for tool_call in tool_calls:

            try:

                arguments = json.loads(
                    tool_call.function.arguments or "{}"
                )

                if not isinstance(arguments, dict):
                    raise ValueError(
                        "Os argumentos devem ser um objeto JSON."
                    )

                result = execute_tool(
                    tool_call.function.name,
                    df
                )

            except (json.JSONDecodeError, ValueError):
                result = {
                    "error": "Argumentos inválidos para a ferramenta."
                }

            except Exception as exc:
                result = {
                    "error": f"Erro ao executar ferramenta: {exc}"
                }

            # Devolver resultado da ferramenta ao modelo
            messages.append(
                {
                    "role": "tool",
                    "tool_call_id": tool_call.id,
                    "content": json.dumps(
                        result,
                        ensure_ascii=False,
                        default=_json_default
                    )
                }
            )

    return (
        "Não foi possível concluir a análise "
        "no número permitido de consultas."
    )


# --------------------------------------------------
# CONTEXTO DOS DADOS
# --------------------------------------------------

def build_data_context(
    df: pd.DataFrame
) -> dict[str, object]:

    return {
        "completed_orders": len(pedidos_concluidos(df)),
        "total_revenue": float(receita_total(df)),
        "total_orders": total_pedidos(df),
        "products_sold": produtos_vendidos(df),
        "unique_clients": clientes_unicos(df),
        "average_ticket_value": float(ticket_medio(df)),
        "cancellation_rate": taxa_cancelamento(df),
        "monthly_revenue": receita_por_mes(
            df
        ).to_dict(orient="records")
    }


# --------------------------------------------------
# MONTAR PROMPT
# --------------------------------------------------

def build_prompt(
    question: str,
    data_context: dict[str, object]
) -> str:

    data = json.dumps(
        data_context,
        ensure_ascii=False,
        default=_json_default
    )

    return f"""
Você é um assistente de análise de vendas.

Responda em português do Brasil,
com clareza e sem inventar dados.

Utilize somente os dados calculados abaixo.

Se os dados não forem suficientes,
informe que não é possível responder.

Pergunta: {question}

Dados calculados: {data}
"""


# --------------------------------------------------
# CONEXÃO OPENROUTER
# --------------------------------------------------

def ask_openrouter(
    question: str,
    df: pd.DataFrame
) -> str:

    load_dotenv()

    api_key = os.getenv("OPENROUTER_API_KEY")

    if not api_key:
        return (
            "Defina OPENROUTER_API_KEY "
            "no arquivo .env."
        )

    try:

        with OpenRouter(api_key=api_key) as client:

            return run_agent(
                client,
                question,
                df
            )

    except Exception as exc:

        print(
            f"Erro OpenRouter: {exc}"
        )

        return (
            f"Não foi possível consultar o OpenRouter: {exc}"
        )


# --------------------------------------------------
# SERIALIZAÇÃO JSON
# --------------------------------------------------

def _json_default(value: object) -> str:

    if isinstance(value, Decimal):
        return str(value)

    if isinstance(value, (pd.Timestamp,)):
        return value.isoformat()

    if hasattr(value, "item"):
        return value.item()

    raise TypeError(
        f"Tipo não suportado: {type(value).__name__}"
    )
