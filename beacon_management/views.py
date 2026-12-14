from django.http.response import JsonResponse
from django.shortcuts import render
from rest_framework import viewsets
from beacon_management.models import BeaconModel
from rest_framework.response import Response
from beacon_management.serializers import BeaconSerializer

# Create your views here.
'''
def beacondata(request):
    if request.method == "GET":
        print("data")
        return JsonResponse("Data",safe=False)

    elif request.method == "POST":
        print("Post data")
        return JsonResponse("Post JsonResponse",safe=False)
        '''

class BeaconViewset(viewsets.ModelViewSet):
    serializer_class = BeaconSerializer
    def get_queryset(self):
        beacondata = BeaconModel.objects.all()
        return beacondata

    def create(self, request,*args,**kwargs):
        plntname = request.GET["plantname"]
        beacondata = request.data
        bcnmacid = beacondata["bcn_macid"]
        # print(bcnmacid)
        bcnrow = BeaconModel.objects.all().order_by("bcn_macid")
        count=0
        for s in bcnrow:
            if bcnmacid == s.bcn_macid:
                count+=1
                break
        if count == 0:
            new_beacon = BeaconModel.objects.create(bcn_code=beacondata["bcn_code"]
                                                ,bcn_macid=beacondata["bcn_macid"]
                                                    )
            new_beacon.save()
            serializer = BeaconSerializer(new_beacon)
            return Response (serializer.data)
        else:
            return Response("Data Already Exisits")

    def put(self, request):
        plntname=request.GET["plantname"]
        # plntname = request.query_params["plantname"]
        data = request.data
        #GETTING THE ROW TO UPDATE USING THE CODE
        updaterow = BeaconModel.objects.get(bcn_code=data["bcn_code"])
        #CHANGING THE DATA'S IN THE ROW
        updaterow.bcn_macid = data["bcn_macid"]
        #SAVING THE CHANGED ROW TO THE DATABASE
        updaterow.save()
        #RETURNING THE SAVED DATA AS A JSON RESPONSE
        serializer = BeaconSerializer(updaterow)
        return Response(serializer.data)
