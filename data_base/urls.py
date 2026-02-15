from django.urls import path
from data_base.views import Data_Bases_View

urlpatterns = [
    path('database/',Data_Bases_View.as_view(), name='database'),
]