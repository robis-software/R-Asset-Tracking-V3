from django.urls import path,include
from user_management import views
from rest_framework.routers import DefaultRouter
from user_management import views

router = DefaultRouter()
router.register('data',views.UserViewset,basename='userdata')

urlpatterns=[
    path('',include(router.urls)),
    path('forgetpassword/',views.EmailReset),
    path('resetpassword/',views.PasswdVerify),
]