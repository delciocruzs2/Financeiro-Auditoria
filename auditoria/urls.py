from django.urls import path
from auditoria.views import HomeView, Data_Bases_View, Auditory_Result_View

urlpatterns = [
    path('',HomeView.as_view(), name='home'),
    path('database/',Data_Bases_View.as_view(), name='database'),
    path('auditory/',Auditory_Result_View.as_view(), name='auditory'),
]