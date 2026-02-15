from django.urls import path
from auditoria.views import *

urlpatterns = [
    path('',HomeView.as_view(), name='home'),
    path('database/',Data_Bases_View.as_view(), name='database'),
    path('auditory/',Auditory_View.as_view(), name='auditory'),
    path('clear_auditory/', Clear_Auditory_View.as_view(), name='clear_auditory'),
]