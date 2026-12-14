from django.http.response import JsonResponse
from django.shortcuts import render
from plant_management.models import PlantManagement
from item_management.models import ItemModel
from business_locations.models import AreaConfiguration,SiteConfiguration,LocationType,ZoneConfiguration
from category_management.models import CategoryModel
from condition_management.models import ConditionModel
from status_management.models import StatusModel
from django.views.decorators.csrf import csrf_exempt

# Create your views here.
@csrf_exempt
def assetdata(request):
    if request.method == "GET":
        plntname = request.GET["plantname"]
        #Plant Name and Asset Count in Plant
        plantrow = PlantManagement.objects.get(pmcompanyname=plntname)
        plantid=plantrow.pmid
        asset_plant = ItemModel.objects.filter(im_companyid_id=plantid).count()
        #New Logic to Get the Sitewise datasheet
        site_row = SiteConfiguration.objects.filter(sc_companyid_id=plantid).values("sc_name","sc_id").order_by("sc_id")
        # for site in site_row:
        # print(site_row)
        out_data=[]
        for site in site_row:
            site_items= ItemModel.objects.filter(im_companyid_id=plantid,im_siteid_id=site["sc_id"]).values('im_name'
                                                                                                            ,'im_areaid_id'
                                                                                                            ,'im_zonecurrentid_id'
                                                                                                            ,'im_conditionid_id'
                                                                                                            ,'im_statusid_id')
            site_areas = ItemModel.objects.filter(im_companyid_id=plantid,im_siteid_id=site["sc_id"]).values('im_areaid_id').distinct()
            # print(site_areas)
            site_name = site["sc_name"]
            site_assetcount=site_items.count()
            # print(site_name,site_assetcount)
            area_array=[]
            for area in site_areas:
                area_items = ItemModel.objects.filter(im_companyid_id=plantid
                                                     ,im_siteid_id=site["sc_id"]
                                                     ,im_areaid_id=area["im_areaid_id"]).values("im_name","im_zonecurrentid_id")
                areaname_row = AreaConfiguration.objects.filter(ar_id=area["im_areaid_id"]).values("ar_name")
                area_name = areaname_row[0]["ar_name"]
                area_count = area_items.count()
                area_zones = ItemModel.objects.filter(im_companyid_id=plantid
                                                     ,im_siteid_id=site["sc_id"]
                                                     ,im_areaid_id=area["im_areaid_id"]).values('im_zonecurrentid_id').distinct()
                # area_array.append({"area":area_name,"count":area_count})
                #Logic to calculate the status
                status_zones = ItemModel.objects.filter(im_companyid_id=plantid
                                                     ,im_siteid_id=site["sc_id"]
                                                     ,im_areaid_id=area["im_areaid_id"]).values('im_statusid_id').distinct()
                status_array=[]
                for status in status_zones:
                    status_items = ItemModel.objects.filter(im_companyid_id=plantid
                                                     ,im_siteid_id=site["sc_id"]
                                                     ,im_areaid_id=area["im_areaid_id"]
                                                     ,im_statusid_id=status["im_statusid_id"])
                    statusname_row = StatusModel.objects.filter(st_id=status["im_statusid_id"]).values("st_name")
                    status_name = statusname_row[0]["st_name"]
                    status_count = status_items.count()
                    status_array.append({"StatusName":status_name,"Count":status_count})
                # area_array.append({"area":area_name,"count":area_count,"status":status_array})
                # print(area_zones)
                zone_array=[]
                for zone in area_zones:
                    zone_items = ItemModel.objects.filter(im_companyid_id=plantid
                                                          ,im_siteid_id=site["sc_id"]
                                                     ,im_areaid_id=area["im_areaid_id"]
                                                     ,im_zonecurrentid_id=zone["im_zonecurrentid_id"])
                    zonename_row = ZoneConfiguration.objects.filter(zn_id=zone["im_zonecurrentid_id"]).values("zn_name")
                    zone_name = zonename_row[0]["zn_name"]
                    zone_count = zone_items.count()
                    # zone_array.append({"zone":zone_name,"count":zone_count})
                    category_zones = ItemModel.objects.filter(im_companyid_id=plantid
                                                          ,im_siteid_id=site["sc_id"]
                                                     ,im_areaid_id=area["im_areaid_id"]
                                                     ,im_zonecurrentid_id=zone["im_zonecurrentid_id"]).values("im_categoryid_id").distinct()
                    condition_zones = ItemModel.objects.filter(im_companyid_id=plantid
                                                          ,im_siteid_id=site["sc_id"]
                                                     ,im_areaid_id=area["im_areaid_id"]
                                                     ,im_zonecurrentid_id=zone["im_zonecurrentid_id"]).values("im_conditionid_id").distinct()
                    # CATEGORY NAMES and CATEGORY COUNTS
                    category_array=[]
                    #CONDITION NAMES and CONDITION COUNTS
                    condition_array=[]
                    for condition in condition_zones:
                        conditionname_items = ItemModel.objects.filter(im_companyid_id=plantid
                                                          ,im_siteid_id=site["sc_id"]
                                                     ,im_areaid_id=area["im_areaid_id"]
                                                     ,im_zonecurrentid_id=zone["im_zonecurrentid_id"]
                                                     ,im_conditionid_id=condition["im_conditionid_id"])
                        conditionname_row = ConditionModel.objects.filter(cdn_id=condition["im_conditionid_id"]).values("cdn_name")
                        condition_name = conditionname_row[0]["cdn_name"]
                        condition_count = conditionname_items.count()
                        condition_array.append({"Condition":condition_name,"ConditionData":condition_count})
                    #Zone, Condition, Category names and Count
                    zone_array.append({"zone":zone_name,"ZoneCount":zone_count
                                      ,"ZoneData":condition_array
                                      })
                #######################################################################################################
                area_array.append({"Area":area_name,"AreaCount":area_count,"AreaData":zone_array})
                out_data.append({"Site":site_name,"SiteCount":site_assetcount
                                ,"SiteData":area_array, "StatusChart":status_array})
        return JsonResponse(out_data,safe=False)

@csrf_exempt
def statuschart(request):
    if request.method == 'GET':
        plntname = request.GET["plantname"]
        #Plant Name and Asset Count in Plant
        plantrow = PlantManagement.objects.get(pmcompanyname=plntname)
        plantid=plantrow.pmid
        asset_plant = ItemModel.objects.filter(im_companyid_id=plantid).count()
        #New Logic to Get the Sitewise datasheet
        site_row = SiteConfiguration.objects.filter(sc_companyid_id=plantid).values("sc_name","sc_id").order_by("sc_id")
        # print(site_row)
        out_data=[]; status_array = ""
        for site in site_row:
            site_items= ItemModel.objects.filter(im_companyid_id=plantid,im_siteid_id=site["sc_id"]).values('im_name'
                                                                                                            ,'im_areaid_id'
                                                                                                            ,'im_zonecurrentid_id'
                                                                                                            ,'im_conditionid_id'
                                                                                                            ,'im_statusid_id')
            site_areas = ItemModel.objects.filter(im_companyid_id=plantid,im_siteid_id=site["sc_id"]).values('im_areaid_id').distinct()
            # print(site_areas)
            site_name = site["sc_name"]
            site_assetcount=site_items.count()
            # print(site_name,site_assetcount)
            area_array=[]
            for area in site_areas:
                area_items = ItemModel.objects.filter(im_companyid_id=plantid
                                                     ,im_siteid_id=site["sc_id"]
                                                     ,im_areaid_id=area["im_areaid_id"]).values("im_name","im_zonecurrentid_id")
                areaname_row = AreaConfiguration.objects.filter(ar_id=area["im_areaid_id"]).values("ar_name")
                area_name = areaname_row[0]["ar_name"]
                area_count = area_items.count()
                area_zones = ItemModel.objects.filter(im_companyid_id=plantid
                                                     ,im_siteid_id=site["sc_id"]
                                                     ,im_areaid_id=area["im_areaid_id"]).values('im_zonecurrentid_id').distinct()
                # area_array.append({"area":area_name,"count":area_count})
                #Logic to calculate the status
                status_zones = ItemModel.objects.filter(im_companyid_id=plantid
                                                     ,im_siteid_id=site["sc_id"]
                                                     ,im_areaid_id=area["im_areaid_id"]).values('im_statusid_id').distinct()
                status_array=[]
                for status in status_zones:
                    status_items = ItemModel.objects.filter(im_companyid_id=plantid
                                                     ,im_siteid_id=site["sc_id"]
                                                     ,im_areaid_id=area["im_areaid_id"]
                                                     ,im_statusid_id=status["im_statusid_id"])
                    statusname_row = StatusModel.objects.filter(st_id=status["im_statusid_id"]).values("st_name")
                    status_name = statusname_row[0]["st_name"]
                    status_count = status_items.count()
                    status_array.append({"StatusName":status_name,"Count":status_count})
    return JsonResponse(status_array, safe = False)