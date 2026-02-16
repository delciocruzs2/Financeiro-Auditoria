import pandas as pd

def perform_audit_comparison(data_previous, data_current):
    """
    Performs an outer merge between two datasets to find discrepancies (Deltas).
   
    """
    if not data_previous or not data_current:
        return {'summary': {'discrepancies_count': 0}, 'results': []}

    # Convert session dictionaries back to DataFrames
    df_ant = pd.DataFrame(data_previous)
    df_atu = pd.DataFrame(data_current)

    # Comparison keys from business logic
    keys = ["Projeto", "Desc. Rubrica", "Histórico", "Dt Apuração"]

    # Convert dates to ensure correct grouping (Session dates are usually strings)
    df_ant["Dt Apuração"] = pd.to_datetime(df_ant["Dt Apuração"])
    df_atu["Dt Apuração"] = pd.to_datetime(df_atu["Dt Apuração"])

    # Grouping to compare aggregated totals
    df_ant_g = df_ant.groupby(keys)["Net Value"].sum().reset_index()
    df_atu_g = df_atu.groupby(keys)["Net Value"].sum().reset_index()

    # Outer merge to find differences in both sides
    audit = pd.merge(
        df_ant_g, 
        df_atu_g, 
        on=keys, 
        how="outer", 
        suffixes=("_Ant", "_Atual")
    ).fillna(0)

    # Calculate Delta and filter only discrepancies
    audit["Delta"] = (audit["Net Value_Atual"] - audit["Net Value_Ant"]).round(2)
    discrepancies = audit[audit["Delta"] != 0].copy()

    # Formatting dates for display in HTML
    discrepancies["Dt Apuração"] = discrepancies["Dt Apuração"].dt.strftime('%d/%m/%Y')

    # Rename columns for easy access in Django Template
    discrepancies = discrepancies.rename(columns={
        "Dt Apuração": "date",
        "Net Value_Ant": "prev_value",
        "Net Value_Atual": "curr_value",
        "Desc. Rubrica": "category"
    })

    return {
        'summary': {
            'discrepancies_count': len(discrepancies)
        },
        'results': discrepancies.to_dict(orient='records')
    }