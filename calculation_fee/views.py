import pandas as pd
from django.shortcuts import render, redirect
from django.views import View
from .services import (
    process_fee_calculations, 
    generate_csv, 
    generate_xlsx, 
    generate_pdf
)

class Fee_View(View):
    """
    Main View for calculating the administrative fee.
    Handles session data retrieval, filtering, and summary calculation.
    """
    def get(self, request):
        # 1. Retrieve data from session
        df_dict = request.session.get('df_current', [])
        available_months = request.session.get('available_months', [])
        admin_tax = request.session.get('admin_tax', 0)
        selected_month = request.GET.get('month')
        
        # Initialize variables
        base_data = []
        excluded_data = []
        summary = {
            'base_total': 0.0, 
            'fee_value': 0.0, 
            'excluded_total': 0.0, 
            'grand_total': 0.0
        }

        # 2. Process data only if period is selected
        if df_dict and selected_month:
            df = pd.DataFrame(df_dict)
            
            # Call service (renames columns to 'valor_liquido' inside)
            df_base, df_excluded = process_fee_calculations(df, selected_month)
            
            # 3. Financial Totals using the new column names
            summary['base_total'] = float(df_base['valor_liquido'].sum())
            summary['excluded_total'] = float(df_excluded['valor_liquido'].sum())
            summary['grand_total'] = summary['base_total'] + summary['excluded_total']
            
            # Calculate the final fee
            summary['fee_value'] = summary['base_total'] * (float(admin_tax) / 100)

            # Convert to dictionary for HTML rendering
            base_data = df_base.to_dict('records')
            excluded_data = df_excluded.to_dict('records')

        # 4. Context for the template
        context = {
            'available_months': available_months,
            'selected_month': selected_month,
            'base_data': base_data,
            'excluded_data': excluded_data,
            'summary': summary,
            'admin_tax': admin_tax,
        }
        
        return render(request, 'calculation_fee/fee.html', context)

class Download_Data_View(View):
    """
    Handles the downloading of filtered ledger data in CSV, XLSX, or PDF.
    """
    def post(self, request, format_type):
        # 1. Retrieve data from session and POST
        df_dict = request.session.get('df_current', [])
        selected_month = request.POST.get('month')

        # 2. Guard clause: if session is empty or month not selected
        if not df_dict or not selected_month:
            return redirect('calculation_fee')

        # 3. Filter data using service
        df = pd.DataFrame(df_dict)
        df_base, _ = process_fee_calculations(df, selected_month)

        # 4. Routing to the specific generator based on the URL parameter
        if format_type == 'csv':
            return generate_csv(df_base)
        elif format_type == 'xlsx':
            return generate_xlsx(df_base)
        elif format_type == 'pdf':
            return generate_pdf(df_base)
            
        return redirect('calculation_fee')