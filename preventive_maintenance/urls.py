from django.urls import path,include
from rest_framework.routers import DefaultRouter
from preventive_maintenance import views

# router = DefaultRouter()
# router.register('maintenance',views.PreventiveViewset,basename='preventivedata')

urlpatterns = [
    # path("",include(router.urls)),
    path("ticket/",views.TicketingData)
    # path('id/(?P<tid>[0-9])/',views.TicketApproved),
    # path('addrepair/',views.AddRepair)
]