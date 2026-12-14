from django.shortcuts import render
from django.views.decorators.csrf import csrf_exempt
from django.http.response import JsonResponse
from rest_framework.parsers import JSONParser
from plant_management.models import PlantManagement
from status_management.models import StatusModel
from status_management.serializers import StatusSerializer
from rest_framework import viewsets
from rest_framework.response import Response
# Create your views here.
'''
@csrf_exempt
def statusdata(request):
    if request.method == "GET":
        statusrows = StatusModel.objects.all()
        serializeddata = StatusSerializer(statusrows,many=True)
        return JsonResponse(serializeddata.data,safe=False)

    elif request.method == "POST":
        statusdata = JSONParser().parse(request)
        statuscode = statusdata["st_code"]
        statusrow = StatusModel.objects.all().order_by('st_code')
        count=0
        for s in statusrow:
            if statuscode == s.st_code:
                count+=1
        if count==0:
            serializeddata = StatusSerializer(data=statusdata,partial=True)
            if serializeddata.is_valid():
                serializeddata.save()
                return JsonResponse("Response Saved",safe=False)
            else:
                return JsonResponse("Response Already Exist",safe=False)

'''
class StatusViewset(viewsets.ModelViewSet):
    serializer_class = StatusSerializer

    def get_queryset(self):
        statusdata=StatusModel.objects.all().order_by('-st_id')
        return statusdata

    def create(self,request,*args,**kwargs):
        plntname=request.GET["plantname"]
        statusdata=request.data
        statuscode = statusdata["st_code"]
        statusrow = StatusModel.objects.all().order_by('st_code')
        count=0
        for s in statusrow:
            if statuscode == s.st_code:
                count+=1
                break
        if count==0:
            new_status=StatusModel.objects.create(st_code=statusdata["st_code"],st_name=statusdata["st_name"]
                                                ,st_active=statusdata["st_active"],st_createdon=statusdata["st_createdon"]
                                                ,st_createdby=statusdata["st_createdby"],st_modifiedon=statusdata["st_modifiedon"]
                                                ,st_modifiedby=statusdata["st_modifiedby"]
                                                ,st_companyid=PlantManagement.objects.get(pmcompanyname=plntname))

            new_status.save()
            serializer = StatusSerializer(new_status)
            return Response(serializer.data)
        else:
            return Response("Data Already Exists")

    def put(self, request):
        plntname=request.GET["plantname"]
        # plntname = request.query_params["plantname"]
        data = request.data
        #GETTING THE ROW TO UPDATE USING THE CODE
        updaterow = StatusModel.objects.get(st_code=data["st_code"])
        #CHANGING THE DATA'S IN THE ROW
        updaterow.st_name = data["st_name"]
        updaterow.st_companyid = PlantManagement.objects.get(pmcompanyname=plntname)
        updaterow.st_active = data["st_active"]
        updaterow.st_createdon = data["st_createdon"]
        updaterow.st_createdby = data["st_createdby"]
        updaterow.st_modifiedon = data["st_modifiedon"]
        updaterow.st_modifiedby = data["st_modifiedby"]
    
        #SAVING THE CHANGED ROW TO THE DATABASE
        updaterow.save()
        #RETURNING THE SAVED DATA AS A JSON RESPONSE
        serializer = StatusSerializer(updaterow)
        return Response(serializer.data)

    def delete(self, request):
        plntname=request.GET["plantname"]
        data = request.data
        updaterow = StatusModel.objects.filter(st_code = data['code']).delete()
        return Response("Data Successfully Deleted")