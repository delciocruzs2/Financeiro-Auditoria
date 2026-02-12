from django.shortcuts import render
from django.views import View

class Home(View):
    def get(self,request) -> render:
        return render(request, template_name='auditoria/base.html')