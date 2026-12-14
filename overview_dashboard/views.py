from django.http.response import JsonResponse
from rest_framework import viewsets
from item_management.models import ItemModel
from tag_locationtracker.models import  TagLocationModel
from tag_locationtracker.serializers import TagLocationSerializer
from item_management.serializers import ItemSerializer
from business_locations.models import ZoneConfiguration, AreaConfiguration, SiteConfiguration
from reader_management.models import ReaderModel
from django.db.models import Q
from datetime import date, datetime
from condition_management.models import ConditionModel
from status_management.models import StatusModel
from category_management.models import CategoryModel
from plant_management.models import PlantManagement
from tag_locationtracker.models import  TagLocationModel
from django.db.models import Q
from beacon_management.models import BeaconModel
import json
from django.views.decorators.csrf import csrf_exempt
from maintenance.models import Maintenance
from django.db.models import Count

def zonelocation(row):
    Locations=[]
    for zoneid in row:
        # print(zoneid)
        zonename = ZoneConfiguration.objects.get(pk=zoneid['bg_zoneid_id'])
        # print(zonename.zn_name)
        Locations.append(zonename.zn_name)
    return Locations

@csrf_exempt
def overviewdata(request):
    if request.method=="POST":
        plntname = request.GET["plantname"]
        plantrow = PlantManagement.objects.get(pmcompanyname=plntname)
        plantid=plantrow.pmid
        data=json.loads(request.body)
        tbl_date=data["date"]
        # tbl_date = '2024-12-30'
        # tbl_date = str(datetime.now().date)
        # print(tbl_date)
        # #################### Getting the History of Inwards and Outwards Count ########################
        inwards_idlist  = ZoneConfiguration.objects.filter(zn_definition = 'Inward').values('zn_id')
        outwards_idlist = ZoneConfiguration.objects.filter(zn_definition = 'Outward').values('zn_id')
        inwards  = ItemModel.objects.filter(im_zonecurrentid_id__in = inwards_idlist).count()
        outwards = ItemModel.objects.filter(im_zonecurrentid_id__in = outwards_idlist).count()
        # print(inwards, outwards)
        # # Code to get the LastIn time
        try:
            inwardupdtrow = ReaderModel.objects.filter(bg_inorout="Inward" , bg_companyid_id=plantid).values('bg_lastupdt','bg_zoneid').latest('bg_lastupdt')
            InLastUpdate = inwardupdtrow["bg_lastupdt"].strftime("%Y-%m-%d %H:%M")
        except:
            InLastUpdate="00:00:00"
        #code to get the LastOut time
        try:
            outwardupdtrow = ReaderModel.objects.filter(bg_inorout="Outward",bg_companyid_id=plantid).values('bg_lastupdt','bg_zoneid').latest('bg_lastupdt')
            OutLastUpdate = outwardupdtrow["bg_lastupdt"].strftime("%Y-%m-%d %H:%M")
        except:
            OutLastUpdate="00:00:00"
    # Parse the date once and reuse for year, month, and day extraction
    tdy_date_prsed = datetime.strptime(tbl_date, "%Y-%m-%d")
    table_tdy_yr = tdy_date_prsed.year
    table_tdy_mnth = tdy_date_prsed.month
    table_tdy_dte = tdy_date_prsed.day
    # Pre-fetch related data in a single query to reduce queries within loops
    TableData = []
    ZoneConfiguration_prefetched = ZoneConfiguration.objects.all().order_by('zn_id')
    BeaconModel_prefetched = BeaconModel.objects.all().order_by('bcn_id')
    ItemModel_prefetched = ItemModel.objects.select_related('im_conditionid', 'im_categoryid').all()
    # print(ItemModel_prefetched.query)
    CategoryModel_prefetched = CategoryModel.objects.all().order_by('cm_id')
    ConditionModel_prefetched = ConditionModel.objects.all().order_by('cdn_id')
    Table_Readerrow = ReaderModel.objects.filter(Q(bg_inorout="Inward") | Q(bg_inorout="Outward"))
    # Create dictionaries for fast lookups instead of querying the database inside the loop
    zone_dict = {zone.zn_id: zone.zn_name for zone in ZoneConfiguration_prefetched}
    beacon_dict = {beacon.bcn_macid: beacon.bcn_id for beacon in BeaconModel_prefetched}
    item_dict = {item.im_beaconid_id: item for item in ItemModel_prefetched}
    # print(item_dict)
    # Create dictionaries for category and condition names to avoid redundant queries
    category_dict = {category.cm_id: category.cm_name for category in CategoryModel_prefetched}
    condition_dict = {condition.cdn_id: condition.cdn_name for condition in ConditionModel_prefetched}
    # Now process the records
    Tot_LastInward = 0; Tot_LastOutward = 0
    for reader in Table_Readerrow:
        Zone_Name = zone_dict.get(reader.bg_zoneid_id)  # Efficient lookup from pre-fetched data
        # Filter only the relevant movements
        # print(table_tdy_yr, table_tdy_mnth, table_tdy_dte)
        Last_Movements = TagLocationModel.objects.filter(
            tg_stlocation=Zone_Name,
            tg_starttime__year=table_tdy_yr,
            tg_starttime__month=table_tdy_mnth,
            tg_starttime__day=table_tdy_dte
        )
        # print(Last_Movements)
        if reader.bg_inorout == 'Inward':
            Tot_LastInward = Last_Movements.count()
        elif reader.bg_inorout == 'Outward':
            Tot_LastOutward = Last_Movements.count()
        for movement in Last_Movements:
            Mac_Id = movement.tg_mac
            LastSeen_Time = movement.tg_starttime.strftime("%Y %b %d, %H:%M:%S %p")
            # Fetch Beacon ID and use the pre-fetched dictionary for fast lookup
            Beacon_ID = beacon_dict.get(Mac_Id)
            # Get item information with pre-fetched data
            item_row = item_dict.get(Beacon_ID)
            # print(item_row)
            if item_row:
                Item_Name = item_row.im_name
                ConditionName = condition_dict.get(item_row.im_conditionid_id)
                CategoryName = category_dict.get(item_row.im_categoryid_id)
                TableData.append({
                    "ItemName": Item_Name,
                    "Status": ConditionName,
                    "Category": CategoryName,
                    "Location": movement.tg_stlocation,
                    "LastSeen": LastSeen_Time
                })
    return JsonResponse({"Cards":[{"Total_Assets":inwards + outwards
                                     ,"In_Assets":inwards
                                     ,"Out_Assets":outwards
                                    ,"Cur_In_Assets":Tot_LastInward
                                    ,"currInDate":InLastUpdate
                                    ,"Cur_Out_Assets":Tot_LastOutward
                                    ,"currOutDate":OutLastUpdate
                                    }
                                   ],
                        "Recent_Transaction":TableData}, safe=False)

############################################# Getting Vendor Detials ####################################################
@csrf_exempt
def vendor_wise(request):
    if request.method == 'POST':
        vendor_APIList = []
        vendor_list = CategoryModel.objects.values('cm_vendorname').distinct('cm_vendorname')
        for vendor_name in vendor_list:
            count = ItemModel.objects.filter(im_categoryid__cm_vendorname = vendor_name['cm_vendorname']).count()
            vendor_APIList.append({"vendor_name": vendor_name['cm_vendorname'], "category_count":count})
    # print(vendor_APIList)
    return JsonResponse(vendor_APIList, safe = False)

@csrf_exempt
def assets_count(request):
    assets_list = []
    val = ItemModel.objects.filter(im_lastupdated__isnull=False).order_by('-im_lastupdated').only('im_lastupdated').first()
    input_date =  val.im_lastupdated
    # Convert string to datetime object
    # dt_object = datetime.strptime(input_date, "%Y-%m-%d %H:%M:%S")
    # Convert to desired format
    inwards_idlist  = ZoneConfiguration.objects.filter(zn_definition = 'Inward').values('zn_id')
    outwards_idlist = ZoneConfiguration.objects.filter(zn_definition = 'Outward').values('zn_id')
    inwards  = ItemModel.objects.filter(im_zonecurrentid_id__in = inwards_idlist).count()
    outwards = ItemModel.objects.filter(im_zonecurrentid_id__in = outwards_idlist).count()
    formatted_date = input_date.strftime("%d %b %Y %H:%M")
    assets_list.append({
                        "lastcapture_time" : ("Last Update:  "+str(formatted_date)),
                        "nofzones" :ZoneConfiguration.objects.values('zn_id').count(),
                        "nofitems":inwards + outwards,
                        "nofareas":AreaConfiguration.objects.values('ar_id').count(),
                        "nofsites":SiteConfiguration.objects.values('sc_id').count()
                        })
    return JsonResponse(assets_list, safe = False)

########################################### Getting category wise inwards & outwards split count ###############################################################
@csrf_exempt
def category_name(request):
 if request.method == 'POST':
    inward_outward  = list(ReaderModel.objects.filter(Q(bg_inorout = 'Inward') |  Q(bg_inorout = 'Outward')).values('bg_id', 'bg_gatewayname', 'bg_inorout'))
    current_date = (datetime.today()).date()
    current_month = current_date.month
    current_year  = current_date.year
    current_day = current_date.day
    # current_month = 10
    # current_year  = 2024
    # current_day = 9
    category_table = []; category_nm = []; TotalCount = []
    categoryname = CategoryModel.objects.values('cm_id','cm_name').order_by('cm_name')
    In_Ward = 0; Out_Ward = 0
    for cn in categoryname:
        Total_count = ItemModel.objects.filter(im_categoryid_id = cn['cm_id']).count()
        for in_out in inward_outward:
            count = ItemModel.objects.filter(im_lastupdated__month = current_month,
                                            im_lastupdated__year  = current_year,
                                            im_lastupdated__day   = current_day, 
                                            im_zonecurrentid_id   = in_out['bg_id'],
                                            im_categoryid_id      = cn['cm_id']
                                            ).count()
            if in_out['bg_inorout'] == 'Inward':
                In_Ward = count
            if in_out['bg_inorout'] == 'Outward':
                Out_Ward = count
        category_table.append({"CategoryName":cn['cm_name'],"Total":Total_count,  "IN":In_Ward, "OUT":Out_Ward})
        category_nm.append(cn['cm_name'])
        TotalCount.append(Total_count)
    cat_total = sum(TotalCount)
    return JsonResponse({"Location_Wise":category_table, "Category_Wise":{"categoryname":category_nm, "totalcount":TotalCount}, "TotalCount":cat_total}, safe = False)

#############################################  Category Count Details #####################################################
@csrf_exempt
def category_namecount(request):
    if request.method == 'POST':
        API_data = json.loads(request.body)
        current_date = (datetime.today()).date()
        current_month = current_date.month
        current_year  = current_date.year
        current_day = current_date.day
        # current_month = 10
        # current_year  = 2024
        # current_day = 9
        categoryname_id = CategoryModel.objects.get(cm_name = API_data['cat_name']).cm_id
        if API_data['zone_location'] == 'inwards':
            API_data['zone_location'] = 'Inward'
        else:
            API_data['zone_location'] = 'Outward'
        zone_id  = ReaderModel.objects.get(bg_inorout = API_data['zone_location']).bg_id
        Zone_list = []
        count_data = ItemModel.objects.filter(im_lastupdated__month = current_month,
                                        im_lastupdated__year  = current_year,
                                        im_lastupdated__day   = current_day,
                                        im_zonecurrentid_id   = zone_id,
                                        im_categoryid_id      = categoryname_id
                                        ).values('im_name', 'im_lastupdated')
        Zone_list.append({"item_name":[data['im_name'] for data in count_data], "lastread_time":[data['im_lastupdated'] for data in count_data]})
        return JsonResponse(Zone_list, safe = False)

################################## Reader Status #################################################
# @csrf_exempt
# def reader_status(request):
#     if request.method == 'POST':
#         reader_status = []
#         current_time = datetime.now()
#         reader_time = ReaderModel.objects.values('bg_lastupdt', 'bg_gatewayname')
#         for data in reader_time:
#             last_updatedtime = abs(current_time - data['bg_lastupdt'])
#             if (last_updatedtime.total_seconds()/60) > 30:
#                status = "Inactive"
#                reader_status.append({"status": status, "ReaderName":data['bg_gatewayname']})
#             else:
#                status = "Active"
#                reader_status.append({"status": status, "ReaderName":data['bg_gatewayname']})
#     return JsonResponse(reader_status, safe = False)
