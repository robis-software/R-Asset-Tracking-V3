from django.shortcuts import render
from django.http.response import JsonResponse
from django.views.decorators.csrf import csrf_exempt
from plant_management.models import PlantManagement
import json
from item_management.models import ItemModel
from tag_locationtracker.models import TagLocationModel
from django.db.models import Q
from reader_management.models import ReaderModel
from beacon_management.models import BeaconModel
from business_locations.models import ZoneConfiguration,AreaConfiguration,SiteConfiguration
from category_management.models import CategoryModel
import datetime
from condition_management.models import ConditionModel

# Create your views here.
def dwell_func(Sel_CatID, ZoneId, From_Date, To_Date):
    global dwelltime

    Format_Date = datetime.datetime.strptime(From_Date, '%Y-%m-%d')
    # print(Format_Date)
    From_Year = Format_Date.strftime("%Y")
    From_Month = Format_Date.strftime("%m")
    From_Day = Format_Date.strftime("%d")
    TagRow_data = []
    # if Sel_CatID != "Select All":
    if Sel_CatID < 12:
        # print(Sel_CatID)
        if Sel_CatID == 4:
            dwelltime = '00:45:00'
        else:
            dwelltime = '02:50:00'
        Zone_NM = ZoneConfiguration.objects.get(zn_id = ZoneId).zn_name
        bcnmac_id = [i['im_beaconid_id'] for i in list(ItemModel.objects.filter(im_categoryid_id = Sel_CatID).values("im_beaconid_id"))]
        mac_id = [j['bcn_macid'] for j in BeaconModel.objects.filter(bcn_id__in = bcnmac_id).values("bcn_macid")]
        fromdate = From_Date + ' 00:00:01'; todate = To_Date + ' 23:59:59'
        if From_Date!= To_Date:
            TagRow_data = list(TagLocationModel.objects.filter(
                                            # Q(tg_starttime__range=(fromdate,todate),tg_stlocation = Zone_NM)|
                                             Q(tg_endtime__range=(fromdate,todate), tg_endlocation = Zone_NM )
                                            ,tg_dwelltime__gte = dwelltime
                                            ,tg_mac__in = mac_id).order_by('tg_id'))
            TagRow_data += TagLocationModel.objects.filter(tg_dwelltime = None
                                            ,tg_endtime=None ,tg_mac__in = mac_id).order_by('tg_id')
            
        else:
            TagRow_data = list(TagLocationModel.objects.filter(
                                                            # Q(tg_starttime__year=From_Year,
                                                            # tg_starttime__month=From_Month,
                                                            # tg_starttime__day=From_Day,
                                                            # tg_stlocation = Zone_NM)|
                                                         Q( tg_endtime__year=From_Year
                                                            ,tg_endtime__month=From_Month
                                                            ,tg_endtime__day=From_Day, tg_endlocation = Zone_NM )
                                            ,tg_dwelltime__gte = dwelltime
                                            ,tg_mac__in = mac_id).order_by('tg_id'))
            TagRow_data += TagLocationModel.objects.filter(tg_dwelltime = None
                                            ,tg_endtime=None ,tg_mac__in = mac_id).order_by('tg_id')
    else:
        TagRow_data = []
    return TagRow_data
    

def MovementFunc(From_Location):
    if From_Location is None:
        frm_rdrRow=None
        From_Tot=" "
        Frm_ZoneId=" "
        Func_AreaID=" "
        Func_SiteID=" "
    else:
        try:
            frm_rdrRow = ReaderModel.objects.get(bg_gatewayname=From_Location)
            Frm_ZoneId=frm_rdrRow.bg_zoneid_id
            From_ZoneRow = ZoneConfiguration.objects.get(zn_id=Frm_ZoneId)
            From_ZoneName = From_ZoneRow.zn_name
            Func_AreaID=From_ZoneRow.zn_areaid_id
            From_AreaRow = AreaConfiguration.objects.get(ar_id=From_ZoneRow.zn_areaid_id)
            # From_AreaName = From_AreaRow.ar_name
            Func_SiteID=From_AreaRow.ar_sitekey_id
            # From_SiteRow = SiteConfiguration.objects.get(sc_id=From_AreaRow.ar_sitekey_id)
            # From_SiteName = From_SiteRow.sc_name
            # print(From_ZoneName,From_AreaName,From_SiteName)
            From_Tot = str(From_ZoneName)
        except:
            From_Tot=" "
            Frm_ZoneId=" "
            Func_AreaID=" "
            Func_SiteID=" "
    return From_Tot,Frm_ZoneId,Func_AreaID,Func_SiteID

'''
def SAZ_MovFunc(From_Location,SiteId,AreaId,ZoneId):
    if From_Location is None:
                frm_rdrRow=None
                From_Tot=" "
    else:
        frm_rdrRow = ReaderModel.objects.get(bg_gatewayname=From_Location)
        Frm_ZoneId=frm_rdrRow.bg_zoneid_id
        if ZoneId=="Select All" or ZoneId==Frm_ZoneId:
            From_ZoneRow = ZoneConfiguration.objects.get(zn_id=Frm_ZoneId)
            From_ZoneName = From_ZoneRow.zn_name
            if AreaId=="Select All" or AreaId==From_ZoneRow.zn_areaid_id:
                From_AreaRow = AreaConfiguration.objects.get(ar_id=From_ZoneRow.zn_areaid_id)
                From_AreaName = From_AreaRow.ar_name
                if SiteId=="Select All" or SiteId==From_AreaRow.ar_sitekey_id:
                    From_SiteRow = SiteConfiguration.objects.get(sc_id=From_AreaRow.ar_sitekey_id)
                    From_SiteName = From_SiteRow.sc_name
            # print(From_ZoneName,From_AreaName,From_SiteName)
            From_Tot = str(From_SiteName)+"/"+str(From_AreaName)+"/"+str(From_ZoneName)
        else:
            From_Tot = "Not Equal"
    return From_Tot  '''

@csrf_exempt
def InOutReport(request):
    if request.method == 'POST':
        print(request.GET["plantname"], " - INOUT")
        plntname = request.GET["plantname"]
        plantrow = PlantManagement.objects.get(pmcompanyname=plntname)
        # plantid=plantrow.pmid
        data = json.loads(request.body)
        Sel_CatID = data["io_category"]
        AreaId = data["io_areaid"]
        From_Date = data["io_frmdte"]
        To_Date = data["io_todte"]
        SiteId = data["io_siteid"]
        ZoneId = data["io_zoneid"]
        # print(Sel_CatID, AreaId, From_Date, To_Date, SiteId, ZoneId)
        #Filtering the Rows based on the selected date
        TagRow = dwell_func(Sel_CatID, ZoneId, From_Date, To_Date)
        in_outdata=[]
        for row in TagRow:
            From_Location = row.tg_stlocation
            To_Location = row.tg_endlocation
            From_Tot,Frm_ZoneId,Frm_AreaID,Frm_SiteID = MovementFunc(From_Location)
            To_Tot,To_ZoneId,To_AreaID,To_SiteID = MovementFunc(To_Location)
            if (ZoneId=="Select All" or Frm_ZoneId==ZoneId or To_ZoneId==ZoneId) and (AreaId=="Select All" 
                or Frm_AreaID==AreaId or To_AreaID==AreaId) and (SiteId=="Select All" 
                or Frm_SiteID==SiteId or To_SiteID==SiteId):
                Tag_Mac = row.tg_mac
                # print(Tag_Mac)
                try:
                    BeaconRow = BeaconModel.objects.get(bcn_macid=Tag_Mac)
                    Beacon_Id = BeaconRow.bcn_id
                    ItemRow  = ItemModel.objects.get(im_beaconid_id=Beacon_Id)
                    Item_Name = ItemRow.im_name
                except:
                    continue
                # print(Item_Name)
                #print(From_Location, ZoneId)
                CategoryId = ItemRow.im_categoryid_id
                if (Sel_CatID==CategoryId or Sel_CatID=="Select All"):
                    in_outdata.append({"name":Item_Name,"entrytime":row.tg_starttime,"exittime":row.tg_endtime
                                    ,"dwelltime":row.tg_dwelltime,"from":From_Tot,"to":To_Tot})         
            # print(CategoryId,AreaId,SiteId,ZoneId,From_Date,To_Date)
        return JsonResponse({"inoutdata":in_outdata},safe=False)

@csrf_exempt
def MovementsPerLocation(request):
    if request.method =="POST":
        plntname = request.GET["plantname"]
        plantrow = PlantManagement.objects.get(pmcompanyname=plntname)
        plantid=plantrow.pmid
        data = json.loads(request.body)
        # MP_SiteID = data["mpl_siteid"]
        # MP_AreaID = data["mpl_areaid"]
        MP_ZoneID = data["mpl_zoneid"]
        MP_From = data["mpl_frmdte"]
        MP_To = data["mpl_todte"]
        MP_Category_id = data['mpl_category']
        ItemRows = ItemModel.objects.filter(im_categoryid_id = MP_Category_id).values()
        zone_id = ZoneConfiguration.objects.get(zn_id=MP_ZoneID)
        # print(ItemRows)
        global TagRow
        MovementsArray=[]
        for item in ItemRows:
            # print(item.im_beaconid_id)
            MacId=BeaconModel.objects.get(bcn_id=item["im_beaconid_id"])
            #Getting the Category of the Item
            CatRow = CategoryModel.objects.get(cm_id=item["im_categoryid_id"])
            # print(MacId.bcn_macid)
            dwelltime = ""
            if CatRow.cm_id < 12:
                if CatRow.cm_id == 4:
                   dwelltime = "00:45:00"
                else:
                   dwelltime = "02:50:00"
                  
                Format_Date = datetime.datetime.strptime(MP_From, '%Y-%m-%d')
                From_Year = Format_Date.strftime("%Y")
                From_Month = Format_Date.strftime("%m")
                From_Day = Format_Date.strftime("%d") 
                
                if MP_From!= MP_To:
                    TagRow = TagLocationModel.objects.filter(Q(tg_starttime__range=(MP_From,MP_To))
                                                                | Q(tg_endtime__range=(MP_From,MP_To))
                                                                ,tg_mac=MacId.bcn_macid, tg_stlocation = zone_id.zn_name
                                                                ,tg_dwelltime__gte = dwelltime).order_by('-tg_starttime','-tg_endtime')
                else:
                    TagRow = TagLocationModel.objects.filter(Q(tg_starttime__year=From_Year, 
                                                               tg_starttime__month = From_Month,
                                                               tg_starttime__day = From_Day)| 
                                                             Q(tg_endtime__year=From_Year, 
                                                               tg_endtime__month = From_Month,
                                                               tg_endtime__day = From_Day)
                                                                ,tg_mac=MacId.bcn_macid, tg_stlocation = zone_id.zn_name
                                                                ,tg_dwelltime__gte = dwelltime).order_by('-tg_starttime','-tg_endtime')
                
            # print(TagRow.values())
            # print(TagRow.count())
            if TagRow.count()>0:
                # print(TagRow[0].tg_starttime,TagRow[0].tg_endtime)
                # print(item.im_name)
                # print(CatRow.cm_name)
                # print(TagRow.count())
                try:
                    MovementsArray.append({"name":item["im_name"],"category":CatRow.cm_name
                                        ,"lastmovement":TagRow[0].tg_endtime
                                        ,"movements":TagRow.count()})
                except:
                   pass
        # print("This is the count of tags:",TagRow)
    return JsonResponse({"mpl":MovementsArray},safe=False)

@csrf_exempt
def DwellTime(request):
    if request.method =="POST":
        plntname = request.GET["plantname"]
        plantrow = PlantManagement.objects.get(pmcompanyname=plntname)
        plantid=plantrow.pmid
        data = json.loads(request.body)
        D_SiteId = data["dr_siteid"]
        D_AreaId = data["dr_areaid"]
        D_ZoneId = data["dr_zoneid"]
        D_CategoryId = data["dr_category"]
        D_Type = data["dr_dwelltype"]
        D_Operator1 = data["dr_dwelloperator1"]
        D_Operand1 = data["dr_dwelloperand1"]
        # D_LogicalOprtr = data["dr_logicaloperator"]
        # D_Operator2 = data["dr_dwelloperator2"]
        # D_Operand2 = data["dr_dwelloperand2"]
        D_FromDate = data["dr_frmdte"]
        D_ToDate = data["dr_todte"]
        dwell_data = []
        if D_CategoryId < 12:
            if D_Type == "MINUTES":
                D_Operand1=D_Operand1*60
                m1, s1 = divmod(D_Operand1, 60)
                h1, m1 = divmod(m1, 60)
                OprndTime1 = str(h1)+":"+str(m1)+":"+str(s1)
                return JsonResponse([],safe=False)
                # D_Operand2=D_Operand2*60
                # m2, s2 = divmod(D_Operand2, 60)
                # h2, m2 = divmod(m2, 60)
                # OprndTime2 = str(h2)+":"+str(m2)+":"+str(s2)
            elif D_Type == "HOURS":
                OprndTime1 = str(D_Operand1)+":"+str(00)+":"+str(00)
                # OprndTime2 = str(D_Operand2)+":"+str(00)+":"+str(00)
            elif D_Type == "DAYS":
                D_Operand1=D_Operand1*86400
                m1, s1 = divmod(D_Operand1, 60)
                h1, m1 = divmod(m1, 60)
                OprndTime1 = str(h1)+":"+str(m1)+":"+str(s1)
                # D_Operand2=D_Operand2*86400
                # m2, s2 = divmod(D_Operand2, 60)
                # h2, m2 = divmod(m2, 60)
                # OprndTime2 = str(h2)+":"+str(m2)+":"+str(s2)
                # print(OprndTime1,OprndTime2)
            elif D_Type == "MONTHS":
                D_Operand1=D_Operand1*2678400
                m1, s1 = divmod(D_Operand1, 60)
                h1, m1 = divmod(m1, 60)
                OprndTime1 = str(h1)+":"+str(m1)+":"+str(s1)
                # D_Operand2=D_Operand2*2678400
                # m2, s2 = divmod(D_Operand2, 60)
                # h2, m2 = divmod(m2, 60)
                # OprndTime2 = str(h2)+":"+str(m2)+":"+str(s2)
            
            # if D_LogicalOprtr=="NONE":
            datequery = "tg_starttime>='"+str(D_FromDate)+"' AND tg_starttime<='"+str(D_ToDate)+"'"
            if D_Operator1 == "EQUALS":   
                timequery = "tg_dwelltime='"+str(OprndTime1)+"'"
            elif D_Operator1 == "NOT EQUALS":
                timequery = "tg_dwelltime!='"+str(OprndTime1)+"'"
            elif D_Operator1 == "LESS THAN":
                timequery = "tg_dwelltime<'"+str(OprndTime1)+"'"
            elif D_Operator1 == "LESS THAN OR EQUALS":
                timequery = "tg_dwelltime<='"+str(OprndTime1)+"'"
            elif D_Operator1 == "MORE THAN":
                timequery = "tg_dwelltime>'"+str(OprndTime1)+"'"
            elif D_Operator1 == "MORE THAN OR EQUALS":
                timequery = "tg_dwelltime>='"+str(OprndTime1)+"'"
            # else:
            #     datequery = "tg_starttime>='"+str(D_FromDate)+"' AND tg_starttime<='"+str(D_ToDate)+"'"
            #     if D_LogicalOprtr=="AND":
            #         if D_Operator1 == "EQUALS":   
            #             timequery = "tg_dwelltime='"+str(OprndTime1)+"'"
            #         elif D_Operator1 == "NOT EQUALS":
            #             timequery = "tg_dwelltime!='"+str(OprndTime1)+"'"
            #         elif D_Operator1 == "LESS THAN":
            #             timequery = "tg_dwelltime<'"+str(OprndTime1)+"'"
            #         elif D_Operator1 == "LESS THAN OR EQUALS":
            #             timequery = "tg_dwelltime<='"+str(OprndTime1)+"'"
            #         elif D_Operator1 == "MORE THAN":
            #             timequery = "tg_dwelltime>'"+str(OprndTime1)+"'"
            #         elif D_Operator1 == "MORE THAN OR EQUALS":
            #             timequery = "tg_dwelltime>='"+str(OprndTime1)+"'"
            #         if D_Operator2 == "EQUALS":
            #             timequery = str(timequery)+" AND tg_dwelltime='"+str(OprndTime2)+"'"
            #         elif D_Operator2 == "NOT EQUALS":
            #             timequery = str(timequery)+" AND tg_dwelltime!='"+str(OprndTime2)+"'"
            #         elif D_Operator2 == "LESS THAN":
            #             timequery = str(timequery)+" AND tg_dwelltime<'"+str(OprndTime2)+"'"
            #         elif D_Operator2 == "LESS THAN OR EQUALS":
            #             timequery = str(timequery)+" AND tg_dwelltime<='"+str(OprndTime2)+"'"
            #         elif D_Operator2 == "MORE THAN":
            #             timequery = str(timequery)+" AND tg_dwelltime>'"+str(OprndTime2)+"'"
            #         elif D_Operator2 == "MORE THAN OR EQUALS":
            #             timequery = str(timequery)+" AND tg_dwelltime>='"+str(OprndTime2)+"'"
            #     else:
            #         if D_Operator1 == "EQUALS":   
            #             timequery = "tg_dwelltime='"+str(OprndTime1)+"'"+" OR tg_dwelltime='"+str(OprndTime2)+"'"
            #         elif D_Operator1 == "NOT EQUALS":
            #             timequery = "tg_dwelltime!='"+str(OprndTime1)+"'"+" OR tg_dwelltime!='"+str(OprndTime2)+"'"
            #         elif D_Operator1 == "LESS THAN":
            #             timequery = "tg_dwelltime<'"+str(OprndTime1)+"'"+" OR tg_dwelltime<'"+str(OprndTime2)+"'"
            #         elif D_Operator1 == "LESS THAN OR EQUALS":
            #             timequery = "tg_dwelltime<='"+str(OprndTime1)+"'"+" OR tg_dwelltime<='"+str(OprndTime2)+"'"
            #         elif D_Operator1 == "MORE THAN":
            #             timequery = "tg_dwelltime>'"+str(OprndTime1)+"'"+" OR tg_dwelltime>'"+str(OprndTime2)+"'"
            #         elif D_Operator1 == "MORE THAN OR EQUALS":
            #             timequery = "tg_dwelltime>='"+str(OprndTime1)+"'"+" OR tg_dwelltime>='"+str(OprndTime2)+"'"
            #         if D_Operator2 == "EQUALS":   
            #             timequery = str(timequery)+" OR tg_dwelltime='"+str(OprndTime2)+"'"
            #         elif D_Operator2 == "NOT EQUALS":
            #             timequery = str(timequery)+" OR tg_dwelltime!='"+str(OprndTime2)+"'"
            #         elif D_Operator2 == "LESS THAN":
            #             timequery = str(timequery)+" OR tg_dwelltime<'"+str(OprndTime2)+"'"
            #         elif D_Operator2 == "LESS THAN OR EQUALS":
            #             timequery = str(timequery)+" OR tg_dwelltime<='"+str(OprndTime2)+"'"
            #         elif D_Operator2 == "MORE THAN":
            #             timequery = str(timequery)+" OR tg_dwelltime>'"+str(OprndTime2)+"'"
            #         elif D_Operator2 == "MORE THAN OR EQUALS":
            #             timequery = str(timequery)+" OR tg_dwelltime>='"+str(OprndTime2)+"'"
            # print(timequery)
            bcnmac_id = [i['im_beaconid_id'] for i in list(ItemModel.objects.filter(im_categoryid_id = D_CategoryId).values("im_beaconid_id"))]
            mac_id = tuple([j['bcn_macid'] for j in BeaconModel.objects.filter(bcn_id__in = bcnmac_id).values("bcn_macid")])
            # mac_query =  str(mac_id)+"'"
            sql="SELECT * FROM public.tag_locationtracker_taglocationmodel WHERE "+str(datequery)+" AND "+str(timequery) + " AND " + "tg_mac IN"+ str(mac_id)
            # print(TagLocationModel.objects.raw(sql))
            for i in TagLocationModel.objects.raw(sql):
                From_Location = i.tg_stlocation
                To_Location = i.tg_endlocation
                From_Tot,Frm_ZoneId,Frm_AreaID,Frm_SiteID = MovementFunc(From_Location)
                To_Tot,To_ZoneId,To_AreaID,To_SiteID = MovementFunc(To_Location)
                if (D_ZoneId=="Select All" or Frm_ZoneId==D_ZoneId or To_ZoneId==D_ZoneId) and (D_AreaId=="Select All" 
                    or Frm_AreaID==D_AreaId or To_AreaID==D_AreaId) and (D_SiteId=="Select All" 
                    or Frm_SiteID==D_SiteId or To_SiteID==D_SiteId):
                    Tag_Mac = i.tg_mac
                    try:
                        BeaconRow = BeaconModel.objects.get(bcn_macid=Tag_Mac)
                        Beacon_Id = BeaconRow.bcn_id
                        ItemRow  = ItemModel.objects.get(im_beaconid_id=Beacon_Id)
                        Item_Name = ItemRow.im_name                        
                        CategoryId = ItemRow.im_categoryid_id
                        # print(Item_Name)
                        if (D_CategoryId==CategoryId or D_CategoryId=="Select All"):
                            dwell_seconds=i.tg_dwelltime.total_seconds()
                            day = dwell_seconds // (24 * 3600)
                            dwell_seconds = dwell_seconds % (24 * 3600)
                            hour = dwell_seconds // 3600
                            dwell_seconds %= 3600
                            minutes = dwell_seconds // 60
                            dwell_seconds %= 60
                            seconds = dwell_seconds
                            dwelltime=str(int(day))+"days "+str(int(hour))+":"+str(int(minutes))+":"+str(int(seconds))
                            dwell_data.append({"name":Item_Name,"entrytime":i.tg_starttime,"exittime":i.tg_endtime
                                            ,"dwelltime":dwelltime,"from":From_Tot,"to":To_Tot})
                    except:
                        pass
        return JsonResponse(dwell_data,safe=False)

@csrf_exempt
def AssetAvailability(request):
    if request.method =="POST":
        plntname = request.GET["plantname"]
        plantrow = PlantManagement.objects.get(pmcompanyname=plntname)
        plantid=plantrow.pmid
        data = json.loads(request.body)
        AA_SiteId = data["aa_siteid"]
        AA_AreaId = data["aa_areaid"]
        AA_ZoneId = data["aa_zoneid"]
        AA_CategoryId = data["aa_category"]
        AA_FromDate = data["aa_frmdte"]
        AA_ToDate = data["aa_todte"]
        AA_Searchby = data["aa_searchby"]
        if AA_Searchby=="NEXT SERVICE":
            itemrow = ItemModel.objects.filter(Q(im_zonecurrentid=AA_ZoneId)
                                                & Q(im_areaid=AA_AreaId)
                                                & Q(im_siteid=AA_SiteId)
                                                & Q(im_categoryid=AA_CategoryId)
                                                ,im_companyid_id=plantid,br_lastservice__range=(AA_FromDate,AA_ToDate))
        elif AA_Searchby=="EXPIRATION DATE":
            itemrow = ItemModel.objects.filter(Q(im_zonecurrentid=AA_ZoneId)
                                                & Q(im_areaid=AA_AreaId)
                                                & Q(im_siteid=AA_SiteId)
                                                & Q(im_categoryid=AA_CategoryId)
                                               ,im_companyid_id=plantid,wr_expireson__range=(AA_FromDate,AA_ToDate))
        asset_data = []
        if AA_CategoryId < 12:
            if AA_Searchby=="LAST SEEN":
                itemrow = ItemModel.objects.filter(Q(im_zonecurrentid=AA_ZoneId)
                                                    & Q(im_areaid=AA_AreaId)
                                                    & Q(im_siteid=AA_SiteId)
                                                    & Q(im_categoryid=AA_CategoryId)
                                                    ,im_companyid_id=plantid,im_lastupdated__range=(AA_FromDate,AA_ToDate))        
            for i in itemrow:
                # print(i.im_lastupdated)
                ZoneRow = ZoneConfiguration.objects.get(zn_id=i.im_zonecurrentid_id)
                ZoneLctn = ZoneRow.zn_name
                Loc_Tot,Frm_ZoneId,Frm_AreaID,Frm_SiteID = MovementFunc(ZoneLctn)
                CatRow = CategoryModel.objects.get(cm_id=i.im_categoryid_id)
                CatName = CatRow.cm_name
                CondRow = ConditionModel.objects.get(cdn_id=i.im_conditionid_id)
                CondName = CondRow.cdn_name
                asset_data.append({"name":i.im_name,"category":CatName,"condition":CondName
                                ,"nextservice":i.br_lastservice,"expireson":i.wr_expireson
                                ,"lastseen":i.im_lastupdated,"currentlocation":Loc_Tot})            
        return JsonResponse(asset_data,safe=False)
