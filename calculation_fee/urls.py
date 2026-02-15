from django.urls import path
from calculation_fee.views import Fee_View

urlpatterns = [
    path('fee/', Fee_View.as_view(), name='fee'),
]