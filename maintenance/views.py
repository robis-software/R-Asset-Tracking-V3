from django.http import JsonResponse , HttpResponse
from maintenance.models import Maintenance
from maintenance.serializer import MaintenanceSerializer
from rest_framework import viewsets
from rest_framework.response import Response
from category_management.models import CategoryModel
from category_management.serializers import CategorySerializer
from item_management.models import ItemModel
import json
from django.views.decorators.csrf import csrf_exempt

@csrf_exempt
def id_name(request):  
    if request.method == 'GET':
        Category_data = CategoryModel.objects.all()
        serializers = CategorySerializer(Category_data , many = True)
        return JsonResponse(serializers.data , safe=False)
    
    if request.method == 'POST':
        mntdata = json.loads(request.body)
        item_list = []
        parameters_list = []
        if mntdata['cm_id'] != None:
            item_name = ItemModel.objects.filter(im_categoryid = mntdata['cm_id']).values('im_name')
            for k in item_name:
                item_list.append(k['im_name'])
            parameters_name = CategoryModel.objects.filter(cm_id= mntdata["cm_id"]).values('cm_maintenance_parameters')
            for j in parameters_name:
                for k in j['cm_maintenance_parameters']:
                    parameters_list.append(k)
        return JsonResponse({"Trolley_List":item_list , "Parameters_List":parameters_list}, safe = True)

############################################################################################################################################################

class MaintenanceViewset(viewsets.ModelViewSet):
    serializer_class = MaintenanceSerializer
    
    def get_queryset(self):
        Maintenance_data = Maintenance.objects.all()
        return Maintenance_data
        
    def create(self, request,*args,**kwargs):
            mntdata = request.data
            # print(mntdata)
            mntcode = mntdata['mnt_code']
            mntrow = Maintenance.objects.all().order_by('mnt_code')
            count=0
            for s in mntrow:
                if mntcode == s.mnt_code:
                    count+=1
                    break   
            if count == 0:
                new_beacon = Maintenance.objects.create(mnt_code                     = mntdata['mnt_code'],
                                                        mnt_category_name_id         = CategoryModel.objects.get(cm_id = mntdata["mnt_category_name_id"]),
                                                        mnt_trolley_name             = mntdata['mnt_trolley_name'],
                                                        mnt_maintenance_description  = mntdata['mnt_maintenance_description'],
                                                        mnt_planned_date             = mntdata['mnt_planned_date']
                                                        )
                new_beacon.save()
                serializer = MaintenanceSerializer(new_beacon)
                return JsonResponse(serializer.data, safe=False)
            else:
                return JsonResponse("Data Already Exists",safe=False)

    def put(self, request):
        data = request.data
        print(data)
        status_value = None
        #GETTING THE ROW TO UPDATE USING THE CODE
        # print("put /////////", data)
        # print(data['mnt_code'])
        updaterow = Maintenance.objects.get(mnt_code = data["mnt_code"])
        # if data["mnt_status"] == "Open":
        #     status_value = "Open"
        # if data["mnt_status"] == "Closed":
        #     status_value = "Closed"
        #CHANGING THE DATA'S IN THE ROW
        # updaterow.mnt_code                    = data['mnt_code']
        updaterow.mnt_trolley_name            = data['mnt_trolley_name']
        updaterow.mnt_maintenance_description = data['mnt_maintenance_description']
        updaterow.mnt_actual_date       = data["mnt_actual_date"]
        updaterow.mnt_status            = data["mnt_status"]
        updaterow.mnt_remarks           = data['mnt_remarks']
        #SAVING THE CHANGED ROW TO THE DATABASE
        updaterow.save()
        #RETURNING THE SAVED DATA AS A JSON RESPONSE
        serializer = MaintenanceSerializer(updaterow)
        return Response(serializer.data)
    
    def delete(self, request):
        data = json.loads(request.body)
        print("delete :", data)
        # print(data['code'])
        deleterow = Maintenance.objects.get(mnt_id = data["mnt_id"])
        deleterow.delete()
        return Response("Data Deleted Successfully")
        
# @csrf_exempt
# def Maintenance_table(request):
#     if request.method == 'GET':
#         Maintenance_data = Maintenance.objects.all().order_by('mnt_code').values()  
#         # Category_data = CategoryModel.objects.all()    
#         # serializer = CategorySerializer(Category_data, many= True) 
#         serializer = MaintenanceSerializer(Maintenance_data, many=True)                                                                  
#         return JsonResponse(serializer.data, safe=False)
        
#     if request.method == 'POST':
#         mntdata = json.loads(request.body)
#         mntcode = mntdata["mnt_code"]
#         mntrow = Maintenance.objects.all().order_by("mnt_code")
#         count = 0
#         for s in mntrow:
#             if mntcode == s.mnt_code:
#                 count+=1
#                 break
#         if count == 0:
#             new_beacon = Maintenance.objects.create(mnt_code                     = mntdata['mnt_code'],
#                                                     mnt_category_name_id         = CategoryModel.objects.get(cm_id= mntdata["mnt_category_name_id"]),
#                                                     mnt_trolley_name             = ItemModel.objects.get(im_categoryid = mntdata['mnt_category_name_id']),
#                                                     mnt_maintenance_description  = CategoryModel.objects.get(cm_id= mntdata["mnt_category_name_id"] , cm_maintenance_parameters__list = mntdata['mnt_maintenance_descriptions']),
#                                                     mnt_planned_date             = mntdata['mnt_planned_date'],
#                                                     mnt_actual_date              = mntdata['mnt_actual_date'],
#                                                     mnt_remarks                  = mntdata['mnt_remarks'],
#                                                     mnt_status                   = mntdata['mnt_status']
#                                                     )
#             new_beacon.save()
#             serializer = MaintenanceSerializer(new_beacon)
#             return JsonResponse(serializer.data, safe=False)
#         else:
#             return JsonResponse("Data Already Exists", safe=False)
    
#     if request.method == 'PUT':
#         data = json.loads(request.body)
#         #GETTING THE ROW TO UPDATE USING THE CODE
#         updaterow = Maintenance.objects.get(mnt_code = data["mnt_code"])
#         #CHANGING THE DATA'S IN THE ROW
#         updaterow.mnt_category_name_id        = CategoryModel.objects.get(cm_id= data["mnt_category_name_id"])
#         updaterow.mnt_trolley_name            = ItemModel.objects.get(im_categoryid = data["mnt_category_name_id"], im_name = data['mnt_trolley_name'])
#         updaterow.mnt_maintenance_description = data['mnt_maintenance_description']
#         updaterow.mnt_planned_date            = data['mnt_planned_date']
#         updaterow.mnt_actual_date             = data['mnt_actual_date']
#         updaterow.mnt_remarks                 = data['mnt_remarks']
#         updaterow.mnt_status                  = data['mnt_status']
#         #SAVING THE CHANGED ROW TO THE DATABASE
#         updaterow.save()
#         #RETURNING THE SAVED DATA AS A JSON RESPONSE
#         serializer = MaintenanceSerializer(updaterow)
#         return JsonResponse(serializer.data,safe=False) 
    
#     if request.method == 'DELETE':
#         data = json.loads(request.body)
#         deleterow = Maintenance.objects.get(mnt_code = data["mnt_code"])
#         deleterow.delete()
#         return JsonResponse("Data Deleted Successfully", safe=False)
