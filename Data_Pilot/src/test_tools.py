
import pandas as pd

from llm import execute_tool

def main():

    # Carrega o arquivo CSV de vendas
    df = pd.read_csv(
        "data_processed/sales_clean.csv",
        sep=";",
        decimal=","
    )

    # Testar ferramenta de resumo de vendas
    result = execute_tool(
        "sales_summary",
        df
    )

    print("\nRESULTADO SALES SUMMARY")
    print(result)

    # Testar ferramenta de receita mensal
    result = execute_tool(
        "monthly_revenue",
        df
    )

    print("\nRESULTADO MONTHLY REVENUE")
    print(result)

    # Testar ferramenta de taxa de cancelamento
    result = execute_tool(
        "cancellation_rate",
        df
    )

    print("\nRESULTADO CANCELLATION RATE")
    print(result)

if __name__ == "__main__":
    main()
