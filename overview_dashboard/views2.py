# from django.http.response import JsonResponse
# from rest_framework import viewsets
# from item_management.models import ItemModel
# from tag_locationtracker.models import  TagLocationModel
# from tag_locationtracker.serializers import TagLocationSerializer
# from item_management.serializers import ItemSerializer
# from business_locations.models import ZoneConfiguration
# from reader_management.models import ReaderModel
# from django.db.models import Q
# from datetime import date, datetime
# from condition_management.models import ConditionModel
# from status_management.models import StatusModel
# from category_management.models import CategoryModel
# from business_locations.models import ZoneConfiguration
# from plant_management.models import PlantManagement
# from tag_locationtracker.models import  TagLocationModel
# from django.db.models import Q
# from beacon_management.models import BeaconModel
# import json
# from django.views.decorators.csrf import csrf_exempt
# '''
# class CardViewset(viewsets.ModelViewSet):
#     serializer_class = ItemSerializer
#     def get_queryset(self):
#         itemdata=ItemModel.objects.filter(pk=1).values('im_name')
#         return itemdata'''

# def zonelocation(row):
#     Locations=[]
#     for zoneid in row:
#         # print(zoneid)
#         zonename = ZoneConfiguration.objects.get(pk=zoneid['bg_zoneid_id'])
#         # print(zonename.zn_name)
#         Locations.append(zonename.zn_name)
#     return Locations

# @csrf_exempt
# def overviewdata(request):
#     if request.method=="POST":
#         plntname = request.GET["plantname"]
#         plantrow = PlantManagement.objects.get(pmcompanyname=plntname)
#         plantid=plantrow.pmid
#         data=json.loads(request.body)
#         tbl_date=data["date"]
#         # print(tbl_date)
#         #print("this is date:",data,tbl_date)
#         #Getting the INWARD, OUTWARD and IN Location from the DB

#         #Getting In Location Loop
#         insiderow = ReaderModel.objects.filter(bg_inorout="In",bg_companyid_id=plantid).values('bg_zoneid_id')
#         InsideLocations = zonelocation(insiderow)
        
#         #Getting INWARD Location Loop
#         inrow = ReaderModel.objects.filter(bg_inorout="Inward",bg_companyid_id=plantid).values('bg_zoneid_id')
#         InLocations=zonelocation(inrow)

#         #Getting OUTWARD Loctation Loop
#         outrow = ReaderModel.objects.filter(bg_inorout="Outward",bg_companyid_id=plantid).values('bg_zoneid_id')
#         OutLocations=zonelocation(outrow)
#         #Getting Zone configuration 
#         zonerecords = ZoneConfiguration.objects.all()
#         zone_location_name=[]
#         zone_wise_tag_count=[]
#         zone_id=[]
#         mydict = {}
#         for zonename in zonerecords:
#             # print(zoneid)           
#             # print(zonename.zn_name)
#             zone_location_name.append(zonename.zn_name)
#             itemrecord = ItemModel.objects.filter(im_zonecurrentid_id=zonename.zn_id).count()
#             zone_wise_tag_count.append(itemrecord)
#             zone_id.append(zonename.zn_id)
#             mydict [zonename.zn_id] = itemrecord
#         #print(mydict)
#         #print (zone_wise_tag_count)
#         #print(zone_location_name)
#         inward = 0
#         outward = 0
#         readerinoutrecord_in = ReaderModel.objects.filter(Q(bg_inorout = "In") | Q(bg_inorout = "Inward")).values("bg_zoneid_id").distinct()
#         readerinoutrecord_out = ReaderModel.objects.filter(Q(bg_inorout = "Outward")).values("bg_zoneid_id").distinct()
        
#         #print(readerinoutrecord_in)
#         #print(readerinoutrecord_out)

#         for i in readerinoutrecord_in:
#             inward = inward + mydict[i['bg_zoneid_id']]
        
#         #print(inward)

#         for i in readerinoutrecord_out:
#             outward = outward + mydict[i['bg_zoneid_id']]
        
#         #print(outward)
   
        
#         #Getting Current Location Name of all the Items (beacon or tag)
#         itemrow = ItemModel.objects.filter(im_companyid_id=plantid).values('im_zonecurrentid_id')
#         tagcrntzone=[]
#         for i in itemrow:
#             zonerow = ZoneConfiguration.objects.get(pk=i['im_zonecurrentid_id'])
#             # print(zonerow.zn_name)
#             tagcrntzone.append(zonerow.zn_name)
#         # print(tagcrntzone)
#         #Getting the IN and OUT count of all the tags
        
#         # #Gettig INWARD Tags Count
#         # InCount=0
#         # for location in InLocations:
#         #     for czone in tagcrntzone:
#         #         if location == czone:
#         #             InCount+=1
    
#         # #Getting OUTWARD Tags Count
#         # OutCount=0
#         # for location in OutLocations:
#         #     for czone in tagcrntzone:
#         #         if location == czone:
#         #             OutCount+=1

#         # #Getting Inside Tags Count
#         # InsideCount=0
#         # for location in InsideLocations:
#         #     for czone in tagcrntzone:
#         #         if location == czone:
#         #             InsideCount+=1

#         # InCount=InsideCount+InCount
#         #print("Incount and Outcount:",InCount,OutCount)

#         #Code to get the LastIn and LastOut Tags InCount
#         #Code to get the LastIn count
#         try:
#             inwardupdtrow = ReaderModel.objects.filter(bg_inorout="Inward",bg_companyid_id=plantid).values('bg_lastupdt','bg_zoneid_id').latest('bg_lastupdt')
#             # print(inwardupdtrow)
#             inwardtime = inwardupdtrow["bg_lastupdt"].strftime("%Y-%m-%d %H:%M")
#             inwardzone = inwardupdtrow["bg_zoneid_id"]
#             # print(inwardtime)
#             # print(inwardtime)
#             LastInwardName = ItemModel.objects.filter(im_companyid_id=plantid,im_firstupdate__gte=inwardtime,im_zonecurrentid_id=inwardzone).values('im_name'
#                                                                                                                             ,'im_conditionid_id'
#                                                                                                                             ,'im_statusid_id'
#                                                                                                                             ,'im_categoryid_id'
#                                                                                                                             ,'im_zonecurrentid_id'
#                                                                                                                             ,'im_firstupdate')
#             LastInwardCount = LastInwardName.count()
#             #print("LastInwardCount:",LastInwardCount)
#             for val in LastInwardName:
#                 InLastUpdate = val["im_firstupdate"].strftime("%Y-%m-%d %H:%M")
#             if LastInwardCount==0:
#                 InLastUpdate=inwardtime
#         except:
#             InLastUpdate="00:00"
#             LastInwardName=[]
#             LastInwardCount=0

#         #Code to get the LastOut count
#         try:
#             outwardupdtrow = ReaderModel.objects.filter(bg_inorout="Outward",bg_companyid_id=plantid).values('bg_lastupdt','bg_zoneid_id').latest('bg_lastupdt')
#             outwardtime = outwardupdtrow["bg_lastupdt"].strftime("%Y-%m-%d %H:%M")
#             outwardzone = outwardupdtrow["bg_zoneid_id"]
            
#             # print(outwardtime,outwardzone)
#             LastOutwardName = ItemModel.objects.filter(im_companyid_id=plantid,im_firstupdate__gte=outwardtime,im_zonecurrentid_id=outwardzone).values('im_name'
#                                                                                                                             ,'im_conditionid_id'
#                                                                                                                             ,'im_statusid_id'
#                                                                                                                             ,'im_categoryid_id'
#                                                                                                                             ,'im_zonecurrentid_id'
#                                                                                                                             ,'im_firstupdate')
#             LastOutwardCount = LastOutwardName.count()
        
#             for val in LastOutwardName:
#                 OutLastUpdate = val["im_firstupdate"].strftime("%Y-%m-%d %H:%M")
#             if LastOutwardCount==0:
#                 OutLastUpdate=outwardtime
#         except:
#             OutLastUpdate="00:00"
#             LastOutwardCount=0
#             LastOutwardName=[]
#         # print(LastInwardCount,LastOutwardCount)
#         # outwardupdtrow = ReaderModel.objects.filter(bg_inorout="Outward").values('bg_lastupdt').latest('bg_lastupdt')
#         # print(outwardupdtrow)
        
#         #Logic to get the Last Day IN and Last Day OUT in the Plant
#         #Current Date Getting
#         tdy_date=datetime.strptime(tbl_date,"%Y-%m-%d")
#         tdy_yr=tdy_date.strftime("%Y")
#         tdy_mnth=tdy_date.strftime("%m")
#         tdy_dte=tdy_date.strftime("%d")
#         #print(tdy_yr,tdy_mnth,tdy_dte)

#         #Getting Inward and Outward Readers Alone
#         # readerrow=ReaderModel.objects.filter(Q(bg_inorout="Inward")| Q(bg_inorout="Outward"))
#         readerrow=ReaderModel.objects.filter(Q(bg_inorout="Inward") | Q(bg_inorout="In"))
#         # print(readerrow)
#         LastInward_Item_Count_IN2 = 0; LastInward_Item_Count_IN1 = 0
#         for reader in readerrow:
#             Zone_Id=reader.bg_zoneid_id
#             Zone_Name=ZoneConfiguration.objects.get(zn_id=Zone_Id).zn_name
#             #print(Zone_Name)
#             if Zone_Name != "MATE-B WIP IN":
#                 if Zone_Name == 'MATE-B IN 2':
#                     LastInward_Item_Count_IN2=TagLocationModel.objects.filter(Q(tg_endlocation=Zone_Name
#                                                             ,tg_endtime__year=str(tdy_yr)
#                                                             ,tg_endtime__month=str(tdy_mnth)
#                                                             ,tg_endtime__day=str(tdy_dte))).count()
#                 elif Zone_Name == 'MATE-B IN 1':
#                     LastInward_Item_Count_IN1=TagLocationModel.objects.filter(Q(tg_endlocation=Zone_Name
#                                                             ,tg_endtime__year=str(tdy_yr)
#                                                             ,tg_endtime__month=str(tdy_mnth)
#                                                             ,tg_endtime__day=str(tdy_dte))).count()
#         Tot_LastInward=LastInward_Item_Count_IN2+LastInward_Item_Count_IN1
#         #LAST OUTWARD READER count
#         outreaderrow=ReaderModel.objects.filter(bg_inorout="Outward")
#         # print(Tot_LastOutward)
#         LastOutward_Item_Count_OUT1 = 0; LastOutward_Item_Count_OUT2 = 0
#         for reader in outreaderrow:
#             Zone_Id=reader.bg_zoneid_id
#             Zone_Name=ZoneConfiguration.objects.get(zn_id=Zone_Id).zn_name
#             #print(Zone_Name)
#             if Zone_Name == 'MATE-B OUT 2':
#                 LastOutward_Item_Count_OUT2=TagLocationModel.objects.filter(Q(tg_stlocation=Zone_Name
#                                                            ,tg_starttime__year=str(tdy_yr)
#                                                            ,tg_starttime__month=str(tdy_mnth)
#                                                            ,tg_starttime__day=str(tdy_dte))).count()
#             else:
#                 LastOutward_Item_Count_OUT1 =TagLocationModel.objects.filter(Q(tg_stlocation=Zone_Name
#                                                            ,tg_starttime__year=str(tdy_yr)
#                                                            ,tg_starttime__month=str(tdy_mnth)
#                                                            ,tg_starttime__day=str(tdy_dte), tg_dwelltime__gte = '00:45:00') | Q(tg_stlocation=Zone_Name
#                                                            ,tg_starttime__year=str(tdy_yr)
#                                                            ,tg_starttime__month=str(tdy_mnth)
#                                                            ,tg_starttime__day=str(tdy_dte), tg_dwelltime = None)).count()
        
#         Tot_LastOutward=LastOutward_Item_Count_OUT1 + LastOutward_Item_Count_OUT2

#         #LastDay Outward and Inward New Logic
#         #Getting Both inward and outward reader
#         tdy_date_prsed=datetime.strptime(tbl_date,"%Y-%m-%d")
#         table_tdy_yr=tdy_date_prsed.strftime("%Y")
#         table_tdy_mnth=tdy_date_prsed.strftime("%m")
#         table_tdy_dte=tdy_date_prsed.strftime("%d")
#         TableData=[]
#         Table_Readerrow=ReaderModel.objects.filter(Q(bg_inorout="Inward")| Q(bg_inorout="Outward") | Q(bg_inorout="In") )
#         # print(table_tdy_yr, table_tdy_mnth, table_tdy_dte)
#         #print("table_data", Table_Readerrow)
#         Last_Movements = []
#         for reader in Table_Readerrow:
#             Zone_Id=reader.bg_zoneid_id
#             Zone_Name=ZoneConfiguration.objects.get(zn_id=Zone_Id).zn_name
#             # print("Zone_Name", Zone_Name)
#             if Zone_Name == 'MATE-B OUT 2':
#                 Last_Movements=TagLocationModel.objects.filter(Q(tg_stlocation=Zone_Name
#                                                            ,tg_starttime__year=str(table_tdy_yr)
#                                                            ,tg_starttime__month=str(table_tdy_mnth)
#                                                            ,tg_starttime__day=str(table_tdy_dte), tg_dwelltime__gte = '02:50:00') | Q(tg_stlocation=Zone_Name
#                                                            ,tg_starttime__year=str(table_tdy_yr)
#                                                            ,tg_starttime__month=str(table_tdy_mnth)
#                                                            ,tg_starttime__day=str(table_tdy_dte), tg_dwelltime = None))
#                 # print("Last_Movements :", Last_Movements)
#             elif Zone_Name == 'MATE-B IN 2':
#                 Last_Movements=TagLocationModel.objects.filter(Q(tg_endlocation=Zone_Name
#                                                            ,tg_endtime__year=str(table_tdy_yr)
#                                                            ,tg_endtime__month=str(table_tdy_mnth)
#                                                            ,tg_endtime__day=str(table_tdy_dte), tg_dwelltime__gte = '02:50:00'))
            
#             elif Zone_Name == 'MATE-B IN 1':
#                 Last_Movements=TagLocationModel.objects.filter(Q(tg_endlocation=Zone_Name
#                                                            ,tg_endtime__year=str(tdy_yr)
#                                                            ,tg_endtime__month=str(tdy_mnth)
#                                                            ,tg_endtime__day=str(tdy_dte), tg_dwelltime__gte = '00:45:00'))
#             elif Zone_Name == 'MATE-B OUT 1':
#                 Last_Movements=TagLocationModel.objects.filter(Q(tg_stlocation=Zone_Name
#                                                            ,tg_starttime__year=str(table_tdy_yr)
#                                                            ,tg_starttime__month=str(table_tdy_mnth)
#                                                            ,tg_starttime__day=str(table_tdy_dte), tg_dwelltime__gte = '00:45:00') | Q(tg_stlocation=Zone_Name
#                                                            ,tg_starttime__year=str(table_tdy_yr)
#                                                            ,tg_starttime__month=str(table_tdy_mnth)
#                                                            ,tg_starttime__day=str(table_tdy_dte), tg_dwelltime = None))
#             # all_data = TagLocationModel.objects.all()
#             # # print(all_data)
#             # for data in all_data:
#             #     print(data.tg_starttime)
#             # print("date:",table_tdy_yr,table_tdy_mnth,table_tdy_dte,Zone_Name,Last_Movements)
#             # print("Last Movements :", Zone_Name, len(Last_Movements))
#             for movement in Last_Movements:
#                 Mac_Id=movement.tg_mac
#                 try:
#                     Beacon_ID=BeaconModel.objects.get(bcn_macid=Mac_Id).bcn_id
#                     # print('Beacon ID = ', Beacon_ID)
#                     if Zone_Name == 'MATE-B IN 2' or Zone_Name == 'MATE-B IN 1':
#                         Item_Zone_Name= movement.tg_endlocation
#                         LastSeen_Time = movement.tg_endtime
#                         LastSeen_Time = datetime.strftime(LastSeen_Time,"%Y %b %d, %H:%M:%S %p")
#                     else:
#                         Item_Zone_Name= movement.tg_stlocation
#                         LastSeen_Time = movement.tg_starttime
#                         LastSeen_Time = datetime.strftime(LastSeen_Time,"%Y %b %d, %H:%M:%S %p")
#                     if Item_Zone_Name == "MATE-B OUT 1" or Item_Zone_Name == "MATE-B OUT 2":
#                             StatusName = 'Dispatched'
#                     else:
#                             StatusName = 'In Production'
#                     try:
#                         Item_Row=ItemModel.objects.get(im_beaconid_id=Beacon_ID)
#                         #print(Item_Row)
#                         Item_Name=Item_Row.im_name
#                         #print(Item_Name, movement.tg_mac)
#                         ConditionName=ConditionModel.objects.get(cdn_id=Item_Row.im_conditionid_id).cdn_name
#                         CategoryName=CategoryModel.objects.get(cm_id=Item_Row.im_categoryid_id).cm_name
#                         #StatusName=StatusModel.objects.get(st_id=Item_Row.im_statusid_id).st_name
#                         #Item_Zone_Name=ZoneConfiguration.objects.get(zn_id=Item_Row.im_zonecurrentid_id).zn_name
#                         #print(StatusName)
#                         TableData.append({"name":Item_Name,"condition":ConditionName
#                                 ,"status":StatusName,"category":CategoryName
#                                 ,"currentlocation":Item_Zone_Name
#                                 ,"lastseen":LastSeen_Time})
#                     except Exception as e:
#                         print("Error: ", e, 'Beacon ID = ', Beacon_ID)
#                 except Exception as e:
#                     print(e, Mac_Id)
#             Last_Movements = []
#         #Getting Asset Data For updating in the table
#         '''
#         TableArray=[]
#         TableArray.extend(LastInwardName)
#         TableArray.extend(LastOutwardName)
#         # print(TableArray)
#         MyObj=[]
#         for data in TableArray:
#             cndnobj = ConditionModel.objects.get(cdn_id=data["im_conditionid_id"])
#             cndnname = cndnobj.cdn_name
#             stsobj = StatusModel.objects.get(st_id=data["im_statusid_id"])
#             stsname = stsobj.st_name
#             catobj = CategoryModel.objects.get(cm_id=data["im_categoryid_id"])
#             catname = catobj.cm_name
#             znobj = ZoneConfiguration.objects.get(zn_id=data["im_zonecurrentid_id"])
#             znname = znobj.zn_name
#             MyObj.append({"name":data["im_name"],"condition":cndnname
#                           ,"status":stsname,"category":catname
#                           ,"currentlocation":znname
#                           ,"lastseen":data["im_firstupdate"]})'''
#         #print(outwardtime)
#         # print(TableData)
#         return JsonResponse({"card":[{"In":inward},{"Out":outward}
#                                     ,{"lastIn":Tot_LastInward
#                                     ,"lastInTime":InLastUpdate}
#                                     ,{"lastOut":Tot_LastOutward
#                                     ,"lastOutTime":outwardtime}]
#                                     ,"table":TableData},safe=False)
# from django.http.response import JsonResponse
# from rest_framework import viewsets
# from item_management.models import ItemModel
# from tag_locationtracker.models import  TagLocationModel
# from tag_locationtracker.serializers import TagLocationSerializer
# from item_management.serializers import ItemSerializer
# from business_locations.models import ZoneConfiguration
# from reader_management.models import ReaderModel
# from django.db.models import Q
# from datetime import date, datetime, timedelta
# from condition_management.models import ConditionModel
# from status_management.models import StatusModel
# from category_management.models import CategoryModel
# from business_locations.models import ZoneConfiguration
# from plant_management.models import PlantManagement
# from tag_locationtracker.models import  TagLocationModel
# from django.db.models import Q
# from beacon_management.models import BeaconModel
# import json
# from django.views.decorators.csrf import csrf_exempt
# from reader_management.models import ReaderModel
# '''
# class CardViewset(viewsets.ModelViewSet):
#     serializer_class = ItemSerializer
#     def get_queryset(self):
#         itemdata=ItemModel.objects.filter(pk=1).values('im_name')
#         return itemdata'''

# def zonelocation(row):
#     Locations=[]
#     for zoneid in row:
#         # print(zoneid)
#         zonename = ZoneConfiguration.objects.get(pk=zoneid['bg_zoneid_id'])
#         # print(zonename.zn_name)
#         Locations.append(zonename.zn_name)
#     return Locations

# @csrf_exempt
# def overviewdata(request):
#     if request.method=="POST":
#         plntname = request.GET["plantname"]
#         plantrow = PlantManagement.objects.get(pmcompanyname=plntname)
#         plantid=plantrow.pmid
#         data=json.loads(request.body)
#         tbl_date=data["date"]
#         #################### Getting the History of Inwards and Outwards Count ########################
#         inwards = 0; outwards = 0
#         zonerecords = ZoneConfiguration.objects.all()
#         for zonename in zonerecords:
#             itemrecord = ItemModel.objects.filter(im_zonecurrentid_id=zonename.zn_id).count()
#             if zonename.zn_definition == 'Inward':
#                 inwards = inwards + itemrecord
#             elif zonename.zn_definition == 'Outward':
#                 outwards = outwards + itemrecord
#         #Getting Current Location Name of all the Items (beacon or tag)
#         # itemrow = ItemModel.objects.filter(im_companyid_id=plantid).values('im_zonecurrentid_id')
#         # for i in itemrow:
#         #     zonerow = ZoneConfiguration.objects.get(pk=i['im_zonecurrentid_id'])
#         #     # print(zonerow.zn_name)
#         #     tagcrntzone.append(zonerow.zn_name)
#         # # print(tagcrntzone)
#         try:
#             inwardupdtrow = ReaderModel.objects.filter(bg_inorout="Inward",bg_companyid_id=plantid).values('bg_lastupdt','bg_zoneid_id').latest('bg_lastupdt')
#             inwardtime = inwardupdtrow["bg_lastupdt"].strftime("%Y-%m-%d %H:%M")
#             inwardzone = inwardupdtrow["bg_zoneid_id"]
#             LastInwardName = ItemModel.objects.filter(im_companyid_id=plantid, im_firstupdate__gte=inwardtime, im_zonecurrentid_id=inwardzone).values('im_name'
#                                                                                                                             ,'im_conditionid_id'
#                                                                                                                             ,'im_statusid_id'
#                                                                                                                             ,'im_categoryid_id'
#                                                                                                                             ,'im_zonecurrentid_id'
#                                                                                                                             ,'im_firstupdate')
#             LastInwardCount = LastInwardName.count()
#             # print("LastInwardCount:",LastInwardCount)
#             for val in LastInwardName:
#                 InLastUpdate = val["im_firstupdate"].strftime("%Y-%m-%d %H:%M")
#             if LastInwardCount==0:
#                 InLastUpdate=inwardtime
#         except:
#             InLastUpdate="00:00"
#             LastInwardCount=0

#         #Code to get the LastOut count
#         try:
#             outwardupdtrow = ReaderModel.objects.filter(bg_inorout="Outward",bg_companyid_id=plantid).values('bg_lastupdt','bg_zoneid_id').latest('bg_lastupdt')
#             outwardtime = outwardupdtrow["bg_lastupdt"].strftime("%Y-%m-%d %H:%M")
#             outwardzone = outwardupdtrow["bg_zoneid_id"]
            
#             # print(outwardtime,outwardzone)
#             LastOutwardName = ItemModel.objects.filter(im_companyid_id=plantid,im_firstupdate__gte=outwardtime,im_zonecurrentid_id=outwardzone).values('im_name'
#                                                                                                                             ,'im_conditionid_id'
#                                                                                                                             ,'im_statusid_id'
#                                                                                                                             ,'im_categoryid_id'
#                                                                                                                             ,'im_zonecurrentid_id'
#                                                                                                                             ,'im_firstupdate')
#             LastOutwardCount = LastOutwardName.count()
        
#             for val in LastOutwardName:
#                 OutLastUpdate = val["im_firstupdate"].strftime("%Y-%m-%d %H:%M")
#             if LastOutwardCount==0:
#                 OutLastUpdate=outwardtime
#         except:
#             OutLastUpdate="00:00"
#             LastOutwardCount=0
#         # print(LastInwardCount,LastOutwardCount)
#         # outwardupdtrow = ReaderModel.objects.filter(bg_inorout="Outward").values('bg_lastupdt').latest('bg_lastupdt')
#         # print(outwardupdtrow)
        
#         # #Logic to get the Last Day IN and Last Day OUT in the Plant
#         # #Current Date Getting
#         tdy_date=date.today()
#         tdy_yr=tdy_date.strftime("%Y")
#         tdy_mnth=tdy_date.strftime("%m")
#         tdy_dte=tdy_date.strftime("%d")
#         # print(tdy_yr,tdy_mnth,tdy_dte)

#         # #Getting Inward and Outward Readers Alone
#         # readerrow=ReaderModel.objects.filter(Q(bg_inorout="Inward")| Q(bg_inorout="Outward"))
#         readerrow=ReaderModel.objects.filter(Q(bg_inorout="Inward") | Q(bg_inorout="In"))
#         # print(readerrow)
#         Tot_LastInward=0
#         for reader in readerrow:
#             Zone_Id=reader.bg_zoneid_id
#             Zone_Name=ZoneConfiguration.objects.get(zn_id=Zone_Id).zn_name
#             # print(Zone_Name)
#             LastInward_Item_Count=TagLocationModel.objects.filter(tg_stlocation=Zone_Name
#                                                            ,tg_starttime__year=str(tdy_yr)
#                                                            ,tg_starttime__month=str(tdy_mnth)
#                                                            ,tg_starttime__day=str(tdy_dte)).count()
#             # print(LastInward_Item_Count)
#             Tot_LastInward=Tot_LastInward+LastInward_Item_Count
#         # print(Tot_LastInward)
        
#         #LAST OUTWARD READER count
#         outreaderrow=ReaderModel.objects.filter(bg_inorout="Outward")
#         # print(readerrow)
#         Tot_LastOutward=0
#         for reader in outreaderrow:
#             Zone_Id=reader.bg_zoneid_id
#             Zone_Name=ZoneConfiguration.objects.get(zn_id=Zone_Id).zn_name
#             # print(Zone_Name)
#             LastOutward_Item_Count=TagLocationModel.objects.filter(tg_stlocation=Zone_Name
#                                                            ,tg_starttime__year=str(tdy_yr)
#                                                            ,tg_starttime__month=str(tdy_mnth)
#                                                            ,tg_starttime__day=str(tdy_dte)).count()
#             # print(LastOutward_Item_Count)
#             Tot_LastOutward=Tot_LastOutward+LastOutward_Item_Count
#         # print(Tot_LastOutward)
#         #LastDay Outward and Inward New Logic
#         tdy_date_prsed=datetime.strptime(tbl_date,"%Y-%m-%d")
#         table_tdy_yr=tdy_date_prsed.strftime("%Y")
#         table_tdy_mnth=tdy_date_prsed.strftime("%m")
#         table_tdy_dte=tdy_date_prsed.strftime("%d")
#         TableData=[]
#         Table_Readerrow=ReaderModel.objects.filter(Q(bg_inorout="Inward", bg_macaddress = "94A408B06608")| Q(bg_inorout="Outward", bg_macaddress = "94A408B08890"))
#         for reader in Table_Readerrow:
#             Zone_Id=reader.bg_zoneid_id
#             Zone_Name=ZoneConfiguration.objects.get(zn_id=Zone_Id).zn_name
#             Last_Movements=TagLocationModel.objects.filter(tg_stlocation=Zone_Name
#                                                            ,tg_starttime__year=str(table_tdy_yr)
#                                                            ,tg_starttime__month=str(table_tdy_mnth)
#                                                            ,tg_starttime__day=str(table_tdy_dte)
#                                                            )
#             for movement in Last_Movements:
#                 Mac_Id=movement.tg_mac
#                 LastSeen_Time=movement.tg_starttime
#                 LastSeen_Time = LastSeen_Time
#                 LastSeen_Time = datetime.strftime(LastSeen_Time,"%Y %b %d, %H:%M:%S %p")
#                 # print(Mac_Id)
#                 Beacon_ID=BeaconModel.objects.get(bcn_macid=Mac_Id).bcn_id
#                 # print('Beacon ID = ', Beacon_ID)
#                 Item_Zone_Name= movement.tg_stlocation
#                 try:
#                     Item_Row=ItemModel.objects.get(im_beaconid_id=Beacon_ID)
#                     Item_Name=Item_Row.im_name
#                     # print(Item_Name)
#                     ConditionName=ConditionModel.objects.get(cdn_id=Item_Row.im_conditionid_id).cdn_name
#                     CategoryName=CategoryModel.objects.get(cm_id=Item_Row.im_categoryid_id).cm_name
#                     StatusName=StatusModel.objects.get(st_id=Item_Row.im_statusid_id).st_name
#                     #Item_Zone_Name=ZoneConfiguration.objects.get(zn_id=Item_Row.im_zonecurrentid_id).zn_name
#                     # print(Item_Name,CategoryName,ConditionName,StatusName)
#                     TableData.append({"name":Item_Name,"condition":ConditionName
#                             ,"status":StatusName,"category":CategoryName
#                             ,"currentlocation":Item_Zone_Name
#                             ,"lastseen":LastSeen_Time})
#                 except Exception as e:
#                     print("Error: ", e, 'Beacon ID = ', Beacon_ID)
        
#         return JsonResponse({"card":[{"In":inwards},{"Out":outwards}
#                                     ,{"lastIn":Tot_LastInward
#                                     ,"lastInTime":InLastUpdate}
#                                     ,{"lastOut":Tot_LastOutward
#                                     ,"lastOutTime":outwardtime}]
#                                     ,"table":TableData},safe=False)
        # return JsonResponse({"card" :[{"In":inwards}, {"Out":outwards}]})

from django.http.response import JsonResponse
from rest_framework import viewsets
from item_management.models import ItemModel
from tag_locationtracker.models import  TagLocationModel
from tag_locationtracker.serializers import TagLocationSerializer
from item_management.serializers import ItemSerializer
from business_locations.models import ZoneConfiguration
from reader_management.models import ReaderModel
from django.db.models import Q
from datetime import date, datetime
from condition_management.models import ConditionModel
from status_management.models import StatusModel
from category_management.models import CategoryModel
from business_locations.models import ZoneConfiguration
from plant_management.models import PlantManagement
from tag_locationtracker.models import  TagLocationModel
from django.db.models import Q
from beacon_management.models import BeaconModel
import json
from django.views.decorators.csrf import csrf_exempt
'''
class CardViewset(viewsets.ModelViewSet):
    serializer_class = ItemSerializer
    def get_queryset(self):
        itemdata=ItemModel.objects.filter(pk=1).values('im_name')
        return itemdata'''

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
        # print(tbl_date)
        #print("this is date:",data,tbl_date)
        #Getting the INWARD, OUTWARD and IN Location from the DB

        #Getting In Location Loop
        insiderow = ReaderModel.objects.filter(bg_inorout="In",bg_companyid_id=plantid).values('bg_zoneid_id')
        InsideLocations = zonelocation(insiderow)
        
        #Getting INWARD Location Loop
        inrow = ReaderModel.objects.filter(bg_inorout="Inward",bg_companyid_id=plantid).values('bg_zoneid_id')
        InLocations=zonelocation(inrow)

        #Getting OUTWARD Loctation Loop
        outrow = ReaderModel.objects.filter(bg_inorout="Outward",bg_companyid_id=plantid).values('bg_zoneid_id')
        OutLocations=zonelocation(outrow)
        #Getting Zone configuration 
        zonerecords = ZoneConfiguration.objects.all()
        zone_location_name=[]
        zone_wise_tag_count=[]
        zone_id=[]
        mydict = {}
        for zonename in zonerecords:
            # print(zoneid)           
            # print(zonename.zn_name)
            zone_location_name.append(zonename.zn_name)
            itemrecord = ItemModel.objects.filter(im_zonecurrentid_id=zonename.zn_id).count()
            zone_wise_tag_count.append(itemrecord)
            zone_id.append(zonename.zn_id)
            mydict [zonename.zn_id] = itemrecord
        #print(mydict)
        #print (zone_wise_tag_count)
        #print(zone_location_name)
        inward = 0
        outward = 0
        readerinoutrecord_in = ReaderModel.objects.filter(Q(bg_inorout = "In") | Q(bg_inorout = "Inward")).values("bg_zoneid_id").distinct()
        readerinoutrecord_out = ReaderModel.objects.filter(Q(bg_inorout = "Outward")).values("bg_zoneid_id").distinct()
        
        #print(readerinoutrecord_in)
        #print(readerinoutrecord_out)

        for i in readerinoutrecord_in:
            inward = inward + mydict[i['bg_zoneid_id']]
        
        #print(inward)

        for i in readerinoutrecord_out:
            outward = outward + mydict[i['bg_zoneid_id']]
        
        #print(outward)
        #Getting Current Location Name of all the Items (beacon or tag)
        itemrow = ItemModel.objects.filter(im_companyid_id=plantid).values('im_zonecurrentid_id')
        tagcrntzone=[]
        for i in itemrow:
            zonerow = ZoneConfiguration.objects.get(pk=i['im_zonecurrentid_id'])
            # print(zonerow.zn_name)
            tagcrntzone.append(zonerow.zn_name)
        # print(tagcrntzone)
        #Getting the IN and OUT count of all the tags
        
        # #Gettig INWARD Tags Count
        # InCount=0
        # for location in InLocations:
        #     for czone in tagcrntzone:
        #         if location == czone:
        #             InCount+=1
    
        # #Getting OUTWARD Tags Count
        # OutCount=0
        # for location in OutLocations:
        #     for czone in tagcrntzone:
        #         if location == czone:
        #             OutCount+=1

        # #Getting Inside Tags Count
        # InsideCount=0
        # for location in InsideLocations:
        #     for czone in tagcrntzone:
        #         if location == czone:
        #             InsideCount+=1

        # InCount=InsideCount+InCount
        #print("Incount and Outcount:",InCount,OutCount)

        #Code to get the LastIn and LastOut Tags InCount
        #Code to get the LastIn count
        try:
            inwardupdtrow = ReaderModel.objects.filter(bg_inorout="Inward",bg_companyid_id=plantid).values('bg_lastupdt','bg_zoneid_id').latest('bg_lastupdt')
            # print(inwardupdtrow)
            inwardtime = inwardupdtrow["bg_lastupdt"].strftime("%Y-%m-%d %H:%M")
            inwardzone = inwardupdtrow["bg_zoneid_id"]
            # print(inwardtime)
            # print(inwardtime)
            LastInwardName = ItemModel.objects.filter(im_companyid_id=plantid,im_firstupdate__gte=inwardtime,im_zonecurrentid_id=inwardzone).values('im_name'
                                                                                                                            ,'im_conditionid_id'
                                                                                                                            ,'im_statusid_id'
                                                                                                                            ,'im_categoryid_id'
                                                                                                                            ,'im_zonecurrentid_id'
                                                                                                                            ,'im_firstupdate')
            LastInwardCount = LastInwardName.count()
            #print("LastInwardCount:",LastInwardCount)
            for val in LastInwardName:
                InLastUpdate = val["im_firstupdate"].strftime("%Y-%m-%d %H:%M")
            if LastInwardCount==0:
                InLastUpdate=inwardtime
        except:
            InLastUpdate="00:00"
            LastInwardName=[]
            LastInwardCount=0

        #Code to get the LastOut count
        try:
            outwardupdtrow = ReaderModel.objects.filter(bg_inorout="Outward",bg_companyid_id=plantid).values('bg_lastupdt','bg_zoneid_id').latest('bg_lastupdt')
            outwardtime = outwardupdtrow["bg_lastupdt"].strftime("%Y-%m-%d %H:%M")
            outwardzone = outwardupdtrow["bg_zoneid_id"]
            
            # print(outwardtime,outwardzone)
            LastOutwardName = ItemModel.objects.filter(im_companyid_id=plantid,im_firstupdate__gte=outwardtime,im_zonecurrentid_id=outwardzone).values('im_name'
                                                                                                                            ,'im_conditionid_id'
                                                                                                                            ,'im_statusid_id'
                                                                                                                            ,'im_categoryid_id'
                                                                                                                            ,'im_zonecurrentid_id'
                                                                                                                            ,'im_firstupdate')
            LastOutwardCount = LastOutwardName.count()
            
            for val in LastOutwardName:
                OutLastUpdate = val["im_firstupdate"].strftime("%Y-%m-%d %H:%M")
            if LastOutwardCount==0:
                OutLastUpdate=outwardtime
        except:
            OutLastUpdate="00:00"
            LastOutwardCount=0
            LastOutwardName=[]
        # print(LastInwardCount,LastOutwardCount)
        # outwardupdtrow = ReaderModel.objects.filter(bg_inorout="Outward").values('bg_lastupdt').latest('bg_lastupdt')
        # print(outwardupdtrow)
        
        #Logic to get the Last Day IN and Last Day OUT in the Plant
        #Current Date Getting
        tdy_date=datetime.strptime(tbl_date,"%Y-%m-%d")
        tdy_yr=tdy_date.strftime("%Y")
        tdy_mnth=tdy_date.strftime("%m")
        tdy_dte=tdy_date.strftime("%d")
        #print(tdy_yr,tdy_mnth,tdy_dte)

        #Getting Inward and Outward Readers Alone
        # readerrow=ReaderModel.objects.filter(Q(bg_inorout="Inward")| Q(bg_inorout="Outward"))
        readerrow=ReaderModel.objects.filter(Q(bg_inorout="Inward") | Q(bg_inorout="In"))
        # print(readerrow)
        LastInward_Item_Count_IN2 = 0; LastInward_Item_Count_IN1 = 0
        for reader in readerrow:
            Zone_Id=reader.bg_zoneid_id
            Zone_Name=ZoneConfiguration.objects.get(zn_id=Zone_Id).zn_name
            #print(Zone_Name)
            if Zone_Name != "MATE-B WIP IN":
                if Zone_Name == 'MATE-B IN 2':
                    LastInward_Item_Count_IN2=TagLocationModel.objects.filter(Q(tg_endlocation=Zone_Name
                                                            ,tg_endtime__year=str(tdy_yr)
                                                            ,tg_endtime__month=str(tdy_mnth)
                                                            ,tg_endtime__day=str(tdy_dte), tg_dwelltime__gte = '02:50:00'
                                                           )).count()
                elif Zone_Name == 'MATE-B IN 1':
                    LastInward_Item_Count_IN1=TagLocationModel.objects.filter(Q(tg_endlocation=Zone_Name
                                                            ,tg_endtime__year=str(tdy_yr)
                                                            ,tg_endtime__month=str(tdy_mnth)
                                                            ,tg_endtime__day=str(tdy_dte))).count()
        Tot_LastInward=LastInward_Item_Count_IN2+LastInward_Item_Count_IN1
        # print(Tot_LastInward)
        #print(Tot_LastInward)

        #LAST OUTWARD READER count
        outreaderrow=ReaderModel.objects.filter(bg_inorout="Outward")
        # print(readerrow)
        # print(Tot_LastOutward)
        LastOutward_Item_Count_OUT1 = 0; LastOutward_Item_Count_OUT2 = 0
        for reader in outreaderrow:
            Zone_Id=reader.bg_zoneid_id
            Zone_Name=ZoneConfiguration.objects.get(zn_id=Zone_Id).zn_name
            #print(Zone_Name)
            if Zone_Name == 'MATE-B OUT 2':
                LastOutward_Item_Count_OUT2=TagLocationModel.objects.filter(Q(tg_stlocation=Zone_Name
                                                           ,tg_starttime__year=str(tdy_yr)
                                                           ,tg_starttime__month=str(tdy_mnth)
                                                           ,tg_starttime__day=str(tdy_dte), 
                                                           tg_dwelltime__gte = '02:50:00',
                                                           tg_starttime__hour__gte = 5
                                                           ,tg_starttime__hour__lte = 1) | Q(tg_stlocation=Zone_Name
                                                           ,tg_starttime__year=str(tdy_yr)
                                                           ,tg_starttime__month=str(tdy_mnth)
                                                           ,tg_starttime__day=str(tdy_dte), tg_dwelltime = None,
                                                          )).count()
            
            else:
                LastOutward_Item_Count_OUT1 =TagLocationModel.objects.filter(Q(tg_stlocation=Zone_Name
                                                           ,tg_starttime__year=str(tdy_yr)
                                                           ,tg_starttime__month=str(tdy_mnth)
                                                           ,tg_starttime__day=str(tdy_dte), tg_dwelltime__gte = '00:45:00') | Q(tg_stlocation=Zone_Name
                                                           ,tg_starttime__year=str(tdy_yr)
                                                           ,tg_starttime__month=str(tdy_mnth)
                                                           ,tg_starttime__day=str(tdy_dte), tg_dwelltime = None)).count()
                
        Tot_LastOutward=LastOutward_Item_Count_OUT1 + LastOutward_Item_Count_OUT2
        
        #LastDay Outward and Inward New Logic
        #Getting Both inward and outward reader
        tdy_date_prsed=datetime.strptime(tbl_date,"%Y-%m-%d")
        table_tdy_yr=tdy_date_prsed.strftime("%Y")
        table_tdy_mnth=tdy_date_prsed.strftime("%m")
        table_tdy_dte=tdy_date_prsed.strftime("%d")
        TableData=[]
        Table_Readerrow=ReaderModel.objects.filter(Q(bg_inorout="Inward")| Q(bg_inorout="Outward") | Q(bg_inorout="In") )
        # print(table_tdy_yr, table_tdy_mnth, table_tdy_dte)
        #print("table_data", Table_Readerrow)
        Last_Movements = []
        for reader in Table_Readerrow:
            Zone_Id=reader.bg_zoneid_id
            Zone_Name=ZoneConfiguration.objects.get(zn_id=Zone_Id).zn_name
            # print("Zone_Name", Zone_Name)
            if Zone_Name == 'MATE-B OUT 2':
                Last_Movements=TagLocationModel.objects.filter(Q(tg_stlocation=Zone_Name
                                                           ,tg_starttime__year=str(table_tdy_yr)
                                                           ,tg_starttime__month=str(table_tdy_mnth)
                                                           ,tg_starttime__day=str(table_tdy_dte), tg_dwelltime__gte = '02:50:00',
                                                           tg_starttime__hour__gte = 5
                                                           ,tg_starttime__hour__lte = 1) | Q(tg_stlocation=Zone_Name
                                                           ,tg_starttime__year=str(table_tdy_yr)
                                                           ,tg_starttime__month=str(table_tdy_mnth)
                                                           ,tg_starttime__day=str(table_tdy_dte), tg_dwelltime = None,
                                                         ))
                # print("Last_Movements :", Last_Movements)
            elif Zone_Name == 'MATE-B IN 2':
                Last_Movements=TagLocationModel.objects.filter(Q(tg_endlocation=Zone_Name
                                                           ,tg_endtime__year=str(table_tdy_yr)
                                                           ,tg_endtime__month=str(table_tdy_mnth)
                                                           ,tg_endtime__day=str(table_tdy_dte), tg_dwelltime__gte = '02:50:00'
                                                          ))
            
            elif Zone_Name == 'MATE-B IN 1':
                Last_Movements=TagLocationModel.objects.filter(Q(tg_endlocation=Zone_Name
                                                           ,tg_endtime__year=str(tdy_yr)
                                                           ,tg_endtime__month=str(tdy_mnth)
                                                           ,tg_endtime__day=str(tdy_dte), tg_dwelltime__gte = '00:45:00'))
            elif Zone_Name == 'MATE-B OUT 1':
                Last_Movements=TagLocationModel.objects.filter(Q(tg_stlocation=Zone_Name
                                                           ,tg_starttime__year=str(table_tdy_yr)
                                                           ,tg_starttime__month=str(table_tdy_mnth)
                                                           ,tg_starttime__day=str(table_tdy_dte), tg_dwelltime__gte = '00:45:00') | Q(tg_stlocation=Zone_Name
                                                           ,tg_starttime__year=str(table_tdy_yr)
                                                           ,tg_starttime__month=str(table_tdy_mnth)
                                                           ,tg_starttime__day=str(table_tdy_dte), tg_dwelltime = None))
            # all_data = TagLocationModel.objects.all()
            # # print(all_data)
            # for data in all_data:
            #     print(data.tg_starttime)
            # print("date:",table_tdy_yr,table_tdy_mnth,table_tdy_dte,Zone_Name,Last_Movements)
            # print("Last Movements :", Zone_Name, len(Last_Movements))
            for movement in Last_Movements:
                Mac_Id=movement.tg_mac
                try:
                    Beacon_ID=BeaconModel.objects.get(bcn_macid=Mac_Id).bcn_id
                    # print('Beacon ID = ', Beacon_ID)
                    if Zone_Name == 'MATE-B IN 2' or Zone_Name == 'MATE-B IN 1':
                        Item_Zone_Name= movement.tg_endlocation
                        LastSeen_Time = movement.tg_endtime
                        LastSeen_Time = datetime.strftime(LastSeen_Time,"%Y %b %d, %H:%M:%S %p")
                    else:
                        Item_Zone_Name= movement.tg_stlocation
                        LastSeen_Time = movement.tg_starttime
                        LastSeen_Time = datetime.strftime(LastSeen_Time,"%Y %b %d, %H:%M:%S %p")
                    if Item_Zone_Name == "MATE-B OUT 1" or Item_Zone_Name == "MATE-B OUT 2":
                            StatusName = 'Dispatched'
                    else:
                            StatusName = 'In Production'
                    try:
                        Item_Row=ItemModel.objects.get(im_beaconid_id=Beacon_ID)
                        #print(Item_Row)
                        Item_Name=Item_Row.im_name
                        #print(Item_Name, movement.tg_mac)
                        ConditionName=ConditionModel.objects.get(cdn_id=Item_Row.im_conditionid_id).cdn_name
                        CategoryName=CategoryModel.objects.get(cm_id=Item_Row.im_categoryid_id).cm_name
                        #StatusName=StatusModel.objects.get(st_id=Item_Row.im_statusid_id).st_name
                        #Item_Zone_Name=ZoneConfiguration.objects.get(zn_id=Item_Row.im_zonecurrentid_id).zn_name
                        #print(StatusName)
                        TableData.append({"name":Item_Name,"condition":ConditionName
                                ,"status":StatusName,"category":CategoryName
                                ,"currentlocation":Item_Zone_Name
                                ,"lastseen":LastSeen_Time})
                    except Exception as e:
                        print("Error: ", e, 'Beacon ID = ', Beacon_ID)
                except Exception as e:
                    print(e, Mac_Id)
            Last_Movements = []
        #Getting Asset Data For updating in the table
        '''
        TableArray=[]
        TableArray.extend(LastInwardName)
        TableArray.extend(LastOutwardName)
        # print(TableArray)
        MyObj=[]
        for data in TableArray:
            cndnobj = ConditionModel.objects.get(cdn_id=data["im_conditionid_id"])
            cndnname = cndnobj.cdn_name
            stsobj = StatusModel.objects.get(st_id=data["im_statusid_id"])
            stsname = stsobj.st_name
            catobj = CategoryModel.objects.get(cm_id=data["im_categoryid_id"])
            catname = catobj.cm_name
            znobj = ZoneConfiguration.objects.get(zn_id=data["im_zonecurrentid_id"])
            znname = znobj.zn_name
            MyObj.append({"name":data["im_name"],"condition":cndnname
                          ,"status":stsname,"category":catname
                          ,"currentlocation":znname
                          ,"lastseen":data["im_firstupdate"]})'''
        #print(outwardtime)
        # print(TableData)
        return JsonResponse({"card":[{"In":inward},{"Out":outward}
                                    ,{"lastIn":Tot_LastInward
                                    ,"lastInTime":InLastUpdate}
                                    ,{"lastOut":Tot_LastOutward
                                    ,"lastOutTime":outwardtime}]
                                    ,"table":TableData},safe=False)
       

@csrf_exempt
def vendor_wise(request):
    if request.method == 'POST':
        inward_outward  = list(ReaderModel.objects.filter(Q(bg_inorout = 'In') |  Q(bg_inorout = 'Outward')).values('bg_id', 'bg_gatewayname'))
        vendor_name = CategoryModel.objects.values('cm_vendorname').distinct('cm_vendorname') 
        current_date = (datetime.today()).date() 
        current_month = current_date.month
        current_year  = current_date.year
        current_day = current_date.day
        vendor_list = []; category_table = []
        for in_out in inward_outward:
            for vn in vendor_name:
                categoryname = CategoryModel.objects.filter(cm_vendorname = vn['cm_vendorname']).values('cm_id','cm_name')
                for cn in categoryname:
                    # print(cn['cm_id'])
                    count = ItemModel.objects.filter(im_lastupdated__month = current_month,
                                             im_lastupdated__year  = current_year,
                                             im_lastupdated__day   = current_day, 
                                             im_zonecurrentid_id   = in_out['bg_id'],
                                             im_categoryid_id      = cn['cm_id']
                                             ).count()
                    category_table.append({"category_name":cn['cm_name'],"Location":in_out['bg_gatewayname'], "count":count})
                    vendor_list.append({"vendor_name":vn['cm_vendorname'], "category_name":cn['cm_name'],"Location":in_out['bg_gatewayname'], "count":count})
    return JsonResponse(vendor_list, safe = False)

@csrf_exempt
def category_name(request):
 if request.method == 'POST':
    inward_outward  = list(ReaderModel.objects.filter(Q(bg_inorout = 'In') |  Q(bg_inorout = 'Outward')).values('bg_id', 'bg_gatewayname', 'bg_inorout'))
    current_date = (datetime.today()).date() 
    current_month = current_date.month
    current_year  = current_date.year
    current_day = current_date.day
    category_table = []; category_nm = []; TotalCount = []
    categoryname = CategoryModel.objects.values('cm_id','cm_name')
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
            if in_out['bg_inorout'] == 'In':
                In_Ward = count
            if in_out['bg_inorout'] == 'Outward':
                Out_Ward = count
        category_table.append({"CategoryName":cn['cm_name'],"Total":Total_count,  "IN":In_Ward, "OUT":Out_Ward})
        category_nm.append(cn['cm_name'])
        TotalCount.append(Total_count)
    # dictionary = {"categoryname":category_nm, "totalcount":Total_count}
    return JsonResponse({"Location_Wise":category_table, "Category_Wise":{"categoryname":category_nm, "totalcount":TotalCount}}, safe = False)

@csrf_exempt
def category_name(request):
 if request.method == 'POST':
    category_nm = []; TotalCount = []
    categoryname = CategoryModel.objects.values('cm_id','cm_name')
    for cn in categoryname:
        Total_count = ItemModel.objects.filter(im_categoryid_id = cn['cm_id']).count()
        category_nm.append(cn['cm_name'])
        TotalCount.append(Total_count)
    return JsonResponse({"category_name":category_nm, "category_data":TotalCount}, safe = False)