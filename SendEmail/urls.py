from django.urls import path,include
from SendEmail import views


urlpatterns=[
    path('',views.getDataforEmail),
]