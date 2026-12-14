from django.shortcuts import render
from django.http.response import JsonResponse
from django.views.decorators.csrf import csrf_exempt
from rest_framework import viewsets
from category_management.serializers import CategorySerializer
from category_management.models import CategoryModel
from rest_framework.parsers import JSONParser
from rest_framework.response import Response
from plant_management.models import PlantManagement

# Create your views here.
"""@csrf_exempt
def CategoryData(request):
    if request.method=="GET":
        categorydata = CategoryModel.objects.all()
        serializeddata = CategorySerializer(categorydata,many=True)
        return JsonResponse(serializeddata.data,safe=False)
    elif request.method=="POST":
        categorydata = JSONParser().parse(request)
        catcode = categorydata["cm_code"]
        print(categorydata)
        catrow = CategoryModel.objects.all().order_by('cm_code')
        count=0
        for s in catrow:
            if catcode == s.cm_code:
                count+=1
        if count==0:
            serializeddata = CategorySerializer(data=categorydata,partial=True)
            if serializeddata.is_valid():
                serializeddata.save()
                return JsonResponse("Response Saved",safe=False)
            else:
                return JsonResponse("Response Already Exist",safe=False)"""

class CategoryViewset(viewsets.ModelViewSet):
    serializer_class = CategorySerializer

    def get_queryset(self):
        category_name = CategoryModel.objects.all().order_by('-cm_id')
        return category_name

    def create(self,request,*args,**kwargs):
        plntname=request.GET["plantname"]
        ctgry_data=request.data
        # lst_category = (ctgry_data['cm_maintenance_parameters'].split(','))
        catcode = ctgry_data["cm_code"]
        # print(ctgry_data)
        catrow = CategoryModel.objects.all().order_by('cm_code')
        count=0
        for s in catrow:
            if catcode == s.cm_code:
                count+=1
        if count==0:
            plntname = request.GET['plantname']
            new_category = CategoryModel.objects.create(cm_code=ctgry_data["cm_code"],cm_name=ctgry_data["cm_name"]
                                                        ,cm_companyid=PlantManagement.objects.get(pmcompanyname=plntname)
                                                        ,cm_active=ctgry_data["cm_active"],
                                                        # cm_special=ctgry_data["cm_special"]
                                                        cm_notes=ctgry_data["cm_notes"],cm_createdon=ctgry_data["cm_createdon"],
                                                        # ,cm_createdby=ctgry_data["cm_createdby"],cm_modifiedon=ctgry_data["cm_modifiedon"]
                                                        # ,cm_modifiedby=ctgry_data["cm_modifiedby"]
                                                        # cm_maintenance_parameters = lst_category,
                                                        cm_unitname = ctgry_data['cm_unitname'],
                                                        cm_vendorname = ctgry_data['cm_vendorname']
                                                        )
            new_category.save()
            serializer = CategorySerializer(new_category)
            return Response(serializer.data)
        else:
            return Response("Data Already Exist")

    def put(self, request):
        plntname=request.GET["plantname"]
        # plntname = request.query_params["plantname"]
        data = request.data
        # if data['cm_maintenance_parameters'] != 'None':
        #     lst_category = (data['cm_maintenance_parameters'].split(','))
        #GETTING THE ROW TO UPDATE USING THE CODE
        updaterow = CategoryModel.objects.get(cm_code=data["cm_code"])
        #CHANGING THE DATA'S IN THE ROW
        updaterow.cm_companyid = PlantManagement.objects.get(pmcompanyname=plntname)
        updaterow.cm_name = data["cm_name"]
        updaterow.cm_active = data["cm_active"]
        # updaterow.cm_special = data["cm_special"]
        updaterow.cm_notes = data["cm_notes"]
        updaterow.cm_createdon = data["cm_createdon"]
        # updaterow.cm_createdby = data["cm_createdby"]
        # updaterow.cm_modifiedon = data["cm_modifiedon"]
        # updaterow.cm_modifiedby = data["cm_modifiedby"]
        # updaterow.cm_maintenance_parameters = lst_category
        updaterow.cm_unitname = data["cm_unitname"]
        updaterow.cm_vendorname = data['cm_vendorname']
        #SAVING THE CHANGED ROW TO THE DATABASE
        updaterow.save()
        #RETURNING THE SAVED DATA AS A JSON RESPONSE
        serializer = CategorySerializer(updaterow)
        return Response(serializer.data)
    
    def delete(self, request):
        plntname=request.GET["plantname"]
        data = request.data
        updaterow = CategoryModel.objects.filter(cm_code = data['code']).delete()
        return Response("Data Successfully Deleted")
