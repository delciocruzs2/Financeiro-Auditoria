import pandas as pd
import os

def clean_currency_brazil(value):
    """Converts values like 'R$ 1,234.56' or '(100.00)' to float."""
    if pd.isna(value) or value == "":
        return 0.0
    
    value = str(value).replace("R$", "").strip()

    negative = False

    if "(" in value and ")" in value:
        negative = True
        value = value.replace("(", "").replace(")", "")

    try:
        value = value.replace(".", "").replace(",", ".")
        num = float(value)
        return -num if negative else num
    except ValueError:
        return 0.0

def load_razao(uploaded_file):
    """Reads CSV/Excel files and normalizes the required columns."""
    ext = os.path.splitext(uploaded_file.name)[1].lower()
    
    if ext == ".csv":
        # Try different common encodings in accounting files.
        df = pd.read_csv(uploaded_file, encoding='latin1', sep=None, engine='python')
    else:
        df = pd.read_excel(uploaded_file, header=2)

    # Cleaning column names
    df.columns = df.columns.astype(str).str.strip().str.replace("\ufeff", "")
    
    # Processing values ​​and dates
    df["Dt Apuração"] = pd.to_datetime(df["Dt Apuração"], dayfirst=True, errors="coerce")
    df["Valor Líquido"] = (
        df["Débito"].apply(clean_currency_brazil) + 
        df["Crédito"].apply(clean_currency_brazil)
    )
    return df

def process_full_audit(file_previous, file_current, tax_adm):
    df_previous = load_razao(file_previous)
    df_current = load_razao(file_current)

    # Comparison keys identified
    keys_identified = ["Projeto", "Desc. Rubrica", "Histórico", "Dt Apuração"]

    # Grouping to ensure we compare totals by category.
    df_previous_groups = df_previous.groupby(keys_identified)["Valor Líquido"].sum().reset_index()
    df_current_groups = df_current.groupby(keys_identified)["Valor Líquido"].sum().reset_index()

    # Data cross-referencing(Merge)
    audit = pd.merge(
        df_previous_groups, df_current_groups, 
        on=keys_identified, how="outer", 
        suffixes=("_Ant", "_Atual")
    ).fillna(0)

    # Calculation of Divergence (Delta)
    audit["Delta"] = (audit["Valor Líquido_Atual"] - audit["Valor Líquido_Ant"]).round(2)
    divergence: pd.Series[os.Any] = audit[audit["Delta"] != 0].copy()

    # Fee Calculation (Administrative Fee)
    # The original code filters 'Overhead' and 'Charges' from the calculation base.
    exclusion = (
        df_current["Desc. Rubrica"].str.upper().str.contains("OVERHEAD|ENCARGOS", na=False) |
        df_current["Histórico"].str.upper().str.contains("OVERHEAD|ENCARGOS", na=False)
    )
    base_calculo = df_current[~exclusion]["Valor Líquido"].sum()
    fee_valor = base_calculo * (float(tax_adm) / 100)

    # Converts dates to text before sending them to the View/Session.
    divergence["Dt Apuração"] = divergence["Dt Apuração"].dt.strftime('%d/%m/%Y')

    # Rename the columns to names that the Django Template accepts without error.
    divergence = divergence.rename(columns={
        "Dt Apuração": "data",
        "Valor Líquido_Ant": "valor_ant",
        "Valor Líquido_Atual": "valor_atu",
        "Desc. Rubrica": "rubrica"
    })

    return {
        'resumo': {
            'base_calculo': base_calculo,
            'fee_final': fee_valor,
            'qtd_disagreements': len(divergence)
        },
        'tabela_disagreements': divergence.to_dict(orient='records')
    }

