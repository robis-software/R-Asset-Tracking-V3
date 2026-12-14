from django.urls import path
from code_generator import views

urlpatterns=[
    path('grpcode/',views.grpcode),
    path('cdncode/',views.cndncode),
    path('cccode/',views.catgrycode),
    path('locationcode/',views.locationcode),
    path('sitecode/',views.sitecode),
    path('areacode/',views.areacode),
    path('zonecode/',views.zonecode),
    path('rdrcode/',views.readercode),
    path('stcode/',views.statuscode),
    path('uscode/',views.usercode),
    path('beaconcode/',views.beaconcode),
    path('itemcode/',views.itemcode),
    path('wfcode/',views.wfcode),
    path('pmtcode/',views.pmtcode),
    path('ticket/', views.ticketcode),
    # path('plntcode/')
]