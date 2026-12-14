from datetime import datetime
import json
from django.shortcuts import render
from django.http.response import JsonResponse
from django.views.decorators.csrf import csrf_exempt
from plant_management.models import PlantManagement
from tag_locationtracker.models import TagLocationModel
from django.db.models import Q
from reader_management.models import ReaderModel
from business_locations.models import ZoneConfiguration,AreaConfiguration,SiteConfiguration
from item_management.models import ItemModel
from beacon_management.models import BeaconModel
from condition_management.models import ConditionModel
from business_locations.models import ZoneConfiguration
from category_management.models import CategoryModel
from django.db import connection
import time

def Movement_pathtracker (From_Location):
    if From_Location is None:
                frm_rdrRow=None
                From_Tot=" "
    else:
        frm_rdrRow = ReaderModel.objects.get(bg_gatewayname=From_Location)
        Frm_ZoneId=frm_rdrRow.bg_zoneid_id
        # print(Frm_ZoneId)
        From_ZoneRow = ZoneConfiguration.objects.get(zn_id=Frm_ZoneId)
        From_ZoneName = From_ZoneRow.zn_name
        From_AreaRow = AreaConfiguration.objects.get(ar_id=From_ZoneRow.zn_areaid_id)
        From_AreaName = From_AreaRow.ar_name
        From_SiteRow = SiteConfiguration.objects.get(sc_id=From_AreaRow.ar_sitekey_id)
        From_SiteName = From_SiteRow.sc_name
        # print(From_ZoneName,From_AreaName,From_SiteName)
        # From_Tot = str(From_SiteName)+"/"+str(From_AreaName)+"/"+str(From_ZoneName)
    return From_SiteName, From_AreaName, From_ZoneName

# Create your views here.
@csrf_exempt
def PathTracker(request):
    if request.method == 'POST':
        plntname = request.GET['plantname']
        plantrow = PlantManagement.objects.get(pmcompanyname=plntname)
        plantid=plantrow.pmid
        data = json.loads(request.body)
        #Assigning values from the json request to the variables
        Table_Filter = data["pt_filter"]
        From_Date = data["pt_fromdate"]
        To_Date = data["pt_todate"]
        Item_Id = data["pt_item"]
        path_list = []
        Item_Management = ItemModel.objects.filter(im_id = Item_Id).values()
        if Table_Filter == '1 Day':
            pathtracker_query = '''select tg_id, im_name, tg_stlocation, tg_endlocation, TO_CHAR(tg_endtime AT TIME ZONE 'Asia/Kolkata' , 'YYYY-MM-DD HH24:MI:SS') AS tg_endtimefilter, TO_CHAR(tg_starttime AT TIME ZONE 'Asia/Kolkata' , 'YYYY-MM-DD HH24:MI:SS') AS tg_starttimefilter, tg_dwelltime
                from tag_locationtracker_taglocationmodel inner join beacon_management_beaconmodel
                on tag_locationtracker_taglocationmodel.tg_mac = beacon_management_beaconmodel.bcn_macid
                inner join item_management_itemmodel ON item_management_itemmodel.im_beaconid_id = beacon_management_beaconmodel.bcn_id
                where tg_endtime >= %s and tg_starttime <= %s and im_id = %s;'''
            for path_data in TagLocationModel.objects.raw(pathtracker_query % ("'"+From_Date+"'", "'"+From_Date+"'", Item_Id)):
                path_list.append({"entrytime":path_data.tg_starttimefilter,"exittime":path_data.tg_endtimefilter
                                        ,"from":path_data.tg_stlocation,"to":path_data.tg_endlocation, "dwelltime":path_data.tg_dwelltime})
        else:
            pathtracker_query = '''select tg_id, im_name, tg_stlocation, tg_endlocation, TO_CHAR(tg_endtime AT TIME ZONE 'Asia/Kolkata' , 'YYYY-MM-DD HH24:MI:SS') AS tg_endtimefilter, TO_CHAR(tg_starttime AT TIME ZONE 'Asia/Kolkata' , 'YYYY-MM-DD HH24:MI:SS') AS tg_starttimefilter, tg_dwelltime
                from tag_locationtracker_taglocationmodel inner join beacon_management_beaconmodel
                on tag_locationtracker_taglocationmodel.tg_mac = beacon_management_beaconmodel.bcn_macid
                inner join item_management_itemmodel ON item_management_itemmodel.im_beaconid_id = beacon_management_beaconmodel.bcn_id
                where tg_endtime >= %s and tg_starttime <= %s and im_id = %s;'''
            for path_data in TagLocationModel.objects.raw(pathtracker_query % ("'"+From_Date+"'", "'"+To_Date+"'", Item_Id)):
                path_list.append({"entrytime":path_data.tg_starttimefilter,"exittime":path_data.tg_endtimefilter
                                        ,"from":path_data.tg_stlocation,"to":path_data.tg_endlocation, "dwelltime":path_data.tg_dwelltime})
        for Item_data in Item_Management:
            mac_id = BeaconModel.objects.get(bcn_id = Item_data['im_beaconid_id']).bcn_macid
            condition_status = ConditionModel.objects.get(cdn_id = Item_data['im_conditionid_id']).cdn_name
            Zone_name = ZoneConfiguration.objects.get(zn_id = Item_data['im_zonecurrentid_id']).zn_name
            category_name = CategoryModel.objects.get(cm_id = Item_data['im_categoryid_id']).cm_name
            sitename, areaname, Zone_name = Movement_pathtracker(Zone_name)
            Asset_data = ({"item_name":Item_data['im_name']
                            ,"category_name":category_name
                            ,"mac_address":mac_id
                            ,"condition_status":condition_status
                            ,"last_update":Item_data['im_lastupdated']
                            ,"zone_name":Zone_name
                            ,"site_name":sitename
                            ,"area_name":areaname
                            ,"first_update":Item_data['br_lastservice']
                            ,"expireson_date":Item_data['wr_expireson']
                            })
        return JsonResponse({"table_data":path_list, "Asset_data":Asset_data}, safe=False)