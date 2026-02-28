import pandas as pd
import os
import io

def clean_currency_brazil(value):
    """
    Converts Brazilian currency strings like 'R$ 1.234,56' or '(100,00)' to float.
   
    """
    if pd.isna(value) or value == "":
        return 0.0
    
    value = str(value).replace("R$", "").strip()

    negative = False
    if "(" in value and ")" in value:
        negative = True
        value = value.replace("(", "").replace(")", "")

    try:
        # Removes thousands separator and replaces decimal comma with dot
        value = value.replace(".", "").replace(",", ".")
        num = float(value)
        return -num if negative else num
    except ValueError:
        return 0.0

def read_file_robust(uploaded_file):
    """
    Reads CSV/Excel files by dynamically searching for the header row to bypass 
    empty rows or metadata at the top.
    """
    extension = os.path.splitext(uploaded_file.name)[1].lower()
    target_column = "Projeto"  # Column used to identify the header row

    if extension == ".csv":
        # Latin1 is the most common for Brazilian CSVs from Excel (handles 'ó', 'ã', 'ç')
        # We use errors='replace' to prevent the codec error from crashing the POST
        encodings = ["latin1", "utf-8-sig", "cp1252"]
        
        for encoding in encodings:
            try:
                uploaded_file.seek(0)
                # TextIOWrapper translates bytes to strings
                # errors='replace' avoids the "invalid continuation byte" error
                text_stream = io.TextIOWrapper(uploaded_file, encoding=encoding, errors='replace')
                
                # We read using ';' as seen in your Notepad
                df = pd.read_csv(
                    text_stream, 
                    sep=';', 
                    decimal=',', 
                    thousands='.',
                    engine='python',
                    on_bad_lines='skip'
                )
                
                # Detach so we don't close the uploaded_file stream
                text_stream.detach()

                # Cleanup headers: remove hidden BOM and spaces
                df.columns = [str(c).strip().replace("\ufeff", "") for c in df.columns]

                # Debug: Print columns to your console to see what the system is reading
                print(f"--- DETECTED COLUMNS ({encoding}): {df.columns.tolist()}")

                # Validation: Does it have 'Projeto'?
                if "Projeto" in df.columns:
                    # Sync with XLSX expectations: force monetary to string
                    for col in ["Débito", "Crédito"]:
                        if col in df.columns:
                            df[col] = df[col].astype(str)
                    return df
            except Exception as e:
                print(f"--- CSV TRY ERROR ({encoding}): {e}")
                continue
                
        return None

    elif extension in [".xlsx", ".xls"]:
        try:
            uploaded_file.seek(0)
            # Excel also needs header detection
            df_raw = pd.read_excel(uploaded_file, header=None, nrows=20)
            
            for i, row in df_raw.iterrows():
                if target_column in row.values:
                    uploaded_file.seek(0)
                    return pd.read_excel(uploaded_file, skiprows=i)
        except Exception:
            return None
            
    return None

def load_ledger_normalized(uploaded_file):
    """
    Normalizes columns and pre-calculates the Net Value. 
    Converts dates to string to ensure JSON serialization in sessions.
    """
    if uploaded_file is None:
        return None

    df = read_file_robust(uploaded_file)

    if df is None:
        return None

    # Normalizing column names
    df.columns = (
        df.columns
        .astype(str)
        .str.strip()
        .str.replace("\ufeff", "")
    )

    required_columns = [
        "Projeto", "Desc. Rubrica", "Histórico", 
        "Dt Apuração", "Débito", "Crédito"
    ]

    if not all(col in df.columns for col in required_columns):
        return None

    # Date processing: Convert to datetime first to ensure validity
    df["Dt Apuração"] = pd.to_datetime(df["Dt Apuração"], dayfirst=True, errors="coerce")
    
    # Financial processing
    df["Debit_Float"] = df["Débito"].apply(clean_currency_brazil)
    df["Credit_Float"] = df["Crédito"].apply(clean_currency_brazil)
    df["Net Value"] = (df["Credit_Float"] + df["Debit_Float"]).round(2)

    # Convert ALL datetime columns to string before session storage
    date_cols = df.select_dtypes(include=['datetime64[ns]', 'datetime']).columns
    for col in date_cols:
        df[col] = df[col].dt.strftime('%Y-%m-%d') # ISO format is safer for parsing back later

    return df