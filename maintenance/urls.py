from django.urls import path,include
from maintenance import views , daily_report , yer_mon
from rest_framework.routers import DefaultRouter

router = DefaultRouter()
router.register('data',views.MaintenanceViewset,basename='maintenance')
# router.register('id',views.Category_Maintenance,basename='maintenance')

urlpatterns =[
    path('',include(router.urls)),
    path('id/',views.id_name),
    path('mntreport/',daily_report.mnt_report),
    path('ymreport/',yer_mon.sendmail)
]