import pandas as pd
import io
from django.http import HttpResponse
from reportlab.pdfgen import canvas
from reportlab.lib.pagesizes import letter

def process_fee_calculations(df, selected_month):
    """
    Filters data by month and renames columns for consistent template access.
    Returns two DataFrames: one for the taxable base and one for exclusions.
    """
    # Ensure date format and filter by month
    df['Dt Apuração'] = pd.to_datetime(df['Dt Apuração'])
    mask_month = df['Dt Apuração'].dt.to_period('M').astype(str) == selected_month
    df_month = df[mask_month].copy()

    # Rename columns to match View and Template logic
    df_month = df_month.rename(columns={
        "Desc. Rubrica": "rubrica",
        "Dt Apuração": "data",
        "Net Value": "valor_liquido",
        "Projeto": "projeto",
        "Histórico": "historico"
    })

    # Define exclusion logic (adjust keywords as needed)
    exclusion_keywords = ['OVERHEAD', 'ENCARGOS', 'TAXA']
    
    # Check if 'rubrica' contains any of the keywords
    is_exclusion = df_month['rubrica'].str.upper().str.contains('|'.join(exclusion_keywords), na=False)

    # 4. Split the data into two groups
    df_exclusions = df_month[is_exclusion].copy()
    df_base_calculation = df_month[~is_exclusion].copy()

    return df_base_calculation, df_exclusions

def generate_csv(df):
    """Generates a CSV file from the DataFrame."""
    response = HttpResponse(content_type='text/csv')
    response['Content-Disposition'] = 'attachment; filename="base_calculo.csv"'
    # utf-8-sig resolve problemas de acentuação no Excel ao abrir CSV
    df.to_csv(path_or_buf=response, index=False, sep=';', encoding='utf-8-sig')
    return response

def generate_xlsx(df):
    """Generates an Excel (.xlsx) file from the DataFrame."""
    output = io.BytesIO()
    with pd.ExcelWriter(output, engine='xlsxwriter') as writer:
        df.to_excel(writer, index=False, sheet_name='Base_Calculo')
    output.seek(0)
    response = HttpResponse(output, content_type='application/vnd.openxmlformats-officedocument.spreadsheetml.sheet')
    response['Content-Disposition'] = 'attachment; filename="base_calculo.xlsx"'
    return response

def generate_pdf(df):
    """Generates a robust PDF file from the DataFrame."""
    # Create the response object
    response = HttpResponse(content_type='application/pdf')
    response['Content-Disposition'] = 'attachment; filename="base_calculo.pdf"'
    
    # Starts the PDF canvas
    p = canvas.Canvas(response, pagesize=letter)
    y = 750
    
    # header PDF
    p.setFont("Helvetica-Bold", 14)
    p.drawString(100, y, "Relatório Base de Cálculo - Fee Mensal")
    
    y -= 40
    p.setFont("Helvetica-Bold", 10)
    p.drawString(50, y, "Projeto | Rubrica | Valor Líquido")
    p.line(50, y-5, 550, y-5)
    
    y -= 20
    p.setFont("Helvetica", 9)
    
    # Loop through the data with error handling per row
    for _, row in df.iterrows():
        try:
            # We ensure that everything is a string and handle null values (NaN)
            projeto = str(row.get('projeto', 'N/A'))[:20]
            rubrica = str(row.get('rubrica', 'N/A'))[:30]
            valor_num = row.get('valor_liquido', 0)
            valor_texto = f"R$ {float(valor_num):,.2f}"
            
            line = f"{projeto} | {rubrica} | {valor_texto}"
            p.drawString(50, y, line)
            y -= 15
            
            # Page break control
            if y < 50:
                p.showPage()
                y = 750
                p.setFont("Helvetica", 9)
        except Exception as e:
            continue
    p.showPage()
    p.save()
    return response