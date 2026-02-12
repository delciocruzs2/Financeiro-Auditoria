from django.urls import path
from auditoria.views import Home

urlpatterns = [
    path('',Home.as_view(), name='home'),
]