from django.urls import path
from auditoria.views import *

urlpatterns = [
    path('auditory/',Auditory_View.as_view(), name='auditory'),
]