from django.shortcuts import render
from django.views.decorators.csrf import csrf_exempt
from django.http.response import JsonResponse
from group_management.models import GroupModel
from group_management.serializers import GroupSerializer
from rest_framework.parsers import JSONParser
from rest_framework import viewsets
from rest_framework.response import Response
from .models import PlantManagement
from rest_framework.decorators import action,api_view

# Create your views here.
'''@csrf_exempt
def groupdata(request):
    if request.method == "GET":
        groupdata=GroupModel.objects.all()
        serializeddata = GroupSerializer(groupdata,many=True)
        return JsonResponse(serializeddata.data,safe=False)

    elif request.method == "POST":
        groupdata = JSONParser().parse(request)
        grpcode = groupdata["gr_code"]
        print(groupdata)
        catrow = GroupModel.objects.all().order_by('gr_code')
        count=0
        for s in catrow:
            if grpcode == s.gr_code:
                count+=1
        if count==0:
            serializeddata = GroupSerializer(data=groupdata,partial=True)
            if serializeddata.is_valid():
                serializeddata.save()
                return JsonResponse("Response Saved",safe=False)
            else:
                return JsonResponse("Response Already Exist",safe=False)'''

class GroupViewset(viewsets.ModelViewSet):
    serializer_class = GroupSerializer

    def get_queryset(self):  
        groupdata = GroupModel.objects.all()
        return groupdata

    def create(self,request,*args,**kwargs):
        plntname=request.GET["plantname"]
        groupdata=request.data
        grpcode = groupdata["gr_code"]
        # print(groupdata)
        catrow = GroupModel.objects.all().order_by('gr_code')
        count=0
        for s in catrow:
            if grpcode == s.gr_code:
                count+=1
                break
        if count==0:
            new_group=GroupModel.objects.create(gr_code=groupdata["gr_code"],gr_name=groupdata["gr_name"]
                                                ,gr_companyid=PlantManagement.objects.get(pmcompanyname=plntname)
                                                ,gr_active=groupdata["gr_active"],gr_notes=groupdata["gr_notes"]
                                                ,gr_createdon=groupdata["gr_createdon"],gr_createdby=groupdata["gr_createdby"]
                                                ,gr_modifiedon=groupdata["gr_modifiedon"],gr_modifiedby=groupdata["gr_modifiedby"])

            new_group.save()
            serializer = GroupSerializer(new_group)

            return Response(serializer.data)
        else:
            return Response("Data Already Exists")

    # @action(detail=True, methods=['PUT'])
    # @api_view(['PUT',])
    def put(self, request):
        plntname=request.GET["plantname"]
        # plntname = request.query_params["plantname"]
        data = request.data
        #GETTING THE ROW TO UPDATE USING THE CODE
        updaterow = GroupModel.objects.get(gr_code=data["gr_code"])
        #CHANGING THE DATA'S IN THE ROW
        updaterow.gr_name = data["gr_name"]
        updaterow.gr_companyid = PlantManagement.objects.get(pmcompanyname=plntname)
        updaterow.gr_active = data["gr_active"]
        updaterow.gr_createdon = data["gr_createdon"]
        updaterow.gr_createdby = data["gr_createdby"]
        updaterow.gr_modifiedon = data["gr_modifiedon"]
        updaterow.gr_modifiedby = data["gr_modifiedby"]
        #SAVING THE CHANGED ROW TO THE DATABASE
        updaterow.save()
        #RETURNING THE SAVED DATA AS A JSON RESPONSE
        serializer = GroupSerializer(updaterow)
        return Response(serializer.data)

    # @api_view(['DELETE',])
    # def delete(self,request, *args, **kwargs):
    #     # data = self.get_object()
    #     # data.delete()
    #     return Response("Data Deleted Successfully")

    # @action(detail=True, methods=['DELETE'])
    # def deletedata(self,request,pk=None):
    #     data = request.data
    #     print(data)
    #     return Response("Data Deleted Successfully")
