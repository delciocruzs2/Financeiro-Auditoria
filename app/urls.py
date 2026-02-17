from django.contrib import admin
from django.urls import path, include
from app.views import HomeView, Clear_View

urlpatterns = [
    path('admin/', admin.site.urls), # Boa prática manter o admin
    path('financeiro/home/', HomeView.as_view(), name='home'),
    path('financeiro/clear_auditory/', Clear_View.as_view(), name='clear_auditory'),
    path('financeiro/', include('auditoria.urls')),
    path('financeiro/', include('data_base.urls')),
    path('financeiro/', include('calculation_fee.urls')),
]