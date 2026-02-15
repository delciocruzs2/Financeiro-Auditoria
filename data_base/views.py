from django.shortcuts import render,redirect
from data_base.forms import Data_Bases_Forms
from django.views import View
#apagar depois
from auditoria.services import *

class Data_Bases_View(View):
    """
    Handles database file uploads for FEE auditing.

    Methods:
        GET: Renders the upload form (database.html).
        POST: Receives user-uploaded files, passes them to services.py for processing, 
              and creates a session to store the treated audit data.
    """
    def get(self, request) -> render:
        form = Data_Bases_Forms()
        return render(request,'data_base/database.html', {'form': form})
    
    def post(self, request):
        # Instantiate the form with the files (request.FILES)
        form = Data_Bases_Forms(request.POST, request.FILES)

        if form.is_valid():
            # Collects validated data.
            file_previous = request.FILES.get('previous_file')
            file_current = request.FILES.get('current_file')
            tax = form.cleaned_data['tax_adm']

            # It performs the "heavy lifting" in services.py.
            result = process_full_audit(file_previous, file_current, tax)

            # Saves the result in the session (temporary browser memory).
            request.session['result_auditory'] = result

            # Redirects the user to the Audit tab URL
            # Make sure the 'name' in your urls.py is 'audit'
            return redirect('auditory') 

        return render(request, 'data_base/database.html', {'form': form})