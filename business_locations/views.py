from django.shortcuts import render
from django.http.response import JsonResponse
from django.views.decorators.csrf import csrf_exempt
from rest_framework.parsers import JSONParser
from business_locations.models import LocationType,SiteConfiguration,AreaConfiguration,ZoneConfiguration
from business_locations.serializers import LocationTypeSerializer,SiteSerializer,AreaSerializer,ZoneSerializer
from rest_framework import viewsets
from plant_management.models import PlantManagement
from rest_framework.response import Response
# Create your views here.

'''@csrf_exempt
def location(request):
    if request.method=="GET":
        lctndata = LocationType.objects.all()
        serializingdata = LocationTypeSerializer(lctndata,many=True)
        return JsonResponse(serializingdata.data,safe=False)
    elif request.method=="POST":
        lctndata = JSONParser().parse(request)
        locationcode = lctndata["lc_code"]
        count=0
        lctnrow = LocationType.objects.all().order_by('lc_code')
        for s in lctnrow:
            if locationcode == s.lc_code:
                count+=1
        if count==0:
            serializeddata = LocationTypeSerializer(data=lctndata,partial=True)
            if serializeddata.is_valid():
                serializeddata.save()
            return JsonResponse("Response Saved Successfully",safe=False)

        else:
            return JsonResponse("Response Already Exist",safe=False)  

@csrf_exempt
def sitedata(request):
    if request.method == "GET":
        sitedatas = SiteConfiguration.objects.all()
        serializeddata = SiteSerializer(sitedatas,many=True)
        return JsonResponse(serializeddata.data,safe=False)

    elif request.method == "POST":
        sitedata = JSONParser().parse(request)
        sitecode = sitedata["sc_code"]
        print(sitedata)
        count=0
        siterow = SiteConfiguration.objects.all().order_by('sc_code')
        for s in siterow:
            if sitecode == s.sc_code:
                count+=1
        if count==0:
            serializeddata = SiteSerializer(data=sitedata,partial=True)
            if serializeddata.is_valid():
                serializeddata.save()
            return JsonResponse("Response Saved Successfully",safe=False)
        else:
            return JsonResponse("Response Already Exist",safe=False)  

@csrf_exempt
def areadata(request):
    if request.method == "GET":
        areadata = AreaConfiguration.objects.all()
        serializeddata = AreaSerializer(areadata,many=True)
        return JsonResponse(serializeddata.data,safe=False)
    elif request.method == "POST":
        areadata = JSONParser().parse(request)
        areacode = areadata["ar_code"]
        print(areadata)
        count=0
        arearow = AreaConfiguration.objects.all().order_by('ar_code')
        for s in arearow:
            if areacode == s.ar_code:
                count+=1
        if count==0:
            serializeddata = AreaSerializer(data=areadata,partial=True)
            if serializeddata.is_valid():
                serializeddata.save()
            print(serializeddata.errors)
            return JsonResponse("Response Saved Successfully",safe=False)
        else:
            return JsonResponse("Response Already Exist",safe=False)  

@csrf_exempt
def zonedata(request):
    if request.method == "GET":
        zoneval = ZoneConfiguration.objects.all()
        serializeddata = ZoneSerializer(zoneval,many=True)
        return JsonResponse(serializeddata.data,safe=False)

    elif request.method == "POST":
        zonedata = JSONParser().parse(request)
        zonecode = zonedata["zn_code"]
        print(zonedata)
        count=0
        zonerow = ZoneConfiguration.objects.all().order_by('zn_code')
        for s in zonerow:
            if zonecode == s.zn_code:
                count+=1
        if count == 0:
            serializeddata = ZoneSerializer(data=zonedata,partial=True)
            if serializeddata.is_valid():
                serializeddata.save()
            # print(serializeddata)
            return JsonResponse("Response Saved Successfully",safe=False)
        else:
            return JsonResponse("Response Already Exist",safe=False)  '''

class LocationViewset(viewsets.ModelViewSet):
    serializer_class=LocationTypeSerializer

    def get_queryset(self):
        location_data = LocationType.objects.all().order_by('-lc_id')
        return location_data

    def create(self,request,*args,**kwargs):
        plntname=request.GET['plantname']
        lc_data = request.data

        locationcode=lc_data["lc_code"]
        count=0
        lctnrow = LocationType.objects.all().order_by('lc_code')
        for s in lctnrow:
            if locationcode == s.lc_code:
                count+=1
                break
        if count==0:
            new_location = LocationType.objects.create(lc_code=lc_data["lc_code"],lc_name=lc_data["lc_name"]
                                                        ,lc_createdby=lc_data["lc_createdby"],lc_createdon=lc_data["lc_createdon"]
                                                        ,lc_companyid=PlantManagement.objects.get(pmcompanyname=plntname))

            new_location.save()
            serializer = LocationTypeSerializer(new_location)

            return Response(serializer.data)
        else:
            return Response("Data Already exists")

    def put(self, request):
        plntname=request.GET["plantname"]
        # plntname = request.query_params["plantname"]
        data = request.data
        #GETTING THE ROW TO UPDATE USING THE CODE
        updaterow = LocationType.objects.get(lc_code=data["lc_code"])
        #CHANGING THE DATA'S IN THE ROW
        updaterow.lc_name = data["lc_name"]
        updaterow.lc_createdby = data["lc_createdby"]
        updaterow.lc_createdon = data["lc_createdon"]
        updaterow.lc_companyid = PlantManagement.objects.get(pmcompanyname=plntname)
        #SAVING THE CHANGED ROW TO THE DATABASE
        updaterow.save()
        #RETURNING THE SAVED DATA AS A JSON RESPONSE
        serializer = LocationTypeSerializer(updaterow)
        return Response(serializer.data)
    
    def delete(self, request):
        plntname=request.GET["plantname"]
        data = request.data
        updaterow = LocationType.objects.filter(lc_code = data['code']).delete()
        return Response("Data Successfully Deleted")

class SiteViewset(viewsets.ModelViewSet):
    serializer_class = SiteSerializer
    def get_queryset(self):
        sitedata = SiteConfiguration.objects.all().order_by('-sc_id')
        return sitedata

    def create(self,request,*args,**kwargs):
        plntname=request.GET['plantname']
        stedata = request.data
        sitecode = stedata["sc_code"]
        # print(sitedata)
        count=0
        siterow = SiteConfiguration.objects.all().order_by('sc_code')
        for s in siterow:
            if sitecode == s.sc_code:
                count+=1
                break
        if count==0:
            new_site = SiteConfiguration.objects.create(sc_code=stedata["sc_code"],sc_name=stedata["sc_name"]
                                                        ,sc_createdby=stedata["sc_createdby"],sc_createdon=stedata["sc_createdon"]
                                                        ,sc_modifiedby=stedata["sc_modifiedby"],sc_modifiedon=stedata["sc_modifiedon"]
                                                        ,sc_notes=stedata["sc_notes"],sc_companyid=PlantManagement.objects.get(pmcompanyname=plntname))

            new_site.save()
            serializer = SiteSerializer(new_site)
            return Response(serializer.data)
        else:
            return Response("Data Already exists")

    def put(self, request):
        plntname=request.GET["plantname"]
        # plntname = request.query_params["plantname"]
        data = request.data
        #GETTING THE ROW TO UPDATE USING THE CODE
        updaterow = SiteConfiguration.objects.get(sc_code=data["sc_code"])
        #CHANGING THE DATA'S IN THE ROW
        updaterow.sc_name = data["sc_name"]
        updaterow.sc_createdby = data["sc_createdby"]
        updaterow.sc_createdon = data["sc_createdon"]
        updaterow.sc_modifiedby = data["sc_modifiedby"]
        updaterow.sc_modifiedon = data["sc_modifiedon"]
        updaterow.sc_notes = data["sc_notes"]
        updaterow.sc_companyid = PlantManagement.objects.get(pmcompanyname=plntname)
        #SAVING THE CHANGED ROW TO THE DATABASE
        updaterow.save()
        #RETURNING THE SAVED DATA AS A JSON RESPONSE
        serializer = SiteSerializer(updaterow)
        return Response(serializer.data)
    
    def delete(self, request):
        plntname=request.GET["plantname"]
        data = request.data
        updaterow = SiteConfiguration.objects.filter(sc_code = data['code']).delete()
        return Response("Data Successfully Deleted")

class AreaViewset(viewsets.ModelViewSet):
    serializer_class = AreaSerializer
    def get_queryset(self):
        areadata = AreaConfiguration.objects.all().order_by('-ar_id')
        return areadata

    def create(self,request,*args,**kwargs):
        plntname = request.GET['plantname']
        areadata = request.data
        areacode = areadata["ar_code"]
        count=0
        arearow = AreaConfiguration.objects.all().order_by('ar_code')
        for s in arearow:
            if areacode == s.ar_code:
                count+=1
                break
        if count==0:
            new_area = AreaConfiguration.objects.create(ar_code=areadata["ar_code"],ar_companyid=PlantManagement.objects.get(pmcompanyname=plntname)
                                                        ,ar_name=areadata["ar_name"],ar_floor=areadata["ar_floor"],ar_image=areadata["ar_image"]
                                                        ,ar_city=areadata["ar_city"],ar_country=areadata["ar_country"],ar_state=areadata["ar_state"]
                                                        ,ar_zipcode=areadata["ar_zipcode"],ar_latitude=areadata["ar_latitude"],ar_longitude=areadata["ar_longitude"]
                                                        ,ar_sitekey=SiteConfiguration.objects.get(sc_id=areadata["ar_sitekey"]))

            new_area.save()
            serializer = AreaSerializer(new_area)
            return Response(serializer.data)
        else:
            return Response("Data Already exists")

    def put(self, request):
        plntname=request.GET["plantname"]
        # plntname = request.query_params["plantname"]
        data = request.data
        #GETTING THE ROW TO UPDATE USING THE CODE
        updaterow = AreaConfiguration.objects.get(ar_code=data["ar_code"])
        #CHANGING THE DATA'S IN THE ROW
        updaterow.ar_companyid = PlantManagement.objects.get(pmcompanyname=plntname)
        updaterow.ar_name = data["ar_name"]
        updaterow.ar_floor = data["ar_floor"]
        updaterow.ar_image = data["ar_image"]
        updaterow.ar_city = data["ar_city"]
        updaterow.ar_country = data["ar_country"]
        updaterow.ar_state = data["ar_state"]
        updaterow.ar_zipcode = data["ar_zipcode"]
        updaterow.ar_latitude = data["ar_latitude"]
        updaterow.ar_longitude = data["ar_longitude"]
        updaterow.ar_sitekey = SiteConfiguration.objects.get(sc_id=data["ar_sitekey"])
        
        #SAVING THE CHANGED ROW TO THE DATABASE
        updaterow.save()
        #RETURNING THE SAVED DATA AS A JSON RESPONSE
        serializer = AreaSerializer(updaterow)
        return Response(serializer.data)
    
    def delete(self, request):
        plntname=request.GET["plantname"]
        data = request.data
        updaterow = AreaConfiguration.objects.filter(ar_code = data['code']).delete()
        return Response("Data Successfully Deleted")

class ZoneViewset(viewsets.ModelViewSet):
    serializer_class = ZoneSerializer
    def get_queryset(self):
        zonedata = ZoneConfiguration.objects.all().order_by('-zn_id')
        return zonedata

    def create(self,request,*args,**kwargs):
        plntname = request.GET['plantname']
        zonedata = request.data
        zonecode = zonedata["zn_code"]
        # print(zonedata)
        count=0
        zonerow = ZoneConfiguration.objects.all().order_by('zn_code')
        for s in zonerow:
            if zonecode == s.zn_code:
                count+=1
                break
        # print(zonedata["zn_areaid"])
        if count == 0:
            new_zone = ZoneConfiguration.objects.create(zn_code=zonedata["zn_code"],zn_name=zonedata["zn_name"]
                                                        ,zn_companyid=PlantManagement.objects.get(pmcompanyname=plntname)
                                                        ,zn_definition=zonedata["zn_definition"],zn_createdby=zonedata["zn_createdby"]
                                                        ,zn_createdon=zonedata["zn_createdon"],zn_modifiedby=zonedata["zn_modifiedby"]
                                                        ,zn_modifiedon=zonedata["zn_modifiedon"],zn_areaid=SiteConfiguration.objects.get(sc_id=zonedata["zn_areaid"]))
            new_zone.save()
            serializer = ZoneSerializer(new_zone)
            return Response(serializer.data)
        else:
            return Response("Data Already Exists")

    def put(self, request):
        plntname=request.GET["plantname"]
        # plntname = request.query_params["plantname"]
        data = request.data
        #GETTING THE ROW TO UPDATE USING THE CODE
        updaterow = ZoneConfiguration.objects.get(zn_code=data["zn_code"])
        #CHANGING THE DATA'S IN THE ROW
        updaterow.zn_companyid = PlantManagement.objects.get(pmcompanyname=plntname)
        updaterow.zn_name = data["zn_name"]
        updaterow.zn_definition = data["zn_definition"]
        updaterow.zn_createdby = data["zn_createdby"]
        updaterow.zn_createdon = data["zn_createdon"]
        updaterow.zn_modifiedby = data["zn_modifiedby"]
        updaterow.zn_modifiedon = data["zn_modifiedon"]
        updaterow.zn_areaid = SiteConfiguration.objects.get(sc_id=data["zn_areaid"])
        
        #SAVING THE CHANGED ROW TO THE DATABASE
        updaterow.save()
        #RETURNING THE SAVED DATA AS A JSON RESPONSE
        serializer = ZoneSerializer(updaterow)
        return Response(serializer.data)
    
    def delete(self, request):
        plntname=request.GET["plantname"]
        data = request.data
        updaterow = ZoneConfiguration.objects.filter(zn_code = data['code']).delete()
        return Response("Data Successfully Deleted")
