from django.shortcuts import render
from django.http import HttpResponse, JsonResponse
from django.views.decorators.csrf import csrf_exempt
from datetime import datetime, timezone, timedelta
from item_management.models import ItemModel
import json
from business_locations.models import ZoneConfiguration, AreaConfiguration
import pytz

# Create your views here.
@csrf_exempt
def mapview(request):
    if request.method == 'POST':
        API_data = json.loads(request.body)
        category_id = API_data['cat_id']
        area_id     = API_data['area_id']
        site_id     = API_data['site_id']
        current_time = datetime.today()
        zone_list = []
        # Define a timezone (e.g., 'US/Eastern')
        ist_timezone = pytz.timezone('Asia/Kolkata')
        # Convert the naive datetime to the specified timezone
        localized_datetime = ist_timezone.localize(current_time)
        # localized_datetime = '2022-09-02 19:12:45.355+05:30'
        area_latilongi = AreaConfiguration.objects.get(ar_id = area_id)
        ar_latitude = area_latilongi.ar_latitude
        area_latilongi = area_latilongi.ar_longitude
        zone_idlist = ZoneConfiguration.objects.values('zn_id', 'zn_name', 'zn_latitude', 'zn_longitude')
        for data in zone_idlist:
            item_data = [i['im_name'] for i in ItemModel.objects.filter(im_categoryid_id = category_id, im_siteid_id = area_id, im_areaid_id = site_id, im_lastupdated  = localized_datetime, im_zonecurrentid_id = data['zn_id']).values('im_name', 'im_zonecurrentid_id')]
            zone_list.append({"zonename":data['zn_name'],"category_details":item_data, "latitude":data['zn_latitude'], "longitude":data['zn_longitude']})
        return JsonResponse({"area_latilongi":{"latitude":ar_latitude, "longitude":area_latilongi}, "zone":zone_list}, safe = False)
    else:
        return JsonResponse("Invalid Method Found", safe = False)
