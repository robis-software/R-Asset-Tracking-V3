import json
from django.shortcuts import render
from django.http.response import JsonResponse
from django.views.decorators.csrf import csrf_exempt
from item_management.models import ItemModel
from plant_management.models import PlantManagement
from business_locations.models import ZoneConfiguration
from datetime import datetime
# Create your views here.
@csrf_exempt
def inhousePresene(request):
    if request.method == 'POST':
        data = []
        dict = {}
        # plntname = request.GET["plantname"]
        nod_present = (json.loads(request.body))['nod']
        print(nod_present)
        # # print(plntname)
        # plantrow = list(PlantManagement.objects.filter(pmcompanyname=plntname).values('pmid'))
        # # print(plantrow)
        # plantid=(plantrow[0])['pmid']
        # # print(plantid)
        # zoneid = list(ZoneConfiguration.objects.filter(zn_companyid=plantid).values('zn_name'))
        zoneid = list(ZoneConfiguration.objects.filter().values('zn_name'))
        for zone in zoneid:
            if('IN' in zone['zn_name']):
                # znid = (list(ZoneConfiguration.objects.filter(zn_companyid=plantid, zn_name=zone['zn_name']).values('zn_id'))[0])['zn_id']
                znid = (list(ZoneConfiguration.objects.filter(zn_name=zone['zn_name']).values('zn_id'))[0])['zn_id']

        # print(znid)
        # itemdata = list(ItemModel.objects.filter(im_companyid= plantid, im_zonecurrentid=znid).values('im_name', 'im_lastupdated').order_by('im_categoryid'))
        itemdata = list(ItemModel.objects.filter(im_zonecurrentid=znid).values('im_name', 'im_firstupdate').order_by('im_categoryid'))
        for item in itemdata:
            itemname = item['im_name']
            lastupdatedtime = item['im_firstupdate']
            # print(itemname, lastupdatedtime)
            # print((datetime.now() - lastupdatedtime).days)
            presence_days = (datetime.now() - lastupdatedtime).days
            if presence_days > nod_present:
                dict = {
                    'itemname': itemname,
                    'presence_days': presence_days,
                    'lastupdatedtime': lastupdatedtime
                }
                data.append(dict)
        return JsonResponse(data, safe=False)
