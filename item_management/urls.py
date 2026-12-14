from django.urls import path,include
from item_management import views
from rest_framework.routers import DefaultRouter
from django.conf.urls.static import static
from AssetTracking import settings

# router = DefaultRouter()
# router.register(r'files',views.FileViewSet,basename="item_management")
# router.register('branddata',views.BrandViewset,basename="brand")
# router.register('warrantydata',views.WarrantyViewset,basename="warranty")

urlpatterns = [
    # path('',include(router.urls)),
    path('pathtracker/',views.path_tracker),
    path('upload/', views.upload_files, name='upload_files'),
    path('edit/', views.edit_files, name = 'edit_files'),
    # path('retrieve/', views.file_retrieve, name = 'display the files'),
    # path('download/', views.download_file, name='download_file'),
    # path('upload/success/', views.upload_success, name='upload_success'),
    path('data/', views.item_data),
    # path('upload/', views.item_data, name='upload_view'),
] + static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)

# if settings.DEBUG:    path('retrieve/', views.serve_file, name='retrive_files'),

urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
