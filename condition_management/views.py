from django.shortcuts import render
from django.views.decorators.csrf import csrf_exempt
from condition_management.models import ConditionModel
from condition_management.serializers import ConditionSerializer
from django.http.response import JsonResponse
from rest_framework.parsers import JSONParser
from rest_framework import viewsets
from .models import PlantManagement
from rest_framework.response import Response

# Create your views here.
'''
@csrf_exempt
def conditiondata(request):
    if request.method == "GET":
        conditionrows = ConditionModel.objects.all()
        serializeddata = ConditionSerializer(conditionrows,many=True)
        return JsonResponse(serializeddata.data,safe=False)

    elif request.method == "POST":
        conditiondata = JSONParser().parse(request)
        condcode = conditiondata["cdn_code"]
        print(conditiondata)
        catrow = ConditionModel.objects.all().order_by('cdn_code')
        count=0
        for s in catrow:
            if condcode == s.cdn_code:
                count+=1
        if count==0:
            serializeddata = ConditionSerializer(data=conditiondata,partial=True)
            if serializeddata.is_valid():
                serializeddata.save()
                return JsonResponse("Response Saved",safe=False)
            else:
                return JsonResponse("Response Already Exist",safe=False)'''

class ConditionViewset(viewsets.ModelViewSet):
    serializer_class = ConditionSerializer

    def get_queryset(self):
        cndn_data= ConditionModel.objects.all().order_by('-cdn_id')
        return cndn_data

    def create(self,request,*args,**kwargs):
        plntname=request.GET["plantname"]
        cdndata=request.data
        condcode = cdndata["cdn_code"]
        # print(cdndata)
        catrow = ConditionModel.objects.all().order_by('cdn_code')
        count=0
        for s in catrow:
            if condcode == s.cdn_code:
                count+=1
                break
        if count==0:
            new_group=ConditionModel.objects.create(cdn_code=cdndata["cdn_code"],cdn_icon=cdndata["cdn_icon"]
                                                ,cdn_companyid=PlantManagement.objects.get(pmcompanyname=plntname)
                                                ,cdn_name=cdndata["cdn_name"],cdn_active=cdndata["cdn_active"]
                                                ,cdn_createdon=cdndata["cdn_createdon"],cdn_createdby=cdndata["cdn_createdby"]
                                                ,cdn_modifiedon=cdndata["cdn_modifiedon"],cdn_modifiedby=cdndata["cdn_modifiedby"])

            new_group.save()
            serializer = ConditionSerializer(new_group)

            return Response(serializer.data)
        else:
            return Response("Data Already Exists")

    def put(self, request):
        plntname=request.GET["plantname"]
        # plntname = request.query_params["plantname"]
        data = request.data
        #GETTING THE ROW TO UPDATE USING THE CODE
        updaterow = ConditionModel.objects.get(cdn_code=data["cdn_code"])
        #CHANGING THE DATA'S IN THE ROW
        updaterow.cdn_companyid = PlantManagement.objects.get(pmcompanyname=plntname)
        updaterow.cdn_name = data["cdn_name"]
        updaterow.cdn_active = data["cdn_active"]
        updaterow.cdn_createdon = data["cdn_createdon"]
        updaterow.cdn_createdby = data["cdn_createdby"]
        updaterow.cdn_modifiedon = data["cdn_modifiedon"]
        updaterow.cdn_modifiedby = data["cdn_modifiedby"]
        
        #SAVING THE CHANGED ROW TO THE DATABASE
        updaterow.save()
        #RETURNING THE SAVED DATA AS A JSON RESPONSE
        serializer = ConditionSerializer(updaterow)
        return Response(serializer.data)
    
    def delete(self, request):
        plntname=request.GET["plantname"]
        data = request.data
        updaterow = ConditionModel.objects.filter(cdn_code = data['code']).delete()
        return Response("Data Successfully Deleted")