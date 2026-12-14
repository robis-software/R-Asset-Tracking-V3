from django.urls import path,include
from django.db.models import base
from status_management import views
from rest_framework.routers import DefaultRouter

router = DefaultRouter()
router.register('data',views.StatusViewset,basename='status')
urlpatterns =[
    path('',include(router.urls))
]