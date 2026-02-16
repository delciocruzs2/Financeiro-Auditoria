from django.shortcuts import render, redirect
from django.views import View
from .services import perform_audit_comparison

class Auditory_View(View):
    """
    Renders the audit results by comparing previous and current data from the session.
    """
    def get(self, request):
        # 1. Retrieve the separated data from session
        data_prev = request.session.get('df_previous')
        data_curr = request.session.get('df_current')

        # 2. If data is missing, render the empty page
        if not data_prev or not data_curr:
            return render(request, 'auditoria/auditory.html')

        # 3. Perform the calculation only for discrepancies
        audit_result = perform_audit_comparison(data_prev, data_curr)

        # 4. Prepare context (using the keys your HTML expects)
        context = {
            'discrepancies_count': audit_result['summary']['discrepancies_count'],
            'audit_table': audit_result['results']
        }

        return render(request, 'auditoria/auditory.html', context)