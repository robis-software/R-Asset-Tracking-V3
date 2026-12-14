from django.urls import path,include
from group_management import views
from rest_framework.routers import DefaultRouter

router = DefaultRouter()
router.register('data',views.GroupViewset,basename='groupdata')
urlpatterns = [
    path("",include(router.urls))
]