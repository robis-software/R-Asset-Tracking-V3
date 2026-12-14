from django.urls import path,include
from tag_locationtracker import views
from rest_framework.routers import DefaultRouter

# router=DefaultRouter()
# router.register('carddata',views.CardViewset,basename='cardata')

urlpatterns =[
    path('pathtracking/',views.PathTracker)
]