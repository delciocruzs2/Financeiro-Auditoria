from django.urls import path
from calculation_fee.views import Fee_View, Download_Data_View

urlpatterns = [
    path('fee/', Fee_View.as_view(), name='fee'),
    path('fee/download/<str:format_type>/', Download_Data_View.as_view(), name='download_data'),
]