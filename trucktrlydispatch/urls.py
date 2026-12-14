from django.urls import path
from trucktrlydispatch import views

urlpatterns = [
    path('',views.truckbasedtrolleyout),
]