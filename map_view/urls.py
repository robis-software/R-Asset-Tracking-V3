from django.urls import path 
from map_view import views

urlpatterns=[
    path('zoneview/',views.mapview,name='map_view')
]