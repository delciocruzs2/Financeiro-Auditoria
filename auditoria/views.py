from django.shortcuts import render
from django.views import View
from auditoria.forms import Data_Bases_Forms

class HomeView(View):
    def get(self,request) -> render:
        return render(request, template_name='auditoria/base.html')
    
class Data_Bases_View(View):
    def get(self, request) -> render:
        form = Data_Bases_Forms()
        return render(request,'auditoria/database.html', {'form': form})