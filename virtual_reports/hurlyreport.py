from django.http.response import JsonResponse
from django.views.decorators.csrf import csrf_exempt
from tag_locationtracker.models import TagLocationModel
import json
from datetime import datetime
from reader_management.models import ReaderModel
from django.db.models import Q, Count

@csrf_exempt
def hrlyreport(request):
    if request.method == 'POST':
        client_data = json.loads(request.body)
        client_date = datetime.strptime(client_data['date'], '%Y-%m-%d').date()
        client_yr = client_date.year
        client_mnth = client_date.month
        client_dte = client_date.day
        hour_list = [hr for hr in range(0, 24)]
        hourly_values = []
        # Fetch inwards and outwards locations
        inwards_locations = ReaderModel.objects.filter(bg_inorout='Inward').values_list('bg_gatewayname', flat=True)
        outwards_locations = ReaderModel.objects.filter(bg_inorout='Outward').values_list('bg_gatewayname', flat=True)
        # Fetch all required data in a single query
        tags = TagLocationModel.objects.filter(
            tg_endtime__year=client_yr,
            tg_endtime__month=client_mnth,
            tg_endtime__day=client_dte
        ).values('tg_endlocation', 'tg_endtime__hour').annotate(count=Count('tg_id'))
        # print(tags)
        tags_by_hour = {}
        for tag in tags:
            hour = tag['tg_endtime__hour']
            location = tag['tg_endlocation']
            count = tag['count']
            if hour not in tags_by_hour:
                tags_by_hour[hour] = {'in': 0, 'out': 0}
            if location in inwards_locations:
                tags_by_hour[hour]['in'] += count
            if location in outwards_locations:
                tags_by_hour[hour]['out'] += count
        for hour in hour_list:
            hour_data = str(hour) + "-" + str(hour+1)
            # hour_data = str(hour)
            inwards_count = tags_by_hour.get(hour, {}).get('in', 0)
            outwards_count = tags_by_hour.get(hour, {}).get('out', 0)
            hourly_values.append({"lable": hour_data, "In": inwards_count, "Out": outwards_count})
        return JsonResponse({"hourlychart": hourly_values}, safe=False)