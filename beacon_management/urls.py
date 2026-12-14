from django.urls import path,include
from beacon_management import views, beconcondition
from rest_framework.routers import DefaultRouter

router = DefaultRouter()
router.register('data',views.BeaconViewset,basename='beacon')

urlpatterns =[
    path('',include(router.urls)),
    # path('bcondition/', beconcondition.beaconstatus)
]