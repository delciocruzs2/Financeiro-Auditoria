from django.shortcuts import render, redirect
from django.views import View
from auditoria.forms import Data_Bases_Forms
from auditoria.services import process_full_audit

class HomeView(View):
    """View for parent HTML base serves as inheritance for other HTML files."""
    def get(self,request) -> render:
        return render(request, template_name='auditoria/base.html')
    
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
        return render(request,'auditoria/database.html', {'form': form})
    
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

        return render(request, 'auditoria/database.html', {'form': form})
    
class Auditory_View(View):
    """
    Renders the audit results on the auditory.html template.

    Methods:
        GET: Retrieves the processed data from the session. If data exists, 
              it renders the results; otherwise, it displays the audit page 
              without data.
    """
    def get(self, request):
        # Retrieves session data.
        result = request.session.get('result_auditory')

        # Redirect at auditory.html.
        if not result:
            return render(request, 'auditoria/auditory.html')

        # Renders the audit page with the data.
        return render(request, 'auditoria/auditory.html', {'dados': result})
    
class Clear_Auditory_View(View):
    """Clear the session and delete the current audit."""
    def post(self, request):
        # Exact key name defined in the Data_Bases_View post.
        if 'result_auditory' in request.session:
            del request.session['result_auditory']
        
        # Redirect to'auditory.html'
        return redirect('auditory')