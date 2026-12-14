from django.urls import path
from inhouse_presence import views

urlpatterns = [
    path('',views.inhousePresene),
]