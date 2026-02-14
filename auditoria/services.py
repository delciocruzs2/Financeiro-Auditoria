import pandas as pd
import os

def clean_currency_brazil(value):
    """Converte valores como 'R$ 1.234,56' ou '(100,00)' em float."""
    if pd.isna(value) or value == "":
        return 0.0
    
    value = str(value).replace("R$", "").strip()

    negativo = False

    if "(" in value and ")" in value:
        negativo = True
        value = value.replace("(", "").replace(")", "")

    try:
        value = value.replace(".", "").replace(",", ".")
        num = float(value)
        return -num if negativo else num
    except ValueError:
        return 0.0

def load_razao(uploaded_file):
    """Lê CSV/Excel e normaliza as colunas obrigatórias."""
    ext = os.path.splitext(uploaded_file.name)[1].lower()
    
    if ext == ".csv":
        # Tenta diferentes encodings comuns em arquivos contábeis
        df = pd.read_csv(uploaded_file, encoding='latin1', sep=None, engine='python')
    else:
        df = pd.read_excel(uploaded_file, header=2)

    # Limpeza de nomes de colunas
    df.columns = df.columns.astype(str).str.strip().str.replace("\ufeff", "")
    
    # Processamento de valores e datas conforme o original
    df["Dt Apuração"] = pd.to_datetime(df["Dt Apuração"], dayfirst=True, errors="coerce")
    df["Valor Líquido"] = (
        df["Débito"].apply(clean_currency_brazil) + 
        df["Crédito"].apply(clean_currency_brazil)
    )
    return df

def processar_auditoria_completa(file_ant, file_atu, taxa_adm):
    df_ant = load_razao(file_ant)
    df_atu = load_razao(file_atu)

    # Chaves de comparação identificadas no app2.py
    chaves = ["Projeto", "Desc. Rubrica", "Histórico", "Dt Apuração"]

    # Agrupamento para garantir que comparamos totais por categoria
    df_ant_g = df_ant.groupby(chaves)["Valor Líquido"].sum().reset_index()
    df_atu_g = df_atu.groupby(chaves)["Valor Líquido"].sum().reset_index()

    # Cruzamento de dados (Merge)
    audit = pd.merge(
        df_ant_g, df_atu_g, 
        on=chaves, how="outer", 
        suffixes=("_Ant", "_Atual")
    ).fillna(0)

    # Cálculo da Divergência (Delta)
    audit["Delta"] = (audit["Valor Líquido_Atual"] - audit["Valor Líquido_Ant"]).round(2)
    divergencias = audit[audit["Delta"] != 0]

    # Cálculo do Fee (Taxa Administrativa)
    # O código original filtra 'Overhead' e 'Encargos' da base de cálculo
    exclusao = (
        df_atu["Desc. Rubrica"].str.upper().str.contains("OVERHEAD|ENCARGOS", na=False) |
        df_atu["Histórico"].str.upper().str.contains("OVERHEAD|ENCARGOS", na=False)
    )
    base_calculo = df_atu[~exclusao]["Valor Líquido"].sum()
    fee_valor = base_calculo * (float(taxa_adm) / 100)

    # Converte as datas para texto antes de enviar para a View/Session
    divergencias["Dt Apuração"] = divergencias["Dt Apuração"].dt.strftime('%d/%m/%Y')

    # Renomeia as colunas para nomes que o Django Template aceita sem erro
    divergencias = divergencias.rename(columns={
        "Dt Apuração": "data",
        "Valor Líquido_Ant": "valor_ant",
        "Valor Líquido_Atual": "valor_atu",
        "Desc. Rubrica": "rubrica"
    })

    return {
        'resumo': {
            'base_calculo': base_calculo,
            'fee_final': fee_valor,
            'qtd_divergencias': len(divergencias)
        },
        'tabela_divergencias': divergencias.to_dict(orient='records')
    }

