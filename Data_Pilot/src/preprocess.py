import os
import pandas as pd

# ======================================================
# 1. EXTRAÇÃO
# ======================================================

df = pd.read_csv("data/sales.csv")

print("--- DIAGNOSTICO INCIAL ---")
print(df.head())
print(df.shape)
print(df.dtypes)
print("-" * 30)

# ======================================================
# 2. TRANSFORMAÇÃO
# ======================================================

df["data"] = pd.to_datetime(df["data"], errors="coerce")
df["mes"] = df["data"].dt.to_period("M").astype(str)
df["status"] = df["status"].str.strip().str.lower()

df = df.drop_duplicates()
df["receita"] = df["quantidade"] * df["preco_unitario"]

# =====================================================
# 3. CARREGAMENTO
# =====================================================

os.makedirs("data_processed", exist_ok=True)
df.to_csv("data_processed/sales_clean.csv", index=False, decimal=",", sep=";")
print("\n [SUCESSO] O dado limpo foi salvo em 'data_processed/sales_clean.csv'")
