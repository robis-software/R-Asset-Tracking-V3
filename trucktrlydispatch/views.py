from ctypes import sizeof
import json
from urllib import response
from django.shortcuts import render
from django.http.response import JsonResponse

from beacon_management.models import BeaconModel
from business_locations.models import ZoneConfiguration
from category_management.models import CategoryModel
from condition_management.models import ConditionModel
from item_management.models import ItemModel
from plant_management.models import PlantManagement
from reader_management.models import ReaderModel
from status_management.models import StatusModel
from tag_locationtracker.models import TagLocationModel
from datetime import  datetime , timedelta
from django.db.models import Q
from django.views.decorators.csrf import csrf_exempt

# Create your views here.

@csrf_exempt
def truckbasedtrolleyout(request):
    if request.method=="POST":
        tbl_date=datetime.now()
        table_tdy_yr=tbl_date.strftime("%Y")
        table_tdy_mnth=tbl_date.strftime("%m")
        table_tdy_dte=tbl_date.strftime("%d") 
        a=""
        b=[]
        Val=[]
        Table_Readerrow=ReaderModel.objects.filter(bg_inorout="Outward")
        for reader in Table_Readerrow:
            Zone_Id=reader.bg_zoneid_id
            Zone_Name=ZoneConfiguration.objects.get(zn_id=Zone_Id).zn_name
            Last_Movements=TagLocationModel.objects.filter(tg_stlocation=Zone_Name
                                                           ,tg_starttime__year=str(table_tdy_yr)
                                                           ,tg_starttime__month=str(table_tdy_mnth)  
                                                           ,tg_starttime__day=str(table_tdy_dte)).order_by('tg_starttime')
        # print(Last_Movements)
        for movement in Last_Movements:
                Mac_Id=movement.tg_mac
                LastSeen_Time=movement.tg_starttime
                # LastSeen_Time = datetime.strftime(LastSeen_Time,"%Y %b %d, %H:%M:%S %p")
                Beacon_ID=BeaconModel.objects.get(bcn_macid=Mac_Id).bcn_id
                try:
                 Item_Row=ItemModel.objects.get(im_beaconid_id=Beacon_ID)
                except:
                    pass
                Item_Name=Item_Row.im_name
                CategoryName=CategoryModel.objects.get(cm_id=Item_Row.im_categoryid_id).cm_name
                dir=[]
                dirr=[]  
                dirrr=[]
                Table=[{"name":Item_Name,"category":CategoryName}]  
                for i in Table:
                    if i['category']== 'TRUCK':
                        if(a!=''):
                            d=tr[0]['time']
                            intruck=d + timedelta(minutes=10)  
                            trolley=b 
                            for j in trolley:
                                    c=j['time']
                                    if c<=intruck or c==intruck:
                                        tt=datetime.strftime(c , "%Y %b %d, %H:%M:%S %p")
                                        d=j['name']   
                                        dict={"name":d,"time":tt}
                                        # dir.append(dict) 
                                        dir.append(d) 
                                    if c>intruck:      
                                            dic={"time":j['time'],"name":j['name']}
                                            dirr.append(dic)
                            Val.append({"truck":a,"trolley":dir})  
                            dirrr=[]
                            k=0
                            for i in dirr[k:]:
                                time=i['time']
                                total=time+timedelta(minutes=5)
                                dirrr=[]
                                for j in dirr[k:]:
                                    if(j['time']<=total):
                                        ttt=j['time']
                                        te=datetime.strftime(ttt,"%Y %b %d, %H:%M:%S %p")
                                        # dicc={"time":te,"name":j['name']}
                                        # dirrr.append(dicc)
                                        dirrr.append(j['name'])
                                        k=k+1
                                    else:
                                        break
                                k=k 
                                if(dirrr!=[]):
                                 Val.append({"truck":"","trolley":dirrr})
                                            
                        b=[]            
                        tr=[]
                        tr.append({"truck":Item_Name,"time":LastSeen_Time})
                        a=Item_Name
                    else:   
                        if(a!=''):
                            if(('RN ' not in i['name'] ) and ('DICV ' not in i['name']) ):
                              b.append({"time":LastSeen_Time,"name":i['name']})
        return JsonResponse(Val, safe=False)
       