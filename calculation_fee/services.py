import pandas as pd
import io
from django.http import HttpResponse
from reportlab.lib import colors
from reportlab.lib.pagesizes import A4, landscape
from reportlab.platypus import SimpleDocTemplate, Table, TableStyle, Paragraph, Spacer
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle

def process_fee_calculations(df, selected_month):
    """
    Filters data by month and renames columns for consistent template access.
    Returns two DataFrames: one for the taxable base and one for exclusions.
    """
    # 1. Ensure date format and CLEAN invalid dates (NaT)
    df['Dt Apuração'] = pd.to_datetime(df['Dt Apuração'], errors='coerce')
    df = df.dropna(subset=['Dt Apuração']) # Remove lines with NaT dates
    
    # Filter by selected month
    mask_month = df['Dt Apuração'].dt.to_period('M').astype(str) == selected_month
    df_month = df[mask_month].copy()

    # 2. Rename columns to match View and Template logic
    df_month = df_month.rename(columns={
        "Desc. Rubrica": "rubrica",
        "Dt Apuração": "data",
        "Net Value": "valor_liquido",
        "Projeto": "projeto",
        "Histórico": "historico"
    })

    # 3. Define exclusion logic
    exclusion_keywords = ['OVERHEAD', 'ENCARGOS', 'TAXA']
    is_exclusion = df_month['rubrica'].str.upper().str.contains('|'.join(exclusion_keywords), na=False)

    # 4. Split the data
    df_exclusions = df_month[is_exclusion].copy()
    df_base_calculation = df_month[~is_exclusion].copy()

    return df_base_calculation, df_exclusions

def generate_csv(df):
    """Generates a CSV file from the DataFrame."""
    response = HttpResponse(content_type='text/csv')
    response['Content-Disposition'] = 'attachment; filename="base_calculo.csv"'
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

def generate_pdf(df, selected_month, summary, admin_tax):
    """Generates a professional PDF with dynamic title and summary cards."""
    response = HttpResponse(content_type='application/pdf')
    response['Content-Disposition'] = f'attachment; filename="base_calculo_{selected_month}.pdf"'

    # 1. Document configuration
    buffer = io.BytesIO()
    doc = SimpleDocTemplate(
        buffer, 
        pagesize=landscape(A4), 
        rightMargin=20, 
        leftMargin=20, 
        topMargin=20, 
        bottomMargin=20
    )
    elements = []
    styles = getSampleStyleSheet()
    
    # 2. Dynamic Title
    report_title = f"CALCULO DA TAXA ADMINISTRATIVA - {selected_month}"
    title = Paragraph(f"<b>{report_title}</b>", styles['Title'])
    elements.append(title)
    elements.append(Spacer(1, 10))

    # 3. Summary Section (Green Background)
    summary_data = [
        ["TOTAL EXECUTADO", "EXCLUSÕES", "BASE DE CALCULO", f"FEE ({admin_tax}%)"],
        [
            f"R$ {summary['grand_total']:,.2f}", 
            f"R$ {summary['excluded_total']:,.2f}", 
            f"R$ {summary['base_total']:,.2f}", 
            f"R$ {summary['fee_value']:,.2f}"
        ]
    ]
    
    summary_table = Table(summary_data, colWidths=[190, 190, 190, 190])
    summary_style = TableStyle([
        ('BACKGROUND', (0, 0), (-1, -1), colors.green),
        ('TEXTCOLOR', (0, 0), (-1, 0), colors.white),
        ('TEXTCOLOR', (0, 1), (-1, 1), colors.yellow), # Fee highlight
        ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
        ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
        ('FONTSIZE', (0, 0), (-1, 1), 10),
        ('BOTTOMPADDING', (0, 0), (-1, -1), 8),
        ('TOPPADDING', (0, 0), (-1, -1), 8),
    ])
    summary_table.setStyle(summary_style)
    elements.append(summary_table)
    elements.append(Spacer(1, 20))

    # 4. Main Table with Wrap logic
    cell_style = ParagraphStyle(
        'CellStyle',
        parent=styles['Normal'],
        fontSize=7,
        leading=8,
        alignment=1
    )

    data = [["PROJETO", "RUBRICA", "HISTÓRICO", "DATA", "VALOR LÍQUIDO"]]
    for _, row in df.iterrows():
        try:
            data.append([
                Paragraph(str(row.get('projeto', '')), cell_style),
                Paragraph(str(row.get('rubrica', '')), cell_style),
                Paragraph(str(row.get('historico', '')), cell_style),
                Paragraph(row['data'].strftime('%d/%m/%Y') if hasattr(row['data'], 'strftime') else str(row['data']), cell_style),
                Paragraph(f"R$ {float(row.get('valor_liquido', 0)):,.2f}", cell_style)
            ])
        except Exception:
            continue

    table = Table(data, colWidths=[100, 150, 320, 70, 100], repeatRows=1)
    table.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, 0), colors.Color(204/255, 204/255, 209/255)),
        ('TEXTCOLOR', (0, 0), (-1, 0), colors.black),
        ('ALIGN', (0, 0), (-1, 0), 'CENTER'),
        ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
        ('GRID', (0, 0), (-1, -1), 0.5, colors.grey),
        ('VALIGN', (0, 0), (-1, -1), 'MIDDLE'),
        ('ROWBACKGROUNDS', (0, 1), (-1, -1), [colors.white, colors.Color(242/255, 242/255, 242/255)]),
    ]))
    
    elements.append(table)
    doc.build(elements)
    response.write(buffer.getvalue())
    buffer.close()
    return response