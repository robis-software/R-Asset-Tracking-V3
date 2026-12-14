from django.urls import path,include
from business_locations import views
from rest_framework.routers import DefaultRouter

router = DefaultRouter()
router.register('locationtype',views.LocationViewset,basename="location")
router.register('site',views.SiteViewset,basename="site")
router.register('area',views.AreaViewset,basename="area")
router.register('zone',views.ZoneViewset,basename="zone")

urlpatterns =[
    path('',include(router.urls)),
    # path('sitedata/',views.sitedata),
    # path('areadata/',views.areadata),
    # path('zonedata/',views.zonedata)
]