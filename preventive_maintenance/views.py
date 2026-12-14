from django.shortcuts import render
from preventive_maintenance.serializers import PreventiveSerializer
from preventive_maintenance.models import PreventiveModel
from rest_framework import viewsets
from rest_framework.response import Response
from plant_management.models import PlantManagement
from item_management.models import ItemModel
from celery.schedules import crontab
# from celery.task import periodic_task
import datetime
from django.http import HttpResponse,JsonResponse
from preventive_maintenance.models import TicketModel
from preventive_maintenance.serializers import TicketSerializer
import json
from django.views.decorators.csrf import csrf_exempt
from email.mime.multipart import MIMEMultipart
from email.mime.text import MIMEText
from email.mime.base import MIMEBase
import smtplib

# Create your views here.
class PreventiveViewset(viewsets.ModelViewSet):
    serializer_class = PreventiveSerializer

    def get_queryset(self):
        preventivedata= PreventiveModel.objects.all()
        return preventivedata

    def create(self,request,*args,**kwargs):
        plntname=request.GET["plantname"]
        preventivedata=request.data
        pmtcode = preventivedata["pmt_code"]
        pmtrow = PreventiveModel.objects.all().order_by('pmt_code')
        count=0
        for s in pmtrow:
            if pmtcode == s.pmt_code:
                count+=1
                break

        if count==0:
            new_pmt=PreventiveModel.objects.create(pmt_code=preventivedata["pmt_code"],pmt_tomail=preventivedata["pmt_tomail"]
                                                  ,pmt_ccmail=preventivedata["pmt_ccmail"],pmt_approvermail=preventivedata["pmt_approvermail"]
                                                  ,pmt_subject=preventivedata["pmt_subject"],pmt_priority=preventivedata["pmt_priority"]
                                                  ,pmt_message=preventivedata["pmt_message"],pmt_plant=PlantManagement.objects.get(pmcompanyname=plntname))

            new_pmt.save()
            serializer = PreventiveSerializer(new_pmt)

            return Response(serializer.data)
        else:
            return Response("Data Already Exists")

    def put(self, request):
        plntname=request.GET["plantname"]
        # plntname = request.query_params["plantname"]
        data = request.data
        #GETTING THE ROW TO UPDATE USING THE CODE
        updaterow = PreventiveModel.objects.get(pmt_code=data["pmt_code"])
        #CHANGING THE DATA'S IN THE ROW
        updaterow.pmt_tomail = data["pmt_tomail"]
        updaterow.pmt_plant = PlantManagement.objects.get(pmcompanyname=plntname)
        updaterow.pmt_ccmail = data["pmt_ccmail"]
        updaterow.pmt_approvermail = data["pmt_approvermail"]
        updaterow.pmt_subject = data["pmt_subject"]
        updaterow.pmt_priority = data["pmt_priority"]
        updaterow.pmt_message = data["pmt_message"]
        #SAVING THE CHANGED ROW TO THE DATABASE
        updaterow.save()
        #RETURNING THE SAVED DATA AS A JSON RESPONSE
        serializer = PreventiveSerializer(updaterow)
        return Response(serializer.data)

# @periodic_task(run_every=crontab(hour=6, minute=2,day_of_week="*"))
def CreateTicket():
    # request=""
    #Items data will be checked for once on a day in the given time
    crntdate= datetime.datetime.now()
    crndatestr=crntdate.strftime("%Y-%m-%d")
    rprtdate_5= crntdate+datetime.timedelta(days=5)
    # rprtdate_10= crntdate-datetime.timedelta(days=10)
    rprtdte_5str = rprtdate_5.strftime("%Y-%m-%d")
    # rprtdte_10str = rprtdate_10.strftime("%Y-%m-%d")
    itemdata = ItemModel.objects.filter(wr_expireson__range=[rprtdte_5str,rprtdte_5str])
    # print(itemdata.count())
    if itemdata.count()>=1:
        for data in itemdata:
            print(data.wr_expireson)
            print(type(data.im_name))
            nme = data.im_name
            cmpny = data.im_companyid_id
            new_tkt=TicketModel.objects.create(tkt_eventname=str(nme)
                                               ,tkt_ticketstatus=str("opened")
                                               ,tkt_createdon=str(crndatestr)
                                               ,tkt_status=str("pending")
                                               ,tkt_plant_id=cmpny
                                               )
            new_tkt.save()

    return HttpResponse("data")

@csrf_exempt
def TicketingData(request):
    if request.method =="GET":
        ticketdata = TicketModel.objects.values()
        serializedata = TicketSerializer(ticketdata,many=True)
        return JsonResponse(serializedata.data,safe=False)
    
    elif request.method == "PUT":
        httpdata = json.loads(request.body)
        updaterow = TicketModel.objects.get(tkt_ticketcode=httpdata["tkt_ticketcode"])
        #CHANGING THE DATA'S IN THE ROW
        updaterow.tkt_ticketstatus = httpdata["tkt_status"]
        updaterow.tkt_remarks = httpdata["tkt_remarks"]
        updaterow.save()
        # Serialize the updated item
        serializer = TicketSerializer(updaterow)
        return JsonResponse(serializer.data,safe=False)

def TicketApproved(request,tid):
    if(TicketModel.objects.filter(tkt_id = tid ).exists()):
        TicketModel.objects.filter(tkt_id = tid ).update(tkt_status = 'approved')
    return JsonResponse('Approved', safe=False)

def AddRepair(request):
    return JsonResponse('data', safe=False)