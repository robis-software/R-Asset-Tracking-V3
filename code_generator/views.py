from django.shortcuts import render
from django.http.response import JsonResponse
from business_locations.models import LocationType,SiteConfiguration,AreaConfiguration,ZoneConfiguration
from category_management.models import CategoryModel
from condition_management.models import ConditionModel
from group_management.models import GroupModel
from reader_management.models import ReaderModel
from status_management.models import StatusModel
from user_management.models import AddUser
from plant_management.models import PlantManagement
from item_management.models import ItemModel
from beacon_management.models import BeaconModel
from workflow_dashboard.models import WorkflowModel, TicketModel
from preventive_maintenance.models import PreventiveModel

# Create your views here.
def locationcode(request):
    if request.method == "GET":
        sortedrow=LocationType.objects.order_by('lc_code')
        grtrcode=0
        for i in sortedrow:
            data=i.lc_code
            split=data.split("_")
            code=int(split[1])
            if code>grtrcode:
                grtrcode=code
        # print(grtrcode)
        generatedcode="LOCATION_"+str(grtrcode+1)
        # print(generatedcode)
        my_dict={"lc_code":generatedcode}
    return JsonResponse(my_dict,safe=False)

def sitecode(request):
    if request.method == "GET":
        sortedrow=SiteConfiguration.objects.order_by('sc_code')
        grtrcode=0
        for i in sortedrow:
            data=i.sc_code
            split=data.split("_")
            code=int(split[1])
            if code>grtrcode:
                grtrcode=code
        # print(grtrcode)
        generatedcode="SITE_"+str(grtrcode+1)
        # print(generatedcode)
        my_dict={"sc_code":generatedcode}
    return JsonResponse(my_dict,safe=False)

def areacode(request):
    if request.method == "GET":
        sortedrow=AreaConfiguration.objects.order_by('ar_code')
        grtrcode=0
        for i in sortedrow:
            data=i.ar_code
            split=data.split("_")
            code=int(split[1])
            if code>grtrcode:
                grtrcode=code
        # print(grtrcode)
        generatedcode="AREA_"+str(grtrcode+1)
        # print(generatedcode)
        my_dict={"ar_code":generatedcode}
    return JsonResponse(my_dict,safe=False)

def zonecode(request):
    if request.method == "GET":
        sortedrow=ZoneConfiguration.objects.order_by('zn_code')
        grtrcode=0
        for i in sortedrow:
            data=i.zn_code
            split=data.split("_")
            code=int(split[1])
            if code>grtrcode:
                grtrcode=code
        # print(grtrcode)
        generatedcode="ZONE_"+str(grtrcode+1)
        # print(generatedcode)
        my_dict={"zn_code":generatedcode}
    return JsonResponse(my_dict,safe=False)

def catgrycode(request):
    if request.method == "GET":
        sortedrow=CategoryModel.objects.order_by('cm_code')
        grtrcode=0
        for i in sortedrow:
            data=i.cm_code
            split=data.split("_")
            code=int(split[1])
            if code>grtrcode:
                grtrcode=code
        # print(grtrcode)
        generatedcode="CATEGORY_"+str(grtrcode+1)
        # print(generatedcode)
        my_dict={"cm_code":generatedcode}
    return JsonResponse(my_dict,safe=False)

def cndncode(request):
    if request.method == "GET":
        sortedrow=ConditionModel.objects.order_by('cdn_code')
        grtrcode=0
        for i in sortedrow:
            data=i.cdn_code
            split=data.split("_")
            code=int(split[1])
            if code>grtrcode:
                grtrcode=code
        # print(grtrcode)
        generatedcode="CONDITION_"+str(grtrcode+1)
        # print(generatedcode)
        my_dict={"cdn_code":generatedcode}
    return JsonResponse(my_dict,safe=False)

def grpcode(request):
    if request.method == "GET":
        sortedrow=GroupModel.objects.order_by('gr_code')
        grtrcode=0
        for i in sortedrow:
            data=i.gr_code
            split=data.split("_")
            code=int(split[1])
            if code>grtrcode:
                grtrcode=code
        # print(grtrcode)
        generatedcode="GROUP_"+str(grtrcode+1)
        # print(generatedcode)
        my_dict={"gr_code":generatedcode}
    return JsonResponse(my_dict,safe=False)

def readercode(request):
    if request.method == "GET":
        sortedrow=ReaderModel.objects.order_by('bg_code')
        grtrcode=0
        for i in sortedrow:
            data=i.bg_code
            split=data.split("_")
            code=int(split[1])
            if code>grtrcode:
                grtrcode=code
        # print(grtrcode)
        generatedcode="GATEWAY_"+str(grtrcode+1)
        # print(generatedcode)
        my_dict={"bg_code":generatedcode}
    return JsonResponse(my_dict,safe=False)

def statuscode(request):
    if request.method == "GET":
        sortedrow=StatusModel.objects.order_by('st_code')
        grtrcode=0
        for i in sortedrow:
            data=i.st_code
            split=data.split("_")
            code=int(split[1])
            if code>grtrcode:
                grtrcode=code
        # print(grtrcode)
        generatedcode="STATUS_"+str(grtrcode+1)
        # print(generatedcode)
        my_dict={"st_code":generatedcode}
    return JsonResponse(my_dict,safe=False)

def usercode(request):
    if request.method == "GET":
        #LOGIC TO GET THE METER CODE
        userrow=AddUser.objects.order_by('udusercode')
        grtrcode=0
        for i in userrow:
            data=i.udusercode
            split=data.split("_")
            code=int(split[1])
            if code>grtrcode:
                grtrcode=code
        # print(grtrcode)
        generatedcode="USER_"+str(grtrcode+1)
        # print(generatedcode)
        # LOGIC TO GET THE METER GROUP
        plantrow=PlantManagement.objects.all()
        plantname=[]
        for instance in plantrow:
            # print(instance.amaplantname)
            plntmdfd={"plantname":instance.pmcompanyname}
            plantname.append(plntmdfd)
        # print(mtrgrpname)
        my_dict={"udusercode":generatedcode,"udplant":plantname}
        return JsonResponse(my_dict,safe=False)

def beaconcode(request):
    if request.method == "GET":
        sortedrow=BeaconModel.objects.order_by('bcn_id').order_by('bcn_id')
        # print(sortedrow.bcn_code)
        grtrcode = 0
        for i in sortedrow:
            data=i.bcn_code
            # print(data)
            split=data.split("_")
            code=int(split[1])
            if code>grtrcode:
                grtrcode=code
        # print(grtrcode)
        generatedcode="BEACON_"+str(grtrcode+1)
        # print(generatedcode)
        my_dict={"bcn_code":generatedcode}
    return JsonResponse(my_dict,safe=False)

# def beaconcode(request):
#     if request.method == "GET":
#         sortedrow=BeaconModel.objects.order_by('bcn_code')
#         grtrcode=0
#         for i in sortedrow:
#             data=i.bcn_code
#             split=data.split("_")
#             code=int(split[1])
#             if code>grtrcode:
#                 grtrcode=code
#         # print(grtrcode)
#         generatedcode="BEACON_"+str(grtrcode+1)
#         # print(generatedcode)
#         my_dict={"bcn_code":generatedcode}
#     return JsonResponse(my_dict,safe=False)

def itemcode(request):
    if request.method == "GET":
        sortedrow=ItemModel.objects.order_by('im_code')
        # print(sortedrow)
        grtrcode=0
        for i in sortedrow:
            data=i.im_code
            print(data)
            if data != None:
                split=data.split("_")
                code=int(split[1])
                if code>grtrcode:
                    grtrcode=code
        # print(grtrcode)
        generatedcode_itemodel ="ITEM_"+str(grtrcode+1)
        # print(generatedcode)
        # my_dict={"im_code":generatedcode}
        sortedrow=BeaconModel.objects.order_by('bcn_id').order_by('bcn_id')
        # print(sortedrow.bcn_code)
        grtrcode = 0
        for i in sortedrow:
            data=i.bcn_code
            # print(data)
            split=data.split("_")
            code=int(split[1])
            if code>grtrcode:
                grtrcode=code
        # print(grtrcode)
        generatedcode_beaconmodel ="BEACON_"+str(grtrcode+1)
        # print(generatedcode)
        my_dict={"bcn_code":generatedcode_beaconmodel, "im_code":generatedcode_itemodel}
    return JsonResponse(my_dict,safe=False)

def wfcode(request):
    if request.method == "GET":
        sortedrow=WorkflowModel.objects.order_by('wfeventcode')
        grtrcode=0
        for i in sortedrow:
            data=i.wfeventcode
            split=data.split("_")
            code=int(split[1])
            if code>grtrcode:
                grtrcode=code
        # print(grtrcode)
        generatedcode="WORKFLOW_"+str(grtrcode+1)
        # print(generatedcode)
        my_dict={"wfeventcode":generatedcode}
    return JsonResponse(my_dict,safe=False)

#PREVENTIVE MAINTENANCE CODE
def pmtcode(request):
    if request.method == "GET":
        sortedrow=PreventiveModel.objects.order_by('pmt_code')
        grtrcode=0
        for i in sortedrow:
            data=i.pmt_code
            split=data.split("_")
            code=int(split[1])
            if code>grtrcode:
                grtrcode=code
        # print(grtrcode)
        generatedcode="PREVENTIVE_"+str(grtrcode+1)
        # print(generatedcode)
        my_dict={"pmt_code":generatedcode}
    return JsonResponse(my_dict,safe=False)

#TICKET MANAGEMENT CODE
def ticketcode(request):
    if request.method == "GET":
        sortedrow=TicketModel.objects.order_by('tm_code')
        grtrcode=0
        for i in sortedrow:
            data=i.tm_code
            split=data.split("_")
            code=int(split[1])
            if code>grtrcode:
                grtrcode=code
        # print(grtrcode)
        generatedcode="Ticket_"+str(grtrcode+1)
        # print(generatedcode)
        my_dict={"ticket_code":generatedcode}
    return JsonResponse(my_dict,safe=False)