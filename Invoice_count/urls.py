from django.urls import path
from Invoice_count import views

urlpatterns = [
    path('',views.invoiceCount)
]