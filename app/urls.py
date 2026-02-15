from django.contrib import admin
from django.urls import path, include
from app.views import HomeView

urlpatterns = [
    path('financeiro/home/', HomeView.as_view(), name='home'),
    path('financeiro/', include('auditoria.urls')),
    path('financeiro/', include('data_base.urls')),
    path('financeiro/', include('calculation_fee.urls')),
]
