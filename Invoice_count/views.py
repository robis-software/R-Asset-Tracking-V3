from ctypes import sizeof
import json
from urllib import response
from django.shortcuts import render
from django.http.response import JsonResponse

from beacon_management.models import BeaconModel
from business_locations.models import ZoneConfiguration
from category_management.models import CategoryModel
from condition_management.models import ConditionModel
from item_management.models import ItemModel
from plant_management.models import PlantManagement
from reader_management.models import ReaderModel
from status_management.models import StatusModel
from tag_locationtracker.models import TagLocationModel
from datetime import  datetime , timedelta
from django.db.models import Q
from django.views.decorators.csrf import csrf_exempt

# Create your views here.
@csrf_exempt
def invoiceCount(request):
    if(request.method == 'POST'):
        # plantid=(PlantManagement.objects.get(pmcompanyname=request.GET["plantname"])).pmid
        # print(plantid)
        date = (json.loads(request.body))['date']
        tdy_date_prsed = datetime.strptime(date, "%d-%m-%Y")

        # tdy_date_prsed=datetime.now()
        table_tdy_yr=tdy_date_prsed.strftime("%Y")
        table_tdy_mnth=tdy_date_prsed.strftime("%m")
        table_tdy_dte=tdy_date_prsed.strftime("%d")
        # print(table_tdy_yr, table_tdy_mnth, table_tdy_dte)

        TableData=[]
        # Table_Readerrow=ReaderModel.objects.filter(Q(bg_inorout="Outward"), bg_companyid=plantid)
        Table_Readerrow=ReaderModel.objects.filter(Q(bg_inorout="Outward"))

        for reader in Table_Readerrow:
            Zone_Id=reader.bg_zoneid_id
            # print(Zone_Id)
            # Zone_Name=ZoneConfiguration.objects.filter(zn_companyid=plantid).get(zn_id=Zone_Id).zn_name
            Zone_Name=ZoneConfiguration.objects.get(zn_id=Zone_Id).zn_name

            # print(Zone_Name)
            Last_Movements=TagLocationModel.objects.filter(tg_stlocation=Zone_Name
                                                            ,tg_starttime__year=str(table_tdy_yr)
                                                            ,tg_starttime__month=str(table_tdy_mnth)
                                                            ,tg_starttime__day=str(table_tdy_dte))
                                                            # ,tg_companyid = plantid)
            data = []
            i=0
            for movement in Last_Movements:
                Mac_Id=movement.tg_mac
                LastSeen_Time=movement.tg_starttime
                LastSeen_Time = datetime.strftime(LastSeen_Time,"%Y %b %d, %H:%M:%S %p")
                Beacon_ID=BeaconModel.objects.get(bcn_macid=Mac_Id).bcn_id
                # Item_Row=ItemModel.objects.filter(im_companyid=plantid).get(im_beaconid_id=Beacon_ID)
                Item_Row=ItemModel.objects.get(im_beaconid_id=Beacon_ID)
                Item_Name=Item_Row.im_name
                Item_categoryid=Item_Row.im_categoryid_id
                i+=1
                dict = {
                        'Item Name: ': Item_Name,
                        'Out Time: ': LastSeen_Time,
                        'Category ID': Item_categoryid
                        }
                data.append(dict)
        # print(data)
        # print(i)
        getAllCategory = list(CategoryModel.objects.values('cm_id', 'cm_name'))
        # print(getAllCategory)
        invoicedata = []
        for cg in getAllCategory:
            cg_id = cg['cm_id']
            name = cg['cm_name']
            count = 0
            for d in data:
                if(cg_id == d['Category ID']):
                    count+=1
            result_dict = {
                'pr_name':name,
                'dispatch': count
            }
            invoicedata.append(result_dict)
        return JsonResponse(invoicedata, safe=False)

