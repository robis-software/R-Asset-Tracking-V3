from django.urls import path,include
from condition_management import views
from rest_framework.routers import DefaultRouter

router = DefaultRouter()
router.register('data',views.ConditionViewset,basename='condition')

urlpatterns =[
    path("",include(router.urls))
]