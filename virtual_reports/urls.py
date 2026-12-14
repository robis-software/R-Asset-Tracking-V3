from django.urls import path,include
from virtual_reports import views, hurlyreport, monthlyreport
from rest_framework.routers import DefaultRouter

# router=DefaultRouter()
# router.register('carddata',views.CardViewset,basename='cardata')

urlpatterns = [
    path('inout/',views.InOutReport),
    path('movementsperlocation/',views.MovementsPerLocation),
    path('dwelltime/',views.DwellTime),
    path('assetavailability/',views.AssetAvailability),
    path("hourlyreport/", hurlyreport.hrlyreport),
    path("montlyreport/", monthlyreport.monthly_report),
    path('unitname/', monthlyreport.unit_name),
    path('weekwise/', views.weekly_wise),
    path('outwards/', views.monthly_outwards),
    path('mplcount/', views.movement_countdetails)
]