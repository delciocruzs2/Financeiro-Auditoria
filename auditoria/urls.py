from django.urls import path
from auditoria.views import *

urlpatterns = [
    path('auditory/',Auditory_View.as_view(), name='auditory'),
    path('clear_auditory/', Clear_Auditory_View.as_view(), name='clear_auditory'),
]