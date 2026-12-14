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

# Create your views here.
def Movement_pathtracker (From_Location):
    if From_Location is None:
                frm_rdrRow=None
                From_Tot=" "
    else:
        frm_rdrRow = ReaderModel.objects.get(bg_gatewayname=From_Location)
        Frm_ZoneId=frm_rdrRow.bg_zoneid_id
        From_ZoneRow = ZoneConfiguration.objects.get(zn_id=Frm_ZoneId)
        From_ZoneName = From_ZoneRow.zn_name
        From_AreaRow = AreaConfiguration.objects.get(ar_id=From_ZoneRow.zn_areaid_id)
        From_AreaName = From_AreaRow.ar_name
        From_SiteRow = SiteConfiguration.objects.get(sc_id=From_AreaRow.ar_sitekey_id)
        From_SiteName = From_SiteRow.sc_name
        # print(From_ZoneName,From_AreaName,From_SiteName)
        # From_Tot = str(From_SiteName)+"/"+str(From_AreaName)+"/"+str(From_ZoneName)
    return From_SiteName, From_AreaName, From_ZoneName

def MovementFunc(From_Location):
    if From_Location is None:
                frm_rdrRow=None
                From_Tot=" "
    else:
        frm_rdrRow = ReaderModel.objects.get(bg_gatewayname=From_Location)
        Frm_ZoneId=frm_rdrRow.bg_zoneid_id
        From_ZoneRow = ZoneConfiguration.objects.get(zn_id=Frm_ZoneId)
        From_ZoneName = From_ZoneRow.zn_name
        From_AreaRow = AreaConfiguration.objects.get(ar_id=From_ZoneRow.zn_areaid_id)
        From_AreaName = From_AreaRow.ar_name
        From_SiteRow = SiteConfiguration.objects.get(sc_id=From_AreaRow.ar_sitekey_id)
        From_SiteName = From_SiteRow.sc_name
        # print(From_ZoneName,From_AreaName,From_SiteName)
        From_Tot = str(From_SiteName)+"/"+str(From_AreaName)+"/"+str(From_ZoneName)
    return From_Tot

@csrf_exempt
def PathTracker(request):
    if request.method == 'POST':
        plntname = "MATE-B"
        plantrow = PlantManagement.objects.get(pmcompanyname=plntname)
        plantid=plantrow.pmid
        data = json.loads(request.body)
        #Assigning values from the json request to the variables
        Table_Filter = data["pt_filter"] #1 DAY
        From_Date = data["pt_fromdate"]
        To_Date = data["pt_todate"]
        Item_Id = data["pt_item"]
        Item_Management = ItemModel.objects.filter(im_id = Item_Id).values()
        # print(Item_Management)
        path_data=[]; dwelltime = ''
        # print(Table_Filter,From_Date,To_Date,Item_Id)
        Format_Date = datetime.strptime(From_Date, '%Y-%m-%d')
        From_Year = Format_Date.strftime("%Y")
        From_Month = Format_Date.strftime("%m")
        From_Day = Format_Date.strftime("%d")
        # print(From_Year,From_Month,From_Day)
        ItemRows = ItemModel.objects.get(im_id=Item_Id)
        categoryid_id = ItemRows.im_categoryid_id
        if categoryid_id < 12:
            if categoryid_id == 4:dwelltime = '00:45:00'
            else: dwelltime = '02:50:00'
            if (Table_Filter=="1 Day"):
                ItemRows = ItemModel.objects.get(im_id=Item_Id)
                Beacon_Id=ItemRows.im_beaconid_id
                BeaconRow = BeaconModel.objects.get(bcn_id=Beacon_Id)
                Beacon_Mac = BeaconRow.bcn_macid
                #print(Beacon_Mac)
                Movement_Rows=TagLocationModel.objects.filter((Q(tg_dwelltime__gte = dwelltime) | Q(tg_dwelltime = None))
                                                            ,tg_endtime__year=From_Year
                                                            ,tg_endtime__month=From_Month
                                                            ,tg_endtime__day=From_Day
                                                            ,tg_mac=Beacon_Mac).values().order_by('tg_id')
                # print(Movement_Rows)
                path_data=[]
                # print(Movement_Rows)                                            
                for row in Movement_Rows:
                    # print(row["tg_id"])
                    From_Location = row["tg_stlocation"]
                    To_Location = row["tg_endlocation"]
                    From_Tot = MovementFunc(From_Location)
                    To_Tot = MovementFunc(To_Location)
                    path_data.append({"entrytime":row["tg_starttime"],"exittime":row["tg_endtime"]
                                    ,"dwelltime":row["tg_dwelltime"],"from":From_Tot,"to":To_Tot})
            else:
                ItemRows = ItemModel.objects.get(im_id=Item_Id)
                Beacon_Id=ItemRows.im_beaconid_id
                BeaconRow = BeaconModel.objects.get(bcn_id=Beacon_Id)
                Beacon_Mac = BeaconRow.bcn_macid
                # print(Beacon_Mac)
                fromdate = From_Date + ' 00:00:01'; todate = To_Date + ' 23:59:59'
                if From_Date!= To_Date:
                    # print('Here')
                    # print(From_Date)
                    # print(To_Date)
                    Movement_Rows=list(TagLocationModel.objects.filter(tg_dwelltime__gte = dwelltime
                                                                    ,tg_endtime__range=(fromdate,todate)
                                                                   ,tg_mac=Beacon_Mac).values().order_by('tg_id'))
                    # print(Movement_Rows)
                    Movement_Rows +=list(TagLocationModel.objects.filter(tg_dwelltime = None
                                                            ,tg_endtime=None
                                                            ,tg_mac=Beacon_Mac).values().order_by('tg_id'))
                else:
                    # print('Else') 
                    Movement_Rows=list (TagLocationModel.objects.filter((Q(tg_dwelltime__gte = dwelltime) | Q(tg_dwelltime = None))
                                                            ,tg_endtime__year=From_Year
                                                            ,tg_endtime__month=From_Month
                                                            ,tg_endtime__day=From_Day
                                                            ,tg_mac=Beacon_Mac).values().order_by('tg_id') )
                    Movement_Rows +=(TagLocationModel.objects.filter(tg_dwelltime = None
                                                            ,tg_endtime=None
                                                            ,tg_mac=Beacon_Mac).values().order_by('tg_id'))

                path_data=[]        
                # print(Movement_Rows)                                    
                for row in Movement_Rows:
                    From_Location = row["tg_stlocation"]
                    To_Location = row["tg_endlocation"]
                    From_Tot = MovementFunc(From_Location)
                    To_Tot = MovementFunc(To_Location)
                    path_data.append({"entrytime":row["tg_starttime"],"exittime":row["tg_endtime"]
                                    ,"dwelltime":row["tg_dwelltime"],"from":From_Tot,"to":To_Tot})
        Asset_data = {}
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
        return JsonResponse({"table_data":path_data, "Asset_data":Asset_data}, safe=False)