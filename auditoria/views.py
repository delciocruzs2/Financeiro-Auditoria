from django.shortcuts import render, redirect
from django.views import View
from auditoria.services import process_full_audit
    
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