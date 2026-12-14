from django.urls import path
from plant_management import views

urlpatterns =[
    path('plantmanagement/data/',views.AddPlant),
    path("readerStatus/", views.reader_status)
]