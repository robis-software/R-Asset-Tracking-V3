import json
from django.http.response import JsonResponse
from django.shortcuts import render
from item_management.models import ItemModel
from django.core.serializers.json import DjangoJSONEncoder
import datetime
import pytz
#from django.utils import timezone
from django.core import serializers
from item_management.serializers import ItemSerializer

# Create your views here.
def LongDwell(request):
    if request.method=="GET":
        item_data = ItemModel.objects.all()
        # print(item_data)
        long_dwell=[]
        for data in item_data:
            crnt_dt_time=datetime.datetime.now(pytz.timezone('Asia/Calcutta'))
            tz = pytz.timezone('UTC')
            aware_datetime = tz.localize(data.im_lastupdated.replace(tzinfo=None))
            date_time=(crnt_dt_time) - (aware_datetime)
            # print(crnt_dt_time,data.im_lastupdated)
            # print(date_time)
            # print(date_time.total_seconds())
            diff_secs = date_time.total_seconds()
            if diff_secs>=172800:
                # print(data.__dict__)
                long_dwell.append(data.__dict__)
                # print(type(data.__dict__))
            # else:
                # print("This is the difference:",diff_secs,crnt_dt_time,aware_datetime)
        # print(long_dwell)
        # json_data = serializers.serialize('json',long_dwell)
        # print(json_data)
        json_data = ItemSerializer(long_dwell,many=True)
        # print(json_data)
        return JsonResponse(json_data.data,safe=False)