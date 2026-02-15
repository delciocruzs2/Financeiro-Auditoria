from django.shortcuts import render
from django.views import View

class HomeView(View):
    """View for parent HTML base serves as inheritance for other HTML files."""
    def get(self,request) -> render:
        return render(request, template_name='base.html')