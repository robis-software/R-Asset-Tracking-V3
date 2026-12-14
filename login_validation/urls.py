from django.urls import path 
from login_validation import views

urlpatterns=[
    path('loginvalidation/',views.validateuser,name='login_validation'),
    # path('api/validate-session', views.validate_session, name='validate_session'),
]