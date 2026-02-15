from django.shortcuts import render
from django.views import View

class Fee_View(View):
    def get(self, request) -> render:
        return render(request,'fee.html')
