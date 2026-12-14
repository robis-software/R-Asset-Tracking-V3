from django.http.response import JsonResponse
from django.shortcuts import render
from django.views.decorators import csrf
from django.views.decorators.csrf import csrf_exempt
from reader_management.models import ReaderModel
from reader_management.serializers import ReaderSerializer
from rest_framework.parsers import JSONParser
from rest_framework import viewsets
from .models import PlantManagement,ZoneConfiguration,StatusModel,ConditionModel,GroupModel
from rest_framework.response import Response
# Create your views here.
'''
@csrf_exempt
def readerdata(request):
    if request.method == "GET":
        readerdata = ReaderModel.objects.all()
        serializeddata = ReaderSerializer(readerdata,many=True)
        return JsonResponse(serializeddata.data,safe=False)
    
    elif request.method == "POST":
        readerdata = JSONParser().parse(request)
        rdrcode = readerdata["bg_code"]
        print(readerdata)
        rdrrow = ReaderModel.objects.all().order_by('bg_code')
        count=0
        for s in rdrrow:
            if rdrcode == s.bg_code:
                count+=1
        if count==0:
            serializeddata = ReaderSerializer(data=readerdata,partial=True)
            if serializeddata.is_valid():
                serializeddata.save()
                return JsonResponse("Response Saved",safe=False)
            else:
                return JsonResponse("Response Already Exist",safe=False)'''

class ReaderViewset(viewsets.ModelViewSet):
    serializer_class = ReaderSerializer

    def get_queryset(self):
        readerdata=ReaderModel.objects.all().order_by('-bg_id')
        return readerdata

    def create(self,request,*args,**kwargs):
        plntname=request.GET["plantname"]
        readerdata=request.data
        # print(readerdata)
        rdrcode = readerdata["bg_code"]
        # print(readerdata)
        rdrrow = ReaderModel.objects.all().order_by('bg_code')
        count=0
        for s in rdrrow:
            if rdrcode == s.bg_code:
                count+=1
                break
        if count==0:
            new_reader=ReaderModel.objects.create(bg_code=readerdata["bg_code"]
                                                ,bg_macaddress=readerdata["bg_macaddress"],bg_gatewayname=readerdata["bg_gatewayname"]
                                                ,bg_webkey=readerdata["bg_webkey"],bg_manufacturer=readerdata["bg_manufacturer"]
                                                ,bg_createdon=readerdata["bg_createdon"],bg_createdby=readerdata["bg_createdby"]
                                                ,bg_modifiedon=readerdata["bg_modifiedon"],bg_modifiedby=readerdata["bg_modifiedby"]
                                                ,bg_companyid=PlantManagement.objects.get(pmcompanyname=plntname)
                                                ,bg_zoneid=ZoneConfiguration.objects.get(zn_id=readerdata["bg_zoneid"])
                                                ,bg_statusid=StatusModel.objects.get(st_id=readerdata["bg_statusid"])
                                                ,bg_conditionid=ConditionModel.objects.get(cdn_id=readerdata["bg_conditionid"])
                                                ,bg_lastupdt=readerdata["bg_lastupdt"]
                                                ,bg_inorout=readerdata["bg_inorout"]
                                                )
            new_reader.save()
            serializer = ReaderSerializer(new_reader)
            return Response(serializer.data)
        else:
            return Response("Data Already Exists")

    def put(self, request):
        plntname=request.GET["plantname"]
        # plntname = request.query_params["plantname"]
        data = request.data
        #GETTING THE ROW TO UPDATE USING THE CODE
        updaterow = ReaderModel.objects.get(bg_code=data["bg_code"])
        #CHANGING THE DATA'S IN THE ROW
        updaterow.gr_companyid = PlantManagement.objects.get(pmcompanyname=plntname)
        updaterow.bg_macaddress = data["bg_macaddress"]
        updaterow.bg_gatewayname = data["bg_gatewayname"]
        updaterow.bg_webkey = data["bg_webkey"]
        updaterow.bg_manufacturer = data["bg_manufacturer"]
        updaterow.bg_createdon = data["bg_createdon"]
        updaterow.bg_createdby = data["bg_createdby"]
        updaterow.bg_modifiedon = data["bg_modifiedon"]
        updaterow.bg_modifiedby = data["bg_modifiedby"]
        updaterow.bg_inorout = data["bg_inorout"]
        updaterow.bg_companyid = PlantManagement.objects.get(pmcompanyname=plntname)
        updaterow.bg_zoneid = ZoneConfiguration.objects.get(zn_id=data["bg_zoneid"])
        updaterow.bg_statusid = StatusModel.objects.get(st_id=data["bg_statusid"])
        updaterow.bg_conditionid = ConditionModel.objects.get(cdn_id=data["bg_conditionid"])
        #SAVING THE CHANGED ROW TO THE DATABASE
        updaterow.save()
        #RETURNING THE SAVED DATA AS A JSON RESPONSE
        serializer = ReaderSerializer(updaterow)
        return Response(serializer.data)
    
    def delete(self, request):
        plntname=request.GET["plantname"]
        data = request.data
        updaterow = ReaderModel.objects.filter(bg_code = data['code']).delete()
        return Response("Data Successfully Deleted")