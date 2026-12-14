from django.urls import path
from asset_dashboard import views

urlpatterns = [
    path('dashboard/',views.assetdata,name="assetdata"),
    path('status/',views.statuschart,name="assetdata")
]