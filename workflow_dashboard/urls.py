from django.urls import path,include
from rest_framework.routers import DefaultRouter
from workflow_dashboard import views
from workflow_dashboard import tasks
router = DefaultRouter()
router.register('dashboard',views.WorkflowViewset,basename='dashboard')

urlpatterns = [
    path('',include(router.urls)),
    path('excel/',tasks.gensendmail,name="LastReport"),
    path('absence/',tasks.AbsenceReport,name="AbsenceReport"),
    path('absencetable/',tasks.AbsenceTable,name="AbsenceTable"),
    path('lastreporttable/',tasks.LastTable,name="LastReportTable"),
    path('lastreportdwnld/',tasks.LastReport,name="LastReportDownload"),
    path('ticketmanagement/', views.ticket_management, name = "TicketManagement")
]