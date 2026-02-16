import pandas as pd
from django.shortcuts import render, redirect
from django.views import View
from data_base.forms import Data_Bases_Forms
from .services import load_ledger_normalized 

class Data_Bases_View(View):
    """
    Central View for database file uploads and normalization.
    Processes files and stores them in the session for audit and fee calculations.
    """
    def get(self, request):
        form = Data_Bases_Forms()
        return render(request, 'data_base/database.html', {'form': form})
    
    def post(self, request):
        form = Data_Bases_Forms(request.POST, request.FILES)

        if form.is_valid():
            # Get files and tax rate from form
            file_previous = request.FILES.get('previous_file')
            file_current = request.FILES.get('current_file')
            tax_rate = form.cleaned_data['tax_adm']

            # Normalize ledger data using service layer
            df_previous = load_ledger_normalized(file_previous)
            df_current = load_ledger_normalized(file_current)

            if df_previous is not None and df_current is not None:
                # Extract unique YYYY-MM periods for filtering
                available_months = sorted(
                    pd.to_datetime(df_current["Dt Apuração"]).dt.to_period("M").astype(str).unique(),
                    reverse=True
                )
                
                # Save processed data to session as dictionaries
                request.session['available_months'] = available_months
                request.session['admin_tax'] = float(tax_rate)
                request.session['df_previous'] = df_previous.to_dict('records')
                request.session['df_current'] = df_current.to_dict('records')

                print("===== DEBUG: DATA STORED SUCCESSFULLY =====")
                return redirect('auditory') 
            else:
                # Handle column mismatch or processing errors
                form.add_error(None, "Error processing files. Please check column names and formats.")

        return render(request, 'data_base/database.html', {'form': form})