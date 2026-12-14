from django.urls import path,include
from reader_management import views
from rest_framework.routers import DefaultRouter

router=DefaultRouter()
router.register('data',views.ReaderViewset,basename='readerdata')

urlpatterns =[
    path('',include(router.urls))
]