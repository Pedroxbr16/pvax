import pandas as pd
from typing import Union

# =========================
# CONFIGURAÇÃO COMUM
# =========================

RAW_COLS = [
    "CATEGORIA DO PROCESSO",
    "MACRO-PROCESSO",
    "PROCESSO",
    "SUB- PROCESSO",
    "STATUS",
    "QTDE PROCESSOS",
    "QTDE SUB PROC",
    "QTDE TOTAL",
    "DOCUMENTO",
]

RENAME_MAP = {
    "CATEGORIA DO PROCESSO": "categoria_processo",
    "MACRO-PROCESSO": "macro_processo",
    "PROCESSO": "processo",
    "SUB- PROCESSO": "sub_processo",
    "STATUS": "status",
    "QTDE PROCESSOS": "qtde_processos",
    "QTDE SUB PROC": "qtde_sub_proc",
    "QTDE TOTAL": "qtde_total",
    "DOCUMENTO": "documento",
}


def _padronizar_df_quantitativo(df: pd.DataFrame) -> pd.DataFrame:
    """
    Pipeline comum para as abas 'Geral' e 'Relacionados aos serviços'.
    """
    # Mantém somente as colunas que interessam, na ordem correta
    df = df[RAW_COLS].copy()

    # Renomeia colunas para nomes amigáveis
    df = df.rename(columns=RENAME_MAP)

    # Converte quantidades para numérico
    num_cols = ["qtde_processos", "qtde_sub_proc", "qtde_total"]
    for col in num_cols:
        df[col] = (
            df[col]
            .astype(str)
            .str.replace(".", "", regex=False)   # remove separador de milhar
            .str.replace(",", ".", regex=False)  # vírgula → ponto decimal
        )
        df[col] = pd.to_numeric(df[col], errors="coerce").fillna(0)

    # Colunas de texto
    text_cols = [
        "categoria_processo",
        "macro_processo",
        "processo",
        "sub_processo",
        "status",
        "documento",
    ]
    for col in text_cols:
        df[col] = df[col].astype("string").str.strip()

    # Trata possíveis células mescladas na vertical
    for col in ["categoria_processo", "macro_processo"]:
        if col in df.columns:
            df[col] = df[col].ffill()

    # Remove linhas totalmente vazias
    df = df.dropna(how="all")

    return df


# =========================
# ABAS QUANTITATIVAS
# =========================

def carregar_dados_geral(
    arquivo: Union[str, "bytes", "BinaryIO"],
    sheet_name: str = "Geral",
) -> pd.DataFrame:
    """
    Lê a aba 'Geral':
    - Cabeçalho na linha 2 (header=1)
    - Estrutura com colunas RAW_COLS
    """
    df = pd.read_excel(
        arquivo,
        header=1,     # linha 2 é o cabeçalho
        dtype=str,
        sheet_name=sheet_name,
    )

    missing = [c for c in RAW_COLS if c not in df.columns]
    if missing:
        raise ValueError(
            f"Aba '{sheet_name}': colunas faltando na planilha: {missing}. "
            f"Colunas encontradas: {list(df.columns)}"
        )

    return _padronizar_df_quantitativo(df)


def carregar_dados_relacionamento(
    arquivo: Union[str, "bytes", "BinaryIO"],
    sheet_name: str = "Relacionados aos serviços",
) -> pd.DataFrame:
    """
    Lê a aba 'Relacionados aos serviços':
    - Cabeçalho na linha 1 (header=0)
    - Estrutura com colunas RAW_COLS
    - MACRO-PROCESSO com células mescladas na vertical
    """
    df = pd.read_excel(
        arquivo,
        header=0,     # linha 1 é o cabeçalho
        dtype=str,
        sheet_name=sheet_name,
    )

    missing = [c for c in RAW_COLS if c not in df.columns]
    if missing:
        raise ValueError(
            f"Aba '{sheet_name}': colunas faltando na planilha: {missing}. "
            f"Colunas encontradas: {list(df.columns)}"
        )

    return _padronizar_df_quantitativo(df)


# Alias pra manter compatibilidade com código antigo
def carregar_dados(arquivo: Union[str, "bytes", "BinaryIO"]) -> pd.DataFrame:
    return carregar_dados_geral(arquivo)


# =========================
# ABA 'PROCESSOS' (MAPA)
# =========================

def carregar_mapa_processos(
    arquivo: Union[str, "bytes", "BinaryIO"],
    sheet_name: str = "Processos",
) -> pd.DataFrame:
    """
    Lê a aba 'Processos', que é um mapa visual hierárquico.

    Interpretação:
      - Coluna B -> categoria_processo
      - Coluna C -> macro_processo
      - Coluna D -> processo
      - Coluna E -> sub_processo

    Estratégia:
      - Lê a planilha inteira sem cabeçalho (header=None)
      - Seleciona B:E (índices 1 a 4)
      - Dá ffill em todas as colunas (pra tratar células mescladas)
      - Remove:
         * linhas totalmente vazias
         * linhas sem categoria (topo do layout)
         * linhas onde processo e sub_processo são ambos NaN
    """
    df_raw = pd.read_excel(
        arquivo,
        header=None,
        sheet_name=sheet_name,
        dtype=object,
    )

    # B:E  -> índices 1,2,3,4
    df = df_raw.iloc[:, 1:5].copy()
    df.columns = [
        "categoria_processo",
        "macro_processo",
        "processo",
        "sub_processo",
    ]

    # Remove linhas totalmente vazias
    df = df.dropna(how="all")

    # Forward fill das colunas (para células mescladas)
    for col in df.columns:
        df[col] = df[col].ffill()

    # Remove linhas que ainda não têm categoria (topo do layout)
    df = df[df["categoria_processo"].notna()]

    # Mantém apenas linhas que têm pelo menos processo ou sub_processo
    df = df[df[["processo", "sub_processo"]].notna().any(axis=1)]

    # Normaliza para string
    for col in df.columns:
        df[col] = df[col].astype("string").str.strip()

    return df


# =========================
# RESUMOS / AGRUPAMENTOS
# =========================

def resumo_por_status(df: pd.DataFrame) -> pd.DataFrame:
    """Agrupa por STATUS somando as quantidades."""
    grp = (
        df.groupby("status", dropna=False)[["qtde_processos", "qtde_sub_proc", "qtde_total"]]
        .sum()
        .reset_index()
        .sort_values("qtde_total", ascending=False)
    )
    return grp


def resumo_por_categoria(df: pd.DataFrame) -> pd.DataFrame:
    """Agrupa por CATEGORIA DO PROCESSO somando as quantidades."""
    grp = (
        df.groupby("categoria_processo", dropna=False)[["qtde_processos", "qtde_sub_proc", "qtde_total"]]
        .sum()
        .reset_index()
        .sort_values("qtde_total", ascending=False)
    )
    return grp


def resumo_por_macro(df: pd.DataFrame) -> pd.DataFrame:
    """Agrupa por MACRO-PROCESSO somando as quantidades."""
    grp = (
        df.groupby("macro_processo", dropna=False)[["qtde_processos", "qtde_sub_proc", "qtde_total"]]
        .sum()
        .reset_index()
        .sort_values("qtde_total", ascending=False)
    )
    return grp


if __name__ == "__main__":
    caminho = "processos.xlsx"

    print("=== GERAL ===")
    print(carregar_dados_geral(caminho).head())

    print("\n=== RELACIONADOS AOS SERVIÇOS ===")
    print(carregar_dados_relacionamento(caminho).head())

    print("\n=== PROCESSOS (MAPA) ===")
    print(carregar_mapa_processos(caminho).head())
