from __future__ import absolute_import, unicode_literals
from django.shortcuts import render
from rest_framework import viewsets
from status_management.models import StatusModel
from workflow_dashboard.serializers import WorkflowSerializer, TicketSerializer
from workflow_dashboard.models import WorkflowModel, TicketModel
from rest_framework.response import Response
from django.http.response import JsonResponse
from condition_management.models import ConditionModel
from item_management.models import ItemModel
from category_management.models import CategoryModel
from plant_management.models import PlantManagement
from django_celery_beat.models import PeriodicTask, CrontabSchedule
import json
from celery import Celery
# from celery import task
import datetime
from django.views.decorators.csrf import csrf_exempt

# Create your views here.
class WorkflowViewset(viewsets.ModelViewSet):
    serializer_class = WorkflowSerializer
    def get_queryset(self):
        wrkflw = WorkflowModel.objects.all().order_by('-wfid')
        # LastReport("data")
        return wrkflw
    
    def create(self,request,*args,**kwargs):
        wrkflw = request.data
        plntname=request.GET['plantname']
        #Getting the Workflow Code
        wrkflwcode = wrkflw["wfeventcode"]
        statusrow = WorkflowModel.objects.all().order_by('wfeventcode')
        count=0
        for s in statusrow:
            if wrkflwcode == s.wfeventcode:
                count+=1
                break
        if count==0:
            # print(chngd)
            # print(StatusModel.objects.get(st_id=wrkflw["sstatus"]))
            #Getting Status ID
            # try:
            #     statusid=StatusModel.objects.get(st_id=wrkflw["sstatus"])
            # except:
            #     statusid=wrkflw["sstatus"]
            #Getting Condition ID
            # try:
            #     conditionid=ConditionModel.objects.get(cdn_id=wrkflw["scondition"])
            # except:
            #     conditionid=wrkflw["scondition"]
            #Getting Category ID
            # try:
            #     categoryid=CategoryModel.objects.get(cm_id=wrkflw["scategory"])
            # except:
            #     categoryid=wrkflw["scategory"]
            #Getting Item ID
            # try:
            #     itemid=ItemModel.objects.get(im_id=wrkflw["sitem"])
            # except:
            #     itemid=wrkflw["sitem"]
            new_status=WorkflowModel.objects.create(wfeventcode=wrkflw["wfeventcode"]
                                                    ,wfeventname=wrkflw["wfeventname"]
                                                    # wfeventgroup=wrkflw["wfeventgroup"]
                                                    ,wfresetinterval=wrkflw["wfresetinterval"]
                                                    # wfpriority=wrkflw["wfpriority"]
                                                    # ,wfactive=wrkflw["wfactive"],
                                                    ,wfdescription=wrkflw["wfdescription"]
                                                    # ,wfalertmessage=wrkflw["wfalertmessage"],
                                                    # ,wfcorrectmessage=wrkflw["wfcorrectmessage"]
                                                    ,wfcreatedon=wrkflw["wfcreatedon"],
                                                    wfcreatedby=wrkflw["wfcreatedby"]
                                                    ,wfmodifiedon=wrkflw["wfmodifiedon"],
                                                    wfmodifiedby=wrkflw["wfmodifiedby"],
                                                    # ,sstatus=statusid
                                                    # ,scondition=conditionid
                                                    # ,scategory=categoryid
                                                    # ,sitem=itemid
                                                    # ,sclassification = wrkflw["sclassification"]
                                                    # ,wfdays=wrkflw["wfdays"]
                                                    # ,wfmins=wrkflw["wfmins"],
                                                    # wfhrs=wrkflw["wfhrs"],
                                                    atoemail=wrkflw["atoemail"],
                                                    # ,accmail=wrkflw["accmail"],
                                                    asubject=wrkflw["asubject"],
                                                    # apriority=wrkflw["apriority"]
                                                    amessage=wrkflw["amessage"],
                                                    stime=wrkflw["stime"],
                                                    schedule_days=wrkflw["schedule_days"]
                                                    ,wfplantname=PlantManagement.objects.get(pmcompanyname=plntname)
                                                    # ,rmeacht=wrkflw["rmeacht"],wftype=wrkflw["wftype"]
                                                    )
            new_status.save()

            if wrkflw["wfresetinterval"]==0:
                time = wrkflw["stime"]
                tmesplt = time.split(":")
                taskname = wrkflw["wfeventname"]
                daynme = wrkflw["schedule_days"]
                # print("daynme")
                strday=""
                for i in daynme:
                    strday=i+","+strday
                chngd=""
                for i in range(len(strday)-1):
                    chngd=chngd+strday[i]
                # print(chngd)
                schedule, _ = CrontabSchedule.objects.get_or_create(
                    hour=tmesplt[0],
                    minute=tmesplt[1],
                    day_of_week=chngd,
                    day_of_month='*',
                    month_of_year='*',
                    timezone='Asia/Kolkata'
                )
            elif wrkflw["wfresetinterval"]!=0:
                resetval=wrkflw["wfresetinterval"]
                schedule, _ = CrontabSchedule.objects.get_or_create(
                    hour='*',
                    minute='*/'+str(resetval),
                    day_of_week='*',
                    day_of_month='*',
                    month_of_year='*',
                    timezone='Asia/Kolkata'
                )

            PeriodicTask.objects.create(
                crontab=schedule,
                name=wrkflw["wfeventcode"],
                task='workflow_dashboard.tasks.gensendmail',
                kwargs=json.dumps({"wfeventcode":wrkflw["wfeventcode"]}),
            )
            serializer = WorkflowSerializer(new_status)
            return Response(serializer.data)
        else:
            return Response("Data Already Exists")

    def put(self, request):
        plntname=request.GET["plantname"]
        # plntname = request.query_params["plantname"]
        data = request.data
        #GETTING THE ROW TO UPDATE USING THE CODE
        updaterow = WorkflowModel.objects.get(wfeventcode=data["wfeventcode"])
        
        #CHANGING THE DATA'S IN THE ROW
        updaterow.wfeventcode = data["wfeventcode"]
        updaterow.wfeventname = data["wfeventname"]
        # updaterow.wfeventgroup = data["wfeventgroup"]
        updaterow.wfresetinterval = data["wfresetinterval"]
        # updaterow.wfpriority = data["wfpriority"]
        # updaterow.wfactive = data["wfactive"]
        updaterow.wfdescription = data["wfdescription"]
        # updaterow.wfalertmessage = data["wfalertmessage"]
        # updaterow.wfcorrectmessage = data["wfcorrectmessage"]
        updaterow.wfcreatedon = data["wfcreatedon"]
        updaterow.wfcreatedby = data["wfcreatedby"]
        updaterow.wfmodifiedon = data["wfmodifiedon"]
        updaterow.wfmodifiedby = data["wfmodifiedby"]
        # updaterow.sstatus_id = data["sstatus"]
        # updaterow.scondition_id = data["scondition"]
        # updaterow.scategory_id = data["scategory"]
        # updaterow.sitem_id = data["sitem"]
        # updaterow.sclassification = data["sclassification"]
        # updaterow.wfdays = data["wfdays"]
        # updaterow.wfmins = data["wfmins"]
        # updaterow.wfhrs = data["wfhrs"]
        updaterow.atoemail = data["atoemail"]
        # updaterow.accmail = data["accmail"]
        # updaterow.apriority = data["apriority"]
        updaterow.amessage = data["amessage"]
        updaterow.stime = data["stime"]
        updaterow.schedule_days = data["schedule_days"]
        # updaterow.rmeacht = data["rmeacht"]
        # updaterow.wftype = data["wftype"]
    
        #SAVING THE CHANGED ROW TO THE DATABASE
        updaterow.save()
        #RETURNING THE SAVED DATA AS A JSON RESPONSE
        serializer = WorkflowSerializer(updaterow)
        return Response(serializer.data)
    
    def delete(self, request):
        plntname=request.GET["plantname"]
        data = request.data
        updaterow = WorkflowModel.objects.filter(wfeventcode = data['code']).delete()
        delterow = PeriodicTask.objects.filter(name = data['code']).delete()
        return Response("Data Successfully Deleted")
    
#-----------------------------------------------------------------------------------------------------------
def catwise(plantid,catid,InwardReaders,OutwardReaders):
    #Current Date
    crntdte = datetime.datetime.now()
    # strcrnt = crntdte.strftime("%Y-%m-%d %H:%M")
    strcrnt = crntdte.strftime("%Y-%m-%d")
    #print(strcrnt)

    #Sub date 1 from current date
    crntto1 = crntdte-datetime.timedelta(days=1)
    strcrntto1 = crntto1.strftime("%Y-%m-%d")

    #Sub date 2 from current date
    crntto2 = crntdte-datetime.timedelta(days=2)
    strcrntto2 = crntto2.strftime("%Y-%m-%d")
    #Date 3 from current
    crntto3 = crntdte-datetime.timedelta(days=3)
    strcrntto3 = crntto3.strftime("%Y-%m-%d")
    str3yr = crntto3.strftime("%Y")
    str3mnth = crntto3.strftime("%m")
    str3date = crntto3.strftime("%d")
    #print(strcrntto3)
    #Sub date 4 from current date
    crntto4 = crntdte-datetime.timedelta(days=4)
    strcrntto4 = crntto4.strftime("%Y-%m-%d")
    #Date 10 from current
    crntto10 = crntdte-datetime.timedelta(days=10)
    strcrntto10 = crntto10.strftime("%Y-%m-%d")
    #print(strcrntto10)
    #Date 30 from Current
    crntto30 = crntdte-datetime.timedelta(days=30)
    strcrntto30 = crntto30.strftime("%Y-%m-%d")
    #print(strcrntto30)
    #Hence Absence is only for Outward Trolley's commenting InWard Reader
    
    incount=0
    for zone in InwardReaders:
        zoneid=zone["bg_zoneid_id"]
        initemdata = ItemModel.objects.filter(im_companyid_id=plantid,im_zonecurrentid_id=zoneid,im_categoryid_id=catid).values('im_name','im_lastupdated').count()
        # indata = ItemModel.objects.filter(im_companyid_id=plantid,im_zonecurrentid_id=zoneid,im_categoryid_id=catid).values('im_name','im_lastupdated')
        # #print(indata)
        # less3incount = ItemModel.objects.filter(im_companyid_id=plantid,im_zonecurrentid_id=zoneid,im_categoryid_id=catid,im_lastupdated__range=[strcrntto3,strcrntto3]).count()
        # btw3to10in = ItemModel.objects.filter(im_companyid_id=plantid,im_zonecurrentid_id=zoneid,im_categoryid_id=catid,im_lastupdated__range=[strcrntto10,strcrntto3]).count()
        # btw10to30in = ItemModel.objects.filter(im_companyid_id=plantid,im_zonecurrentid_id=zoneid,im_categoryid_id=catid,im_lastupdated__range=[strcrntto30,strcrntto10]).count()
        incount+=initemdata
        # inbw1to3Tot+=less3incount
        # inbw3to10Tot+=btw3to10in
        # inbw10to30Tot+=btw10to30in
    # #print(incount,inbw1to3Tot,inbw3to10Tot,inbw10to30Tot)
    #OutwardZonesData
    # #print(incount)
    outcount=0
    outbw0to1Tot=0
    outbw1to3Tot=0
    outbw3to10Tot=0
    outbw10to30Tot=0
    outgte30Tot=0
    for zone in OutwardReaders:
        zoneid=zone["bg_zoneid_id"]
        outitemdata = ItemModel.objects.filter(im_companyid_id=plantid,im_zonecurrentid_id=zoneid,im_categoryid_id=catid).values('im_name','im_lastupdated').count()
        # less3outcount = ItemModel.objects.filter(im_companyid_id=plantid,im_zonecurrentid_id=zoneid,im_categoryid_id=catid
        #                                                                             ,im_lastupdated__year=str3yr
        #                                                                             ,im_lastupdated__month=str3mnth
        #                                                                             ,im_lastupdated__day=str3date).count()
        
        #Getting count and data of less than 3 days
        less1out = ItemModel.objects.filter(im_companyid_id=plantid,im_zonecurrentid_id=zoneid,im_categoryid_id=catid
                                                                                    ,im_lastupdated__range=[strcrntto1,strcrnt])
        less1outcount=less1out.count()
        
        #Getting count and data of less than 3 days
        less3out = ItemModel.objects.filter(im_companyid_id=plantid,im_zonecurrentid_id=zoneid,im_categoryid_id=catid
                                                                                    ,im_lastupdated__range=[strcrntto3,strcrntto1])
        less3outcount=less3out.count()
        #print(less3outcount)
        #Count and data between 3 to 10 days
        btw3to10out_data = ItemModel.objects.filter(im_companyid_id=plantid,im_zonecurrentid_id=zoneid,im_categoryid_id=catid,im_lastupdated__range=[strcrntto10,strcrntto3])
        btw3to10out=btw3to10out_data.count()
        #Count and data between 10 to 30 days
        btw10to30out_data = ItemModel.objects.filter(im_companyid_id=plantid,im_zonecurrentid_id=zoneid,im_categoryid_id=catid,im_lastupdated__range=[strcrntto30,strcrntto10])
        btw10to30out=btw10to30out_data.count()
        #Count and data greater than 30 days
        greater30out_data = ItemModel.objects.filter(im_companyid_id=plantid,im_zonecurrentid_id=zoneid,im_categoryid_id=catid,im_lastupdated__lte=strcrntto30)
        greater30out=greater30out_data.count()
        outcount+=outitemdata
        outbw0to1Tot+=less1outcount
        outbw1to3Tot+=less3outcount
        outbw3to10Tot+=btw3to10out
        outbw10to30Tot+=btw10to30out
        outgte30Tot+=greater30out

    Totbw0to1 = outbw0to1Tot
    Totbw1to3 = outbw1to3Tot
    Totbw3to10 = outbw3to10Tot
    Totbw10to30 = outbw10to30Tot
    Totout30 = outgte30Tot
    return incount,outcount,Totbw0to1,Totbw1to3,Totbw3to10,Totbw10to30,Totout30,less1out,less3out,btw3to10out_data,btw10to30out_data,greater30out_data

############################################### Ticket Management ##################################################
@csrf_exempt
def ticket_management(request):
    if request.method == 'GET':
        userdata=TicketModel.objects.all().order_by('tm_id')
        userdataserializer=TicketSerializer(userdata,many=True)
        return JsonResponse(userdataserializer.data, safe =False)

    if request.method == 'POST':
        itemdata = json.loads(request.body)
        ticket_code = itemdata['tm_code']
        if TicketModel.objects.filter(tm_code = ticket_code).exists():
            return JsonResponse ( "The Ticket ID is Already Existis", safe = False)
        else:
            new_item = TicketModel.objects.create(tm_code = itemdata["tm_code"],
                                                  tm_description =  itemdata["tm_description"],
                                                  tm_createdon = itemdata["tm_createdon"],
                                                  tm_createdby = itemdata["tm_createdby"],
                                                  tm_status    = itemdata["tm_status"],
                                                  tm_modifiedby = itemdata["tm_modifiedby"]
                                                )
            new_item.save()
            serializer = TicketSerializer(new_item)
            return JsonResponse(serializer.data, safe = False)

    if  request.method == 'PUT':
        itemdata = json.loads(request.body)
        updaterow = TicketModel.objects.filter(tm_code = itemdata['tm_code']).update(
                                                            tm_description = itemdata["tm_description"],
                                                            tm_createdon   = itemdata["tm_createdon"],
                                                            tm_createdby   = itemdata["tm_createdby"],
                                                            tm_status      = itemdata["tm_status"],
                                                            tm_modifiedby  = itemdata["tm_modifiedby"])

    if request.method == 'DELETE':
        itemdata = json.loads(request.body)
        updaterow = TicketModel.objects.filter(tm_code = itemdata['tm_code']).delete()
        return JsonResponse("Data Successfully Deleted", safe = False)

############################################### Ticket Management Table #######################################
