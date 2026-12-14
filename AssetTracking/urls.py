"""AssetTracking URL Configuration

The `urlpatterns` list routes URLs to views. For more information please see:
    https://docs.djangoproject.com/en/3.1/topics/http/urls/
Examples:
Function views
    1. Add an import:  from my_app import views
    2. Add a URL to urlpatterns:  path('', views.home, name='home')
Class-based views
    1. Add an import:  from other_app.views import Home
    2. Add a URL to urlpatterns:  path('', Home.as_view(), name='home')
Including another URLconf
    1. Import the include() function: from django.urls import include, path
    2. Add a URL to urlpatterns:  path('blog/', include('blog.urls'))
"""
from django.contrib import admin
from django.urls import path,include

urlpatterns = [
    path('admin/', admin.site.urls),
    path('',include('plant_management.urls')),
    path('businesslocations/',include('business_locations.urls')),
    path('category/',include('category_management.urls')),
    path('group/',include('group_management.urls')),
    path('status/',include('status_management.urls')),
    path('condition/',include('condition_management.urls')),
    path('reader/',include('reader_management.urls')),
    path('usermanagement/',include('user_management.urls')),
    path('',include('login_validation.urls')),
    path('',include('code_generator.urls')),
    path('beacon/',include('beacon_management.urls')),
    path('item/',include('item_management.urls')),
    path('overview/',include('overview_dashboard.urls')),
    path('asset/',include('asset_dashboard.urls')),
    path('workflow/',include('workflow_dashboard.urls')),
    path('preventive/',include('preventive_maintenance.urls')),
    path('taglocation/',include('tag_locationtracker.urls')),
    path('virtualreport/',include('virtual_reports.urls')),
    path('longdwell/',include('tag_logger.urls')),
    path('instantmail/',include('SendEmail.urls')),
    path('inhousepresence/',include('inhouse_presence.urls')),
    path('invoicecount/',include('Invoice_count.urls')),
    path('dispatchreport/',include('trucktrlydispatch.urls')),
    path('maintenance/',include('maintenance.urls')),
    path('', include('map_view.urls'))
]