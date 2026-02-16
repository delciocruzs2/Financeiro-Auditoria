from django.shortcuts import render, redirect
from django.views import View

class HomeView(View):
    """View for parent HTML base serves as inheritance for other HTML files."""
    def get(self,request) -> render:
        return render(request, template_name='base.html')
    
class Clear_View(View):
    """Clears the source data from the session."""
    def post(self, request):
        keys_to_clear = ['df_previous', 'df_current', 'available_months', 'admin_tax']
        for key in keys_to_clear:
            if key in request.session:
                del request.session[key]
        
        return redirect('home')