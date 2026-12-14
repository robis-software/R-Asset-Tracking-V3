from django.urls import path,include
from category_management import views
from rest_framework.routers import DefaultRouter

router = DefaultRouter()
router.register('data',views.CategoryViewset,basename='category')

urlpatterns =[
    path("",include(router.urls))
]