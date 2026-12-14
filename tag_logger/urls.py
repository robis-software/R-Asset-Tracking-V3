from django.urls import path,include
from tag_logger import views
from rest_framework.routers import DefaultRouter

# router=DefaultRouter()
# router.register('carddata',views.CardViewset,basename='cardata')

urlpatterns =[
    path('lditems/',views.LongDwell)
]