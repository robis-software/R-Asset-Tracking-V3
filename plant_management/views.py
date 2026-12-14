from functools import partial
from django.shortcuts import render
from django.http.response import JsonResponse
from rest_framework.parsers import JSONParser
from plant_management.models import PlantManagement
from plant_management.serializers import PlantManagementSerializer
from django.views.decorators.csrf import csrf_exempt
from datetime import datetime
from reader_management.models import ReaderModel
from business_locations.models import ZoneConfiguration, AreaConfiguration, SiteConfiguration
import json
from item_management.models import ItemModel
from user_management.models import AddUser
# Create your views here.

@csrf_exempt
def AddPlant(request):
    if request.method == 'GET':
        plntdata = PlantManagement.objects.all().values().order_by('-pmid')
        API_data = []
        for data in plntdata:
            API_data.append({
                "pmid": data['pmid'],
                "pmcode": data['pmcode'],
                "pmcompanyname": data['pmcompanyname'],
                "pmmaxsites": SiteConfiguration.objects.filter(sc_companyid_id = data['pmid']).count(),
                "pmmaxarea": AreaConfiguration.objects.filter(ar_companyid_id = data['pmid']).count(),
                "pmmaxzone": ZoneConfiguration.objects.filter(zn_companyid_id = data['pmid']).count(),
                "pmmaxgateway": ReaderModel.objects.filter(bg_companyid_id = data['pmid']).count(),
                "pmmaxbeacons": ItemModel.objects.filter(im_companyid_id = data['pmid']).count(),
                "pmmaxusers": AddUser.objects.filter(udplantname_id = data['pmid']).count()
                })
        return JsonResponse(API_data,safe=False)

    if request.method == 'POST':
        postedplntdata = JSONParser().parse(request)
        plntcode = postedplntdata["pmcode"]
        pltdata = PlantManagement.objects.all().order_by('pmcode')
        count=0
        for s in pltdata:
            if plntcode == s.pmcode:
                count+=1
                break
        if count == 0:
            serializeddata = PlantManagementSerializer(data=postedplntdata,partial=True)
            if serializeddata.is_valid():
                serializeddata.save()
            return JsonResponse("Response Saved Successfully",safe=False)
        else:
            return JsonResponse("Response Already Exist",safe=False)
    
    if request.method == 'DELETE':
        plntname=request.GET["plantname"]
        data = request.data
        updaterow = PlantManagement.objects.filter(pmcode = data['code']).delete()
        return JsonResponse("Data Successfully Deleted", safe = False)   

################################## Reader Status #################################################
@csrf_exempt
def reader_status(request):
    if request.method == 'POST':
        reader_status = []
        current_time = datetime.now()
        reader_time = ReaderModel.objects.values('bg_lastupdt', 'bg_gatewayname')
        for data in reader_time:
            last_updatedtime = abs(current_time - data['bg_lastupdt'])
            # print("total_seconds :", last_updatedtime.total_seconds(), "total_minutes :", last_updatedtime.total_seconds()/60)
            if (last_updatedtime.total_seconds()/60) > 30:
               status = "Inactive"
               reader_status.append({"status": status, "ReaderName":data['bg_gatewayname']})
            else:
               status = "Active"
               reader_status.append({"status": status, "ReaderName":data['bg_gatewayname']})
    return JsonResponse(reader_status, safe = False)