from django.shortcuts import render
from django.http.response import JsonResponse
from django.views.decorators.csrf import csrf_exempt
from plant_management.models import PlantManagement
import json
from item_management.models import ItemModel
from tag_locationtracker.models import TagLocationModel
from django.db.models import Q
from reader_management.models import ReaderModel
from beacon_management.models import BeaconModel
from business_locations.models import ZoneConfiguration,AreaConfiguration,SiteConfiguration
from category_management.models import CategoryModel
import datetime
from condition_management.models import ConditionModel
import time
from django.db import connection
import pandas as pd
import calendar
from django.db.models import Count

# Create your views here.
########################################################## IN & OUT REPORTS ###########################################################
@csrf_exempt
def InOutReport(request):
    if request.method == 'POST':
        plntname = request.GET['plantname']
        plantrow = PlantManagement.objects.get(pmcompanyname=plntname)
        plantid=plantrow.pmid
        data = json.loads(request.body)
        #Assigning values from the json request to the variables
        Sel_CatID = data["io_category"]
        AreaId = data["io_areaid"]
        From_Date = data["io_frmdte"]
        To_Date = data["io_todte"]
        SiteId = data["io_siteid"]
        start_zoneid = data["start_zoneid"]
        end_zoneid = data['end_zoneid']
        in_outdata = []
        start_zonename = ZoneConfiguration.objects.get(zn_id = start_zoneid).zn_name
        end_zonename   = ZoneConfiguration.objects.get(zn_id = end_zoneid).zn_name
        pathtracker_query = '''select tg_id, im_name, tg_stlocation, tg_endlocation, TO_CHAR(tg_endtime, 'YYYY-MM-DD HH:MM:SS') AS tg_endtimefilter, TO_CHAR(tg_starttime, 'YYYY-MM-DD HH:MM:SS') AS tg_starttimefilter, tg_dwelltime
                                from tag_locationtracker_taglocationmodel inner join beacon_management_beaconmodel
                                on tag_locationtracker_taglocationmodel.tg_mac = beacon_management_beaconmodel.bcn_macid
                                inner join item_management_itemmodel ON item_management_itemmodel.im_beaconid_id = beacon_management_beaconmodel.bcn_id
                                inner join category_management_categorymodel ON category_management_categorymodel.cm_id = item_management_itemmodel.im_categoryid_id
                                inner join business_locations_areaconfiguration ON business_locations_areaconfiguration.ar_id = item_management_itemmodel.im_areaid_id
                                inner join business_locations_siteconfiguration ON business_locations_siteconfiguration.sc_id = item_management_itemmodel.im_siteid_id
                                where tg_stlocation = %s and tg_endlocation = %s and tg_endtime >= %s  and tg_endtime <= %s and cm_id = %s and im_areaid_id = %s and im_siteid_id = %s
                                ORDER BY tg_id;'''
        # print(pathtracker_query % ("'"+From_Date+"'", "'"+To_Date+"'", Sel_CatID, zone_name))
        with connection.cursor() as cursor:
            cursor.execute(pathtracker_query, [start_zonename, end_zonename, From_Date + ' 00:00:00', To_Date + ' 23:59:59', Sel_CatID, AreaId, SiteId])
            rows = cursor.fetchall()
        for row in rows:
            tg_id, im_name, tg_starttimefilter, tg_endtimefilter, tg_stlocation, tg_endlocation, tg_dwelltime = row
            in_outdata.append({
                "name": im_name,
                "entrytime": tg_starttimefilter,
                "exittime": tg_endtimefilter,
                "dwelltime": tg_dwelltime,
                "from": tg_stlocation,
                "to": tg_endlocation
            })  
        return JsonResponse({"inoutdata":in_outdata}, safe=False)

########################################################## DWELL TIME REPORT ###########################################################
@csrf_exempt
def DwellTime(request):
    if request.method =="POST":
        plntname = request.GET["plantname"]
        plantrow = PlantManagement.objects.get(pmcompanyname=plntname)
        plantid=plantrow.pmid
        data = json.loads(request.body)
        D_SiteId = data["dr_siteid"] # SITE
        D_AreaId = data["dr_areaid"] # AREA
        Dstart_zoneid = data["drstart_zoneid"]
        Dend_zoneid = data['drend_zoneid']
        D_CategoryId = data["dr_category"] # CATEGORY
        # D_Type = data["dr_dwelltype"]
        D_Operator1 = data["dr_dwelloperator1"] # DWELL TYPE
        D_Operand1 = data["dr_dwelloperand1"]
        D_FromDate = data["dr_frmdte"] # FROM DATE
        D_ToDate = data["dr_todte"] # TO DATE
        dwell_data = []
        OprndTime1 = str(D_Operand1)+":"+str(00)+":"+str(00)
        datequery = "tg_starttime>='"+str(D_FromDate)+"' AND tg_starttime<='"+str(D_ToDate)+"'"
        if D_Operator1 == "EQUALS":
            timequery = "tg_dwelltime='"+str(OprndTime1)+"'"
        elif D_Operator1 == "NOT EQUALS":
            timequery = "tg_dwelltime!='"+str(OprndTime1)+"'"
        elif D_Operator1 == "LESS THAN":
            timequery = "tg_dwelltime<'"+str(OprndTime1)+"'"
        elif D_Operator1 == "LESS THAN OR EQUALS":
            timequery = "tg_dwelltime<='"+str(OprndTime1)+"'"
        elif D_Operator1 == "MORE THAN":
            timequery = "tg_dwelltime>'"+str(OprndTime1)+"'"
        elif D_Operator1 == "MORE THAN OR EQUALS":
            timequery = "tg_dwelltime>='"+str(OprndTime1)+"'"
        start_zonename = ZoneConfiguration.objects.get(zn_id = Dstart_zoneid).zn_name
        end_zonename   = ZoneConfiguration.objects.get(zn_id = Dend_zoneid).zn_name        
        sql_query = '''
            select tg_id, im_name, DATE_PART ('day', tg_dwelltime) AS dwell_day, DATE_PART ('hour', tg_dwelltime ) AS dwell_hour, DATE_PART ('minutes', tg_dwelltime) AS dwell_min, tg_stlocation, tg_endlocation, bcn_macid, TO_CHAR(tg_endtime, 'YYYY-MM-DD HH:MM:SS') AS tg_endtimefilter, TO_CHAR(tg_starttime, 'YYYY-MM-DD HH:MM:SS') AS tg_starttimefilter, tg_dwelltime
            from tag_locationtracker_taglocationmodel inner join beacon_management_beaconmodel 
            on tag_locationtracker_taglocationmodel.tg_mac = beacon_management_beaconmodel.bcn_macid
            inner join item_management_itemmodel ON item_management_itemmodel.im_beaconid_id = beacon_management_beaconmodel.bcn_id
            inner join category_management_categorymodel ON item_management_itemmodel.im_categoryid_id = category_management_categorymodel.cm_id 
            inner join business_locations_areaconfiguration on item_management_itemmodel.im_areaid_id = %s
            inner join business_locations_siteconfiguration on item_management_itemmodel.im_siteid_id = %s
            where tg_stlocation = %s AND  tg_endlocation = %s AND tg_starttime>= %s AND tg_starttime<= %s AND tg_dwelltime> %s and cm_id = %s'''
        # print(sql_query %("'"+zone_name+"'", D_AreaId, D_SiteId, "'"+D_FromDate+"'", "'"+D_ToDate+"'", "'"+OprndTime1+"'", str(D_CategoryId)))
        for data in TagLocationModel.objects.raw(sql_query %(D_AreaId, D_SiteId, "'"+start_zonename+"'", "'"+end_zonename+"'", "'"+D_FromDate+"'", "'"+D_ToDate+"'", "'"+OprndTime1+"'", str(D_CategoryId))):
            dwell_data.append({"name":data.im_name,"entrytime":data.tg_starttimefilter,"exittime":data.tg_endtimefilter,"dwelltime":(str(int(data.dwell_day)) +'Day:'+ str(int(data.dwell_hour)) + 'Hour:' + str(int(data.dwell_min)))+'Min',"from":data.tg_stlocation,"to":data.tg_endlocation})
        return JsonResponse(dwell_data, safe=False)

########################################################## MOVEMENT PER LOCATION ##########################################################
@csrf_exempt
def MovementsPerLocation(request):
    if request.method =="POST":
        request_data = json.loads(request.body)
        start_zoneid = request_data["mpl_startlocation"]
        end_zoneid   = request_data['mpl_endlocation']
        MP_From = request_data["mpl_frmdte"]
        MP_To = request_data["mpl_todte"]
        MP_Category_id = request_data['mpl_category']
        start_zone = ZoneConfiguration.objects.get(zn_id = start_zoneid).zn_name
        end_zone   = ZoneConfiguration.objects.get(zn_id = end_zoneid).zn_name
        ItemRows = ItemModel.objects.filter(im_categoryid_id = MP_Category_id).values('im_beaconid_id', 'im_name', 'im_categoryid_id')
        Beacon_Macid = [BeaconModel.objects.get(bcn_id  = beacon_id ['im_beaconid_id']).bcn_macid for beacon_id in ItemRows]
        global Tag_data
        if MP_From != MP_To:
            Tag_data = TagLocationModel.objects.filter(tg_mac__in = Beacon_Macid, tg_stlocation = start_zone, tg_endlocation = end_zone, tg_starttime__range = (MP_From, MP_To)).order_by('-tg_starttime','-tg_endtime')
        else:
            Tag_data = TagLocationModel.objects.filter(tg_mac__in = Beacon_Macid, tg_stlocation = start_zone, tg_endlocation = end_zone, tg_starttime = MP_From).order_by('-tg_starttime','-tg_endtime')
        MovementsArray=[]
        for items in ItemRows:
            Beacon_ID = BeaconModel.objects.get(bcn_id = items['im_beaconid_id']).bcn_macid
            item_data = [data for data in Tag_data if data.tg_mac == Beacon_ID]
            if item_data:
                MovementsArray.append({
                "name": items['im_name'],
                "category": CategoryModel.objects.get(cm_id = items['im_categoryid_id']).cm_name,
                "movements": len(item_data),
                "lastmovements": item_data[0].tg_endtime
                })
    return JsonResponse({"mpl":MovementsArray},safe=False)

################################################## Assets Availability ###################################################
@csrf_exempt
def AssetAvailability(request):
    if request.method =="POST":
        plntname = request.GET["plantname"]
        plantrow = PlantManagement.objects.get(pmcompanyname=plntname)
        plantid=plantrow.pmid
        data = json.loads(request.body)
        AA_SiteId = data["aa_siteid"]
        AA_AreaId = data["aa_areaid"]
        AA_ZoneId = data["aa_zoneid"]
        AA_CategoryId = data["aa_category"]
        AA_FromDate = data["aa_frmdte"]
        AA_ToDate = data["aa_todte"]
        asset_data = []
        MPL_Query = '''select im_name, tg_stlocation, tg_endlocation, TO_CHAR(tg_starttime, 'YYYY-MM-DD HH:MM:SS') AS tg_starttimefilter, TO_CHAR(tg_endtime, 'YYYY-MM-DD HH:MM:SS') AS tg_endtimefilter, DATE_PART ('day', tg_dwelltime) AS dwell_day, DATE_PART ('hour', tg_dwelltime ) AS dwell_hour, DATE_PART ('minutes', tg_dwelltime) AS dwell_min
            from tag_locationtracker_taglocationmodel inner join beacon_management_beaconmodel
            on tag_locationtracker_taglocationmodel.tg_mac = beacon_management_beaconmodel.bcn_macid
            inner join item_management_itemmodel ON item_management_itemmodel.im_beaconid_id = beacon_management_beaconmodel.bcn_id
            inner join category_management_categorymodel ON item_management_itemmodel.im_categoryid_id = category_management_categorymodel.cm_id 
            inner join business_locations_areaconfiguration on item_management_itemmodel.im_areaid_id = business_locations_areaconfiguration.ar_id
            inner join business_locations_siteconfiguration on item_management_itemmodel.im_siteid_id = business_locations_siteconfiguration.sc_id
            where  im_zonecurrentid_id = %s and im_areaid_id = %s and im_siteid_id = %s and im_categoryid_id = %s and tg_starttime>= %s AND tg_starttime<= %s ;'''
        with connection.cursor() as cursor:
            cursor.execute(MPL_Query, [AA_ZoneId, AA_AreaId, AA_SiteId, AA_CategoryId, AA_FromDate + ' 00:00:00', AA_ToDate + ' 00:00:00'])
            rows = cursor.fetchall()
        for i in rows:
            # print(i)
            im_name, tg_stlocation, tg_endlocation, tg_startime, tg_endtime, dwell_day, dwell_hour, dwell_min = i
            # print(tg_startime)
            if dwell_day != None or dwell_hour != None or dwell_min != None :
                asset_data.append({"item_name":im_name,
                                "tg_stlocation":tg_stlocation,
                                "tg_starttime":tg_startime,
                                "tg_endlocation":tg_endlocation,
                                "tg_endtime":tg_endtime,
                                "tg_dwelltime":  str(int(dwell_day)) +"Day:"+str(int(dwell_hour))+"Hour:"+ str(int(dwell_min))+"Min"
                                })
        return JsonResponse(asset_data, safe=False)

############################################## monthly report ################################################
@csrf_exempt
def movement_countdetails(request):
    if request.method =="POST":
        request_data = json.loads(request.body)
        start_zoneid = request_data["mpl_startlocation"]
        end_zoneid   = request_data['mpl_endlocation']
        MP_From = request_data["mpl_frmdte"]
        MP_To = request_data["mpl_todte"]
        MP_itemname = request_data['mpl_name']
        start_zone = ZoneConfiguration.objects.get(zn_id = start_zoneid).zn_name
        end_zone   = ZoneConfiguration.objects.get(zn_id = end_zoneid).zn_name
        ItemRows = ItemModel.objects.filter(im_name = MP_itemname).values('im_beaconid_id', 'im_name', 'im_categoryid_id').order_by('im_name')
        Beacon_Macid = [BeaconModel.objects.get(bcn_id  = beacon_id ['im_beaconid_id']).bcn_macid for beacon_id in ItemRows]
        global Tag_data
        if MP_From != MP_To:
            Tag_data = TagLocationModel.objects.filter(tg_mac__in = Beacon_Macid, tg_stlocation = start_zone, tg_endlocation = end_zone, tg_starttime__range = (MP_From, MP_To)).order_by('-tg_starttime','-tg_endtime').values("tg_stlocation", "tg_endlocation", "tg_starttime", "tg_endtime")
        else:
            Tag_data = TagLocationModel.objects.filter(tg_mac__in = Beacon_Macid, tg_stlocation = start_zone, tg_endlocation = end_zone, tg_starttime = MP_From).order_by('-tg_starttime','-tg_endtime').values("tg_stlocation", "tg_endlocation", "tg_starttime", "tg_endtime")
        MovementsArray=[]
        # print(Tag_data)
        for items in Tag_data:
                MovementsArray.append({
                "mpl_from": items['tg_stlocation'],
                "mpl_from_time": items['tg_starttime'],
                "mpl_to": items['tg_endlocation'],
                "mpl_to_time": items['tg_endtime']
                })
    return JsonResponse({"mplcount":MovementsArray},safe=False)

@csrf_exempt
def weekly_wise(request):
    if request.method == "POST":
        # try:
            # Parse the incoming JSON data
        API_data = json.loads(request.body)
        week_startdate = API_data['startdate']
        week_enddate = API_data['enddate']

        # Convert string dates to datetime objects using pandas
        start_date = pd.to_datetime(week_startdate)
        end_date = pd.to_datetime(week_enddate)

        # Generate the date range (using pd.date_range for the weeks)
        date_range = pd.date_range(start=start_date, end=end_date)

        # Get all zones
        zone_location = ZoneConfiguration.objects.all()

        # Pre-fetch all TagLocationModel objects that are within the date range and related to zones
        tag_data = TagLocationModel.objects.filter(
            tg_starttime__date__range=[start_date.date(), end_date.date()],
            tg_stlocation__in=[zone.zn_name for zone in zone_location]
        ).values('tg_starttime__date', 'tg_stlocation').annotate(
            count=Count('tg_id')
        )
        
        # print(tag_data)
        # Create a dictionary of the results to avoid multiple loops
        tag_counts = {}
        for data in tag_data:
            tag_counts[(data['tg_starttime__date'], data['tg_stlocation'])] = data['count']
        # print(tag_counts)
        # Prepare the response list
        week_list = []
        # print(tag_counts)
        # Iterate over each date and zone to build the result
        for date in date_range:
            inwards = 0
            outwards = 0

            # Iterate over each zone and aggregate the counts
            for zone in zone_location:
                # Use the pre-fetched count data from tag_counts

                count = tag_counts.get((date.date(), zone.zn_name), 0)

                # Add the count to inwards or outwards based on the zone definition
                if zone.zn_definition == 'Inward':
                    inwards += count
                elif zone.zn_definition == 'Outward':
                    outwards += count

            # Append the result for this date
            week_list.append({
                "date": date.date(),
                "inwards": inwards,
                "outwards": outwards
            })
        # Return the final result as a JSON response
        return JsonResponse(week_list, safe=False)

####################### monthly outwards dispatch count ################################
@csrf_exempt
def monthly_outwards(request):
    if request.method == 'POST':
        current_year   = int(json.loads(request.body)['year'])
        # current_year  = (datetime.datetime.today()).date().year
        Zone_location  = ZoneConfiguration.objects.filter(zn_definition = 'Outward')
        outwards = 0; month_list = []
        week_data = TagLocationModel.objects.filter(tg_endtime__year = current_year,
                                                    tg_endtime__month__in = [mon for mon in range(1, 13)]
                                                    ,tg_endlocation__in = [zone_name.zn_name for zone_name in Zone_location]).values('tg_endtime__month').annotate(
            count=Count('tg_id'))
        # print(week_data)
        for mon in range(0, 12):
            try:
                month_list.append({"month" : calendar.month_abbr[mon+1],  "outwards":week_data[mon]['count']})
            except:
                month_list.append({"month" : calendar.month_abbr[mon+1],  "outwards":0})
        return JsonResponse (month_list, safe = False)