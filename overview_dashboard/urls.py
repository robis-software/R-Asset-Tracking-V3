from django.urls import path,include
from overview_dashboard import views
from rest_framework.routers import DefaultRouter

# router=DefaultRouter()
# router.register('carddata',views.CardViewset,basename='cardata')

urlpatterns = [
    path('dashboard/',views.overviewdata),
    path("vendordetails/", views.vendor_wise),
    path("categorytotal/", views.category_name),
    path("assets_count/", views.assets_count),
    path("categorytotalcount/", views.category_namecount),
]