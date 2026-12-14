from django.shortcuts import render
from rest_framework import viewsets
from rest_framework.response import Response
from beacon_management.models import BeaconModel
from business_locations.models import ZoneConfiguration,AreaConfiguration,SiteConfiguration
from condition_management.models import ConditionModel
from plant_management.models import PlantManagement
from status_management.models import StatusModel
from .serializers import ItemSerializer
from item_management.models import ItemModel
from category_management.models import CategoryModel
import pytz
from django.utils import timezone
from django.views.decorators.csrf import csrf_exempt
from django.http.response import JsonResponse, HttpResponse
from beacon_management.serializers import BeaconSerializer
import json
from .serializers import  ItemSerializer, FileUploadForm
# from .models import FileUpload
import os
from AssetTracking import settings
from django.http import FileResponse

# @csrf_exempt
# def upload_files(request):
#     if request.method == 'POST':
#         form = FileUploadForm(request.POST, request.FILES)
#         item_code = form.data.get('im_code')
#         if ItemModel.objects.filter(im_code = item_code).exists():
#             return JsonResponse("Item Code is Already Exsists", safe = False)
#         else:
#             if form.is_valid():
#                 #Save the file and get the FileUpload instance
#                 file_upload_instance = form.save()
#                 # Retrieve the id of the newly created file upload
#                 file_upload_id = file_upload_instance.im_id
#                 # Return the file upload id to the frontend so it can be used in subsequent requests
#                 return JsonResponse({'file_upload_id': file_upload_id}, status=201)
#             else:
#                 return JsonResponse({'error': 'Invalid request method'}, status=405)
#     else:
#         return JsonResponse({'Invalid Request Method'}, status=405)

@csrf_exempt
def upload_files(request):
    if request.method == 'POST':
        form = FileUploadForm(request.POST, request.FILES)
        item_code = form.data.get('im_code')
        if ItemModel.objects.filter(im_code=item_code).exists():
            return JsonResponse("Item Code already exists", safe=False)
        else:
            if form.is_valid():
                # Save the file and get the FileUpload instance
                file_upload_instance = form.save()
                # Retrieve the id of the newly created file upload
                file_upload_id = file_upload_instance.im_id
                # Return the file upload id to the frontend so it can be used in subsequent requests
                return JsonResponse({'file_upload_id': file_upload_id}, status=201)
            else:
                return JsonResponse({'error': 'Invalid form data'}, status=400)

@csrf_exempt
def edit_files(request):
    if request.method == 'POST':
        # Parse the request data and files
        form = FileUploadForm(request.POST, request.FILES)
 
        # Fetch item code from the form data
        item_code = form.data.get('im_code')  # Use form.data to fetch item_code
        print("Item code received:", item_code)
 
        # Check if the item with the given code exists
        try:
            item = ItemModel.objects.get(im_code=item_code)
            # print(item)
        except ItemModel.DoesNotExist:
            return JsonResponse({'error': 'Item does not exist'}, status=404)
 
        # If the form is valid, update the existing item
        if form.is_valid():
            # Handle purchase order file update
            if 'im_purchaseOrder' in request.FILES:
                new_purchase_order = request.FILES['im_purchaseOrder']
                if item.im_purchaseOrder and item.im_purchaseOrder.name != new_purchase_order.name:
                    old_file_path = os.path.join(settings.MEDIA_ROOT, item.im_purchaseOrder.name)
                    if os.path.exists(old_file_path):
                        os.remove(old_file_path)
                item.im_purchaseOrder = new_purchase_order
 
            # Handle audit report file update
            if 'im_auditreport' in request.FILES:
                new_audit_report = request.FILES['im_auditreport']
                if item.im_auditreport and item.im_auditreport.name != new_audit_report.name:
                    old_file_path = os.path.join(settings.MEDIA_ROOT, item.im_auditreport.name)
                    if os.path.exists(old_file_path):
                        os.remove(old_file_path)
                item.im_auditreport = new_audit_report
 
            # Handle live image file update
            if 'im_liveimage' in request.FILES:
                new_live_image = request.FILES['im_liveimage']
                if item.im_liveimage and item.im_liveimage.name != new_live_image.name:
                    old_file_path = os.path.join(settings.MEDIA_ROOT, item.im_liveimage.name)
                    if os.path.exists(old_file_path):
                        os.remove(old_file_path)
                item.im_liveimage = new_live_image
 
            # Save the updated item
            item.save()
 
            # Return the updated file upload id
            return JsonResponse({'file_upload_id': item.im_id}, status=200)
        else:
            return JsonResponse({'error': 'Invalid form data'}, status=400)
 
    return JsonResponse({'error': 'Invalid request method'}, status=405)

# has context menu# has context menu
@csrf_exempt
def path_tracker(request):
    item_data = list(ItemModel.objects.all().order_by('im_categoryid', 'im_id').values('im_id', 'im_name').order_by('im_name'))
    return JsonResponse(item_data, safe =False)

@csrf_exempt
def item_data (request):
    if request.method == 'GET':
        # itemdata = '''Select st_id, st_name, im_id, zn_id, zn_name, im_zonehomeid_id, "im_purchaseDate", br_lastservice, wr_expireson, 
        #                 cdn_id, cdn_name, bcn_macid, bcn_id, im_name, cm_name, im_assetcode, im_temp, im_battery, im_lastupdated, "im_purchaseOrder", 
        #                 im_auditreport, im_liveimage, "im_purchaseFrom", "im_warrantyPeriod", "im_purchaseCost", "im_replacementCost", "im_lastAuditDate", "im_auditBy", im_nextaudit, im_assignto, im_sendmail, im_code
        #                 from item_management_itemmodel INNER JOIN beacon_management_beaconmodel on item_management_itemmodel.im_beaconid_id = beacon_management_beaconmodel.bcn_id
        #                 INNER JOIN category_management_categorymodel ON category_management_categorymodel.cm_id = item_management_itemmodel.im_categoryid_id
        #                 INNER JOIN condition_management_conditionmodel ON condition_management_conditionmodel.cdn_id = item_management_itemmodel.im_conditionid_id
        #                 INNER JOIN status_management_statusmodel ON status_management_statusmodel.st_id = item_management_itemmodel.im_statusid_id
        #                 INNER JOIN business_locations_zoneconfiguration ON business_locations_zoneconfiguration.zn_id = item_management_itemmodel.im_zonecurrentid_id order by im_id DESC'''
        # response_list = []
        # for i in ItemModel.objects.raw(itemdata):
        #     response_list.append({"im_zonecurrentid":{"zn_id":i.zn_id, "zn_name":i.zn_name}, "im_statusid":{"st_id":i.st_id, "st_name":i.st_name}, 
        #         "im_categoryid":{"cm_id":i.cdn_id, "cm_name":i.cdn_name}, "im_beaconid":{"bcn_id":i.bcn_id, "bcn_code":i.bcn_macid}, 
        #         "im_name":i.im_name,
        #         "im_conditionid":{"cdn_id":i.cdn_id, "cdn_name":i.cdn_name}, "im_assetcode":i.im_assetcode,
        #         "im_temp":i.im_temp, "im_btry_prcnt":i.im_battery, "im_lastupdated":i.im_lastupdated,
        #         "im_purchaseOrder":str(i.im_purchaseOrder), "im_auditreport":str(i.im_auditreport), 
        #         "im_liveimage":str(i.im_liveimage), "im_purchaseDate":i.im_purchaseDate, 
        #         "im_purchaseFrom":i.im_purchaseFrom, "im_warrantyPeriod":i.im_warrantyPeriod, 
        #         "im_purchaseCost":i.im_purchaseCost, "im_replacementCost":i.im_replacementCost, 
        #         "im_lastAuditDate":i.im_lastAuditDate, "im_auditBy":i.im_auditBy, "im_nextaudit":i.im_nextaudit, 
        #         "im_assignto":i.im_assignto,"br_ponumber":i.br_ponumber,"br_name": i.br_name ,"im_sendmail":i.im_sendmail, "im_code":i.im_code,
        #         "br_itemdesc":i.br_itemdesc,"im_model":i.im_model , "br_lastservice":i.br_lastservice,"wr_expireson":i.wr_expireson,
        #         "im_zonehomeid":{"zn_id":i.im_zonehomeid_id, "zn_name":i.zn_name}})
            # print(response_list)

        itemdata = '''SELECT im_id, im_name, im_assetcode, im_temp, im_battery, im_lastupdated, 
                "im_purchaseOrder", im_auditreport, im_liveimage, "im_purchaseDate", 
                "im_purchaseFrom", "im_warrantyPeriod", "im_purchaseCost", "im_replacementCost", 
                "im_lastAuditDate", "im_auditBy", im_nextaudit, im_assignto, im_sendmail, im_code,
                zn_id, zn_name, im_zonehomeid_id, 
                st_id, st_name, 
                cdn_id, cdn_name,
                bcn_macid, bcn_id,
                br_ponumber, br_name, br_itemdesc, br_lastservice, wr_expireson, cm_name
            FROM item_management_itemmodel
            INNER JOIN beacon_management_beaconmodel ON item_management_itemmodel.im_beaconid_id = beacon_management_beaconmodel.bcn_id
            INNER JOIN category_management_categorymodel ON category_management_categorymodel.cm_id = item_management_itemmodel.im_categoryid_id
            INNER JOIN condition_management_conditionmodel ON condition_management_conditionmodel.cdn_id = item_management_itemmodel.im_conditionid_id
            INNER JOIN status_management_statusmodel ON status_management_statusmodel.st_id = item_management_itemmodel.im_statusid_id
            INNER JOIN business_locations_zoneconfiguration ON business_locations_zoneconfiguration.zn_id = item_management_itemmodel.im_zonecurrentid_id
            ORDER BY im_id DESC'''

        response_list = [
            {
                "im_zonecurrentid": {"zn_id": i.zn_id, "zn_name": i.zn_name},
                "im_statusid": {"st_id": i.st_id, "st_name": i.st_name},
                "im_categoryid": {"cm_id": i.cdn_id, "cm_name": i.cm_name},
                "im_beaconid": {"bcn_id": i.bcn_id, "bcn_code": i.bcn_macid},
                "im_name": i.im_name,
                "im_conditionid": {"cdn_id": i.cdn_id, "cdn_name": i.cdn_name},
                "im_assetcode": i.im_assetcode,
                "im_temp": i.im_temp,
                "im_btry_prcnt": i.im_battery,
                "im_lastupdated": i.im_lastupdated,
                "im_purchaseOrder": str(i.im_purchaseOrder),
                "im_auditreport": str(i.im_auditreport),
                "im_liveimage": str(i.im_liveimage),
                "im_purchaseDate": i.im_purchaseDate,
                "im_purchaseFrom": i.im_purchaseFrom,
                "im_warrantyPeriod": i.im_warrantyPeriod,
                "im_purchaseCost": i.im_purchaseCost,
                "im_replacementCost": i.im_replacementCost,
                "im_lastAuditDate": i.im_lastAuditDate,
                "im_auditBy": i.im_auditBy,
                "im_nextaudit": i.im_nextaudit,
                "im_assignto": i.im_assignto,
                "im_sendmail": i.im_sendmail,
                "im_code": i.im_code,
                "br_ponumber": i.br_ponumber,
                "br_name": i.br_name,
                "br_itemdesc": i.br_itemdesc,
                "br_lastservice": i.br_lastservice,
                "wr_expireson": i.wr_expireson,
                "im_zonehomeid": {"zn_id": i.im_zonehomeid_id, "zn_name": i.zn_name}
            }
            for i in ItemModel.objects.raw(itemdata)
        ]

        return JsonResponse({"item_data":response_list}, safe =False)

    elif request.method == 'POST':
        plntname = request.GET["plantname"]
        # print(plntname)
        itemdata = json.loads(request.body)
        beacon_code = itemdata['bcn_code']
        
        # Check if Beacon ID already exists
        if BeaconModel.objects.filter(bcn_code=beacon_code).exists():
            return JsonResponse("Beacon ID Already Added", safe=False)

        itcode = itemdata["im_code"]
        itmrow = ItemModel.objects.all().order_by("im_code")
        
        # Check if the item code exists
        if not itmrow.filter(im_name=itcode).exists():
            # Create a new beacon
            new_beacon = BeaconModel.objects.create(
                bcn_code=itemdata["bcn_code"],
                bcn_macid=itemdata["im_macadd"]
            )
            
            new_beacon.save()
            serializer = BeaconSerializer(new_beacon)
            beacon_id = serializer.data['bcn_id']
            
            # Fetch area and site IDs
            area_id = ZoneConfiguration.objects.get(zn_id=itemdata["im_zonecurrentid"]).zn_areaid_id
            site_id = AreaConfiguration.objects.get(ar_id=area_id).ar_sitekey_id
            
            # Retrieve the specific item to update
            item_to_update = ItemModel.objects.get(im_code=itemdata["im_code"])

            # Update item fields
            item_to_update.im_name = itemdata["im_name"]
            item_to_update.im_categoryid = CategoryModel.objects.get(cm_id=itemdata["im_categoryid"])
            item_to_update.im_conditionid = ConditionModel.objects.get(cdn_id=itemdata["im_conditionid"])
            item_to_update.im_statusid = StatusModel.objects.get(st_id=itemdata["im_statusid"])
            item_to_update.im_zonecurrentid = ZoneConfiguration.objects.get(zn_id=itemdata["im_zonecurrentid"])
            item_to_update.im_zonehomeid = ZoneConfiguration.objects.get(zn_id=itemdata["im_zonehomeid"])
            item_to_update.im_areaid = AreaConfiguration.objects.get(ar_id=area_id)
            item_to_update.im_siteid = SiteConfiguration.objects.get(sc_id=site_id)
            item_to_update.im_model = itemdata["im_model"]
            item_to_update.im_companyid = PlantManagement.objects.get(pmcompanyname=plntname)
            item_to_update.im_beaconid = BeaconModel.objects.get(bcn_id=beacon_id)
            item_to_update.wr_expireson = itemdata["wr_expireson"]
            item_to_update.br_name = itemdata["br_name"]
            item_to_update.br_lastservice = itemdata["br_lastservice"]
            item_to_update.br_ponumber = itemdata["br_ponumber"]
            item_to_update.br_itemdesc = itemdata["br_itemdesc"]
            item_to_update.im_lastupdated = itemdata["im_lastupdated"]
            item_to_update.im_firstupdate = itemdata["im_firstupdate"]
            item_to_update.im_assetcode = itemdata["im_assetcode"]
            item_to_update.im_purchaseDate = itemdata['im_purchaseDate']
            item_to_update.im_purchaseFrom = itemdata['im_purchaseFrom']
            item_to_update.im_warrantyPeriod = itemdata['im_warrantyPeriod']
            item_to_update.im_purchaseCost = itemdata['im_purchaseCost']
            item_to_update.im_replacementCost = itemdata['im_replacementCost']
            item_to_update.im_lastAuditDate = itemdata['im_lastAuditDate']
            item_to_update.im_auditBy = itemdata['im_auditBy']
            item_to_update.im_nextaudit = itemdata['im_nextaudit']
            item_to_update.im_assignto = itemdata['im_assignto']
            item_to_update.im_sendmail = itemdata['im_sendmail']
            item_to_update.im_createdon = itemdata['im_createdon']
            item_to_update.im_createdby = itemdata['im_createdby']
            item_to_update.im_modifiedon = itemdata['im_modifiedon']
            item_to_update.im_modifiedby = itemdata['im_modifiedby']
            item_to_update.im_lastcapturedon = itemdata['im_lastcapturedon']
            item_to_update.im_macadd = itemdata['im_macadd']

            # Save the updated item
            item_to_update.save()

            # Serialize the updated item
            serializer = ItemSerializer(item_to_update)
            return JsonResponse(serializer.data, safe=False)


    elif  request.method == 'PUT':
        plntname=request.GET["plantname"]
        itemdata = json.loads(request.body)
        # plntname = 'MATE U3W'
        # plntname = request.query_params["plantname"]
        # file_purchaseorder = request.FILES['im_purchaseOrder']
        # file_auditreport   = request.FILES['im_auditreport']
        # file_liveimg       = request.FILES['im_liveimage']
        data = json.loads(request.body)
        print(data['im_macadd'])
        #GETTING THE ROW TO UPDATE USING THE CODE
        updaterow = ItemModel.objects.get(im_beaconid=BeaconModel.objects.get(bcn_macid=data["im_macadd"]).bcn_id)
        
        #CHANGING THE DATA'S IN THE ROW
        # updaterow.im_companyid = PlantManagement.objects.get(pmcompanyname=plntname)
        updaterow.im_name = data["im_name"]
        # updaterow.im_active = data["im_active"]
        updaterow.im_categoryid = CategoryModel.objects.get(cm_id=data["im_categoryid"])
        updaterow.im_conditionid = ConditionModel.objects.get(cdn_id=data["im_conditionid"])
        updaterow.im_statusid = StatusModel.objects.get(st_id=data["im_statusid"])
        updaterow.im_zonecurrentid = ZoneConfiguration.objects.get(zn_id=data["im_zonecurrentid"])
        updaterow.im_zonehomeid = ZoneConfiguration.objects.get(zn_id=data["im_zonehomeid"])
        # updaterow.im_model = data["im_model"]
        # updaterow.im_beaconid = BeaconModel.objects.get(bcn_id=data["im_beaconid"])
        updaterow.wr_expireson = data["wr_expireson"]
        updaterow.br_name = data["br_name"]
        updaterow.br_lastservice = data["br_lastservice"]
        updaterow.br_ponumber = data["br_ponumber"]
        updaterow.br_itemdesc = data["br_itemdesc"]
        updaterow.im_assetcode = data["im_assetcode"]
        # updaterow.im_purchaseOrder = file_purchaseorder
        # updaterow.im_auditreport = file_auditreport
        # updaterow.im_liveimage   = file_liveimg
        updaterow.im_purchaseDate = itemdata['im_purchaseDate']
        updaterow.im_purchaseFrom = itemdata['im_purchaseFrom']
        updaterow.im_warrantyPeriod = itemdata['im_warrantyPeriod']
        updaterow.im_purchaseCost = itemdata['im_purchaseCost']
        updaterow.im_replacementCost = itemdata['im_replacementCost']
        updaterow.im_lastAuditDate = itemdata['im_lastAuditDate']
        updaterow.im_auditBy = itemdata['im_auditBy']
        updaterow.im_nextaudit = itemdata['im_nextaudit']
        updaterow.im_assignto = itemdata['im_assignto']
        updaterow.im_sendmail     = itemdata['im_sendmail']
        updaterow.im_createdon = itemdata['im_createdon']
        updaterow.im_createdby = itemdata['im_createdby']
        updaterow.im_modifiedon = itemdata['im_modifiedon']
        updaterow.im_modifiedby = itemdata['im_modifiedby']
        updaterow.im_lastcapturedon = itemdata['im_lastcapturedon']
        updaterow.im_macadd = itemdata['im_macadd']
        
        #SAVING THE CHANGED ROW TO THE DATABASE
        updaterow.save()
        #RETURNING THE SAVED DATA AS A JSON RESPONSE
        serializer = ItemSerializer(updaterow)
        return JsonResponse(serializer.data, safe = False)

    elif  request.method == 'DELETE':
        data = json.loads(request.body)
        delete_data = ItemModel.objects.filter(im_code = data['im_code']).delete()
        return JsonResponse ("Data Deleted Successfully", safe = False)