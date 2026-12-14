from __future__ import absolute_import, unicode_literals
from celery import shared_task
from AssetTracking.settings import BASE_DIR,EMAIL_HOST_USER,EMAIL_HOST,EMAIL_PORT,EMAIL_HOST_PASSWORD
from email.mime.base import MIMEBase
from email import encoders
import json
# import pandas as pd
import datetime
import xlwt
import calendar
from datetime import date, timedelta
from django.http import response
from django.http.response import HttpResponse, JsonResponse
from django.shortcuts import render
from django.views.decorators.csrf import csrf_exempt
from workflow_dashboard.models import WorkflowModel
from workflow_dashboard.serializers import WorkflowSerializer
from rest_framework.parsers import JSONParser
from django.core.mail import send_mail, EmailMessage
import os
from django_celery_beat.models import PeriodicTask, CrontabSchedule
from business_locations.models import ZoneConfiguration
from reader_management.models import ReaderModel
from item_management.models import ItemModel
from category_management.models import CategoryModel
from rest_framework.response import Response
import smtplib
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from django.db.models import Q
import numpy as np

def zonelocation(row):
    Locations=[]
    for zoneid in row:
        # #print(zoneid)
        zonename = ZoneConfiguration.objects.get(pk=zoneid['bg_zoneid_id'])
        # #print(zonename.zn_name)
        Locations.append(zonename.zn_name)
    return Locations

@csrf_exempt
def LastReport(request,wfeventcode):
# def LastReport(request):
    # request=""
    #Need to chage in future
    workflowtab = WorkflowModel.objects.get(wfeventcode=wfeventcode)
    plantid=workflowtab.wfplantname_id
    # plantid=1
    response = HttpResponse(content_type='application/ms-excel')
    response['Content-Disposition'] = 'attachment; filename=AssetTracking' + \
                                    str(datetime.datetime.now())+'.xls'
    #Generate excel workbook                               
    wb=xlwt.Workbook(encoding='utf-8')
    #Generate Sheet 1
    ws1=wb.add_sheet("Categorywise Asset Count")
    ws1.show_grid = False
    #Where to start
    row_num = 1
    col_num = 2
    
    border_style =xlwt.XFStyle()
    border_style1=xlwt.XFStyle()
    font_style = xlwt.XFStyle()
    font_style1 = xlwt.XFStyle()
    border_style2 = xlwt.XFStyle()
    
    #Font style
    font_style.font.bold = True
    pattern = xlwt.Pattern()
    pattern.pattern = xlwt.Pattern.SOLID_PATTERN
    pattern.pattern_fore_colour = xlwt.Style.colour_map['red']
    font_style.pattern=pattern

    #Adding Borders to the Excel
    borders = xlwt.Borders()
    borders.left=2
    borders.right=2
    borders.top=2
    borders.bottom=2
   
    alignment = xlwt.Alignment()
    alignment.horz = xlwt.Alignment.HORZ_CENTER
    alignment.vert = xlwt.Alignment.VERT_CENTER
    alignment.wrap = 2
    font_style.alignment = alignment
    font_style1.alignment = alignment
    border_style.alignment = alignment

    pattern = xlwt.Pattern()
    pattern.pattern = xlwt.Pattern.SOLID_PATTERN
    pattern.pattern_fore_colour = xlwt.Style.colour_map['lime']
    border_style1.font.bold = True
    border_style1.pattern = pattern
    
    font_style.borders=borders
    thinborder=xlwt.Borders()
    thinborder.left=1
    thinborder.right=1
    thinborder.top=1
    thinborder.bottom=1
    border_style2.borders = borders

    font2 = xlwt.Font()
    font2.colour_index=xlwt.Style.colour_map['red']
    font2.name = 'Arial'
    font2.bold = True
    font2.height = 160
    font_style1.font = font2
    
    font3 = xlwt.Font()
    font3.colour_index=xlwt.Style.colour_map['black']
    font3.name = 'Arial'
    font3.bold = False
    font3.height = 160
    border_style1.font = font3
    border_style.font  = font3
    border_style2.font = font3
    
    font4 = xlwt.Font()
    font4.colour_index=xlwt.Style.colour_map['white']
    font4.name = 'Arial'
    font4.bold = True
    font4.height = 160
    font_style.font = font4
    
    border_style.borders  = thinborder
    border_style1.borders = thinborder
    font_style1.borders   = thinborder
    font_style.borders    = thinborder
    border_style2.borders = thinborder

    global asset_code
    ws1.write_merge(row_num,row_num+1,col_num,col_num+9,"ASSET TRACKING REPORT", font_style1)
    row_num = 4
    ws1.col(col_num).width = 8500
    ws1.col(col_num+1).width = 3100
    ws1.col(col_num+2).width = 2500
    ws1.col(col_num+3).width = 2600
    ws1.col(col_num+8).width = 3800

    ws1.col(col_num+4).width = 3000
    ws1.col(col_num+5).width = 3300
    ws1.col(col_num+6).width = 3600
    ws1.col(col_num+7).width = 3700
    ws1.col(col_num+8).width = 3800
    #Heading of Categorywise sheet
    ws1.write_merge(row_num,row_num+1,col_num,col_num,"Category Name",      font_style)
    ws1.write_merge(row_num,row_num+1,col_num+1,col_num+1,"Unit Name",      font_style)
    ws1.write_merge(row_num,row_num+1,col_num+2,col_num+2,"Total Count",    font_style)
    ws1.write_merge(row_num,row_num+1,col_num+3,col_num+3,"In Side",       font_style)
    ws1.write_merge(row_num,row_num+1,col_num+4,col_num+4,"Out Side",      font_style)
    ws1.write_merge(row_num,row_num,col_num+5,col_num+9,"Asset OutSide the Plant",  font_style)
    ws1.write_merge(row_num+1,row_num+1,col_num+5,col_num+5,"<1 day",       font_style)
    ws1.write_merge(row_num+1,row_num+1,col_num+6,col_num+6,"1 to 3 days",  font_style)
    ws1.write_merge(row_num+1,row_num+1,col_num+7,col_num+7,"4 to 10 days", font_style)
    ws1.write_merge(row_num+1,row_num+1,col_num+8,col_num+8,"11 to 30 days",font_style)
    ws1.write_merge(row_num+1,row_num+1,col_num+9,col_num+9,">30 days",     font_style)

    #Creating Sheet for Assets Not found within Last 1 to 30 days
    InwardReaders=ReaderModel.objects.filter(Q(bg_inorout="Inward") | Q(bg_inorout="In"),bg_companyid_id=plantid).values('bg_zoneid_id')
    #Getting Outward Reader Names
    OutwardReaders=ReaderModel.objects.filter(bg_inorout="Outward",bg_companyid_id=plantid).values('bg_zoneid_id')
    #Getting Category Names
    # print(InwardReaders, OutwardReaders)
    #####################################  Get the category names in order wise #############################
    CatgryNames = []
    row_num=row_num+1
    unitname = CategoryModel.objects.all().values("cm_unitname").distinct('cm_unitname')
    for unit_nme in unitname:
        CatNames = CategoryModel.objects.filter(cm_unitname = unit_nme['cm_unitname']).values("cm_name","cm_id").order_by('cm_name')
        CatgryNames.append(CatNames)
    CatgryNames = np.concatenate(CatgryNames)
    # print(CatgryNames)
    ############################################################################################################
    Totalcount=0
    Totincount=0
    Totoutcount=0
    CatTottil1=0
    CatTottil3=0
    CatTottil10=0
    CatTottil30=0
    CatTotgrt30=0
    CatTotless1data=[]
    CatTotless3data=[]
    CatBet4to10data=[]
    CatBet10to30data=[]
    CatGrt30data=[]
    
    for category in CatgryNames:
        catnme=category["cm_name"]
        catid=category["cm_id"]   
        Totalcount,incount,outcount,Totbw0to1,Totbw1to3,Totbw4to10,Totbw10to30,Totgte30,less1data,less3data,btw4to10data,btw10to30data,grtr30data=catwise(plantid,catid,InwardReaders,OutwardReaders)
        CatTotless1data.extend(less1data)
        CatTotless3data.extend(less3data)
        CatBet4to10data.extend(btw4to10data)
        CatBet10to30data.extend(btw10to30data)
        CatGrt30data.extend(grtr30data)
        # print(catnme)
        unit_name = CategoryModel.objects.get(cm_name = catnme).cm_unitname
        ws1.write(row_num+1,col_num,catnme,border_style2)
        ws1.write(row_num+1,col_num+1,unit_name,border_style)
        ws1.write(row_num+1,col_num+2,Totalcount,border_style)
        ws1.write(row_num+1,col_num+3,incount,border_style)
        ws1.write(row_num+1,col_num+4,outcount,border_style)
        ws1.write(row_num+1,col_num+5,Totbw0to1,border_style)
        ws1.write(row_num+1,col_num+6,Totbw1to3,border_style)
        ws1.write(row_num+1,col_num+7,Totbw4to10,border_style)
        ws1.write(row_num+1,col_num+8,Totbw10to30,border_style)
        ws1.write(row_num+1,col_num+9,Totgte30,border_style)
        Totalcount=incount+outcount
        Totincount+=incount
        Totoutcount+=outcount
        CatTottil1+=Totbw0to1
        CatTottil3+=Totbw1to3
        CatTottil10+=Totbw4to10
        CatTottil30+=Totbw10to30
        CatTotgrt30+=Totgte30
        row_num+=1
    
    row_num+=1
    ws1.write_merge(row_num,row_num, col_num,col_num+1,"Total",border_style1)
    ws1.write(row_num,col_num+2,(Totincount+Totoutcount),border_style1)
    ws1.write(row_num,col_num+3,Totincount,border_style1)
    ws1.write(row_num,col_num+4,Totoutcount,border_style1)
    ws1.write(row_num,col_num+5,CatTottil1,border_style1)
    ws1.write(row_num,col_num+6,CatTottil3,border_style1)
    ws1.write(row_num,col_num+7,CatTottil10,border_style1)
    ws1.write(row_num,col_num+8,CatTottil30,border_style1)
    ws1.write(row_num,col_num+9,CatTotgrt30,border_style1)
    
    #################  ASSET OUTSIDE THE PLANT ########################

    ws2=wb.add_sheet("Assets OutSide the Plant")
    ws2.show_grid = False
    ws2.write(1,1,"ASSET OUTSIDE DATA",font_style1)
    catdata_row=3
    catdata_col=1
    
    ws2.col(catdata_col).width = 10500
    ws2.col(catdata_col+1).width = 5000
    
    ws2.write(catdata_row,catdata_col,"Assets Outside the Plant <1 days",font_style)
    ws2.write(catdata_row+1,catdata_col,"Asset Name",font_style)
    ws2.write(catdata_row+1,catdata_col+1,"Unit Name",font_style)
    ws2.write(catdata_row+1,catdata_col+2,"Asset Code",font_style)
    ws2.write(catdata_row+1,catdata_col+3," Out Time",font_style)
    catdata_row=5
    # print(CatTotless1data)
    for less1data in CatTotless1data:
        unit_name = CategoryModel.objects.get(cm_id = less1data.im_categoryid_id).cm_unitname
        #print(less3data.im_name,less3data.im_lastupdated)
        if less1data.im_assetcode == 'False' or less1data.im_assetcode == 'None':
            asset_code ='-'
        else:
            asset_code = less1data.im_assetcode
        ws2.write(catdata_row,catdata_col,less1data.im_name,border_style2)
        ws2.write(catdata_row,catdata_col+1,unit_name,border_style)
        ws2.write(catdata_row,catdata_col+2,asset_code,border_style)
        ws2.write(catdata_row,catdata_col+3,less1data.im_lastupdated.strftime("%d-%m-%Y %H:%M"),border_style)
        catdata_row+=1
    
    ws2.col(catdata_col).width = 10800
    ws2.col(catdata_col+1).width = 3000
    ws2.col(catdata_col+2).width = 5500
    ws2.col(catdata_col+3).width = 5000

    ws2.write(catdata_row+1,catdata_col,"Assets Outside the Plant Between 1 to 3 days",font_style)
    ws2.write(catdata_row+2,catdata_col,"Asset Name",font_style)
    ws2.write(catdata_row+2,catdata_col+1,"Unit Name",font_style)
    ws2.write(catdata_row+2,catdata_col+2,"Asset Code",font_style)
    ws2.write(catdata_row+2,catdata_col+3," Out Time",font_style)
    catdata_row+=3
    for bet1to3data in CatTotless3data:
        unit_name = CategoryModel.objects.get(cm_id = bet1to3data.im_categoryid_id).cm_unitname
        #print(less3data.im_name,less3data.im_lastupdated)
        if bet1to3data.im_assetcode == 'False' or bet1to3data.im_assetcode == 'None':
            asset_code ='-'
        else:
            asset_code = bet1to3data.im_assetcode
        ws2.write(catdata_row,catdata_col,bet1to3data.im_name,border_style2)
        ws2.write(catdata_row,catdata_col+1,unit_name,border_style)
        ws2.write(catdata_row,catdata_col+2,asset_code,border_style)
        ws2.write(catdata_row,catdata_col+3,bet1to3data.im_lastupdated.strftime("%d-%m-%Y %H:%M"),border_style)
        catdata_row+=1

    # # catdata_row=4
    # # catdata_col+=3    
     
    ws2.col(catdata_col).width = 10800
    ws2.col(catdata_col+1).width = 3000
    ws2.col(catdata_col+2).width = 5500
    ws2.col(catdata_col+3).width = 5000

    # #Assets Not found between 4 to 10 days
    ws2.write(catdata_row+1,catdata_col,"Assets Outside the Plant Between 4 to 10 days",font_style)
    ws2.write(catdata_row+2,catdata_col,"Asset Name",font_style)
    ws2.write(catdata_row+2,catdata_col+1,"Unit Name",font_style)
    ws2.write(catdata_row+2,catdata_col+2,"Asset Code",font_style)
    ws2.write(catdata_row+2,catdata_col+3," Out Time",font_style)
    catdata_row+=3
    for bet4to10data in CatBet4to10data:
        unit_name = CategoryModel.objects.get(cm_id = bet4to10data.im_categoryid_id).cm_unitname
        if bet4to10data.im_assetcode == 'False' or bet4to10data.im_assetcode == 'None':
            asset_code ='-'
        else:
            asset_code = bet4to10data.im_assetcode
        #print(less3data.im_name,less3data.im_lastupdated)
        ws2.write(catdata_row,catdata_col,bet4to10data.im_name,border_style2)
        ws2.write(catdata_row,catdata_col+1,unit_name,border_style)
        ws2.write(catdata_row,catdata_col+2,asset_code,border_style)
        ws2.write(catdata_row,catdata_col+3,bet4to10data.im_lastupdated.strftime("%d-%m-%Y %H:%M"),border_style)
        catdata_row+=1

    # # catdata_row=4
    # # catdata_col+=3
    
    ws2.col(catdata_col).width = 10800
    ws2.col(catdata_col+1).width = 3000
    ws2.col(catdata_col+2).width = 5500
    ws2.col(catdata_col+3).width = 5000
    # #Assets Not found between 11 to 30 days
    ws2.write(catdata_row+1,catdata_col,"Assets Outside the Plant Between 11 to 30 days",font_style)
    ws2.write(catdata_row+2,catdata_col,"Asset Name",font_style)
    ws2.write(catdata_row+2,catdata_col+1,"Unit Name",font_style)
    ws2.write(catdata_row+2,catdata_col+2,"Asset Code",font_style)
    ws2.write(catdata_row+2,catdata_col+3," Out Time",font_style)
    catdata_row+=3
    # #print(catdata_row,catdata_col)
    for bet11to30data in CatBet10to30data:
        unit_name = CategoryModel.objects.get(cm_id = bet11to30data.im_categoryid_id).cm_unitname
        if bet11to30data.im_assetcode == 'False' or bet11to30data.im_assetcode == 'None':
            asset_code ='-'
        else:
            asset_code = bet11to30data.im_assetcode
        ws2.write(catdata_row,catdata_col,bet11to30data.im_name,border_style2)
        ws2.write(catdata_row,catdata_col+1,unit_name,border_style)
        ws2.write(catdata_row,catdata_col+2,asset_code,border_style)
        ws2.write(catdata_row,catdata_col+3,bet11to30data.im_lastupdated.strftime("%d-%m-%Y %H:%M"),border_style)
        catdata_row+=1

    # catdata_row=4
    # catdata_col+=3

    ws2.col(catdata_col).width = 10800
    ws2.col(catdata_col+1).width = 3000
    ws2.col(catdata_col+2).width = 5500
    ws2.col(catdata_col+3).width = 5000

    # #Assets Not found greater than 30 days
    ws2.write(catdata_row+1,catdata_col,"Assets Outside the Plant > 30 days",font_style)
    ws2.write(catdata_row+2,catdata_col,"Asset Name",font_style)
    ws2.write(catdata_row+2,catdata_col+1,"Unit Name",font_style)
    ws2.write(catdata_row+2,catdata_col+2,"Asset Code",font_style)
    ws2.write(catdata_row+2,catdata_col+3," Out Time",font_style)
    # # #print(catdata_row,catdata_col)
    catdata_row+=3
    # # #print(catdata_row,catdata_col)
    for grt30data in CatGrt30data:
        unit_name = CategoryModel.objects.get(cm_id = grt30data.im_categoryid_id).cm_unitname
        if grt30data.im_assetcode == 'False' or grt30data.im_assetcode == 'None':
            asset_code ='-'
        else:
            asset_code = grt30data.im_assetcode
        ws2.write(catdata_row,catdata_col,grt30data.im_name,border_style2)
        ws2.write(catdata_row,catdata_col+1,unit_name,border_style)
        ws2.write(catdata_row,catdata_col+2,asset_code,border_style)
        ws2.write(catdata_row,catdata_col+3,grt30data.im_lastupdated.strftime("%d-%m-%Y %H:%M"),border_style)
        catdata_row+=1
     
    ############################### CATEGORYWISE REPORT ###########################################
   
    # CatgryNames = CategoryModel.objects.all().values("cm_name","cm_id").order_by('cm_name', 'cm_unitname')
    cat_col=1
    for category in CatgryNames:
        cat_row=4
        # #print(category["cm_name"])
        catname=wb.add_sheet(category["cm_name"])
        catname.show_grid = False
        catname.write(1,1,category['cm_name'],  font_style1)
        catid=category["cm_id"]
        #InwardZonesData
        incount=1
        for zone in InwardReaders:
            zoneid=zone["bg_zoneid_id"]
            if incount==1:
                catname.col(cat_col).width = 11500
                catname.col(cat_col+1).width = 6500
                catname.col(cat_col+2).width = 5000
                catname.col(cat_col+3).width = 5000
                catname.write_merge(3,3,1,2,"Assets Inside the Plant",font_style)
                catname.write(cat_row,cat_col,"Asset Name",font_style)
                catname.write(cat_row,cat_col+1,"Unit Name",font_style)
                catname.write(cat_row,cat_col+2, "Asset Code", font_style)
                catname.write(cat_row,cat_col+3,"Last Read Time",font_style)
                # cat_row+=1  
            itemdata = ItemModel.objects.filter(im_companyid_id=plantid,im_zonecurrentid_id=zoneid,im_categoryid_id=catid).values()
            # #print("InWardZone:",itemdata)
            initemcount=1
            for item in itemdata:
                unit_name = CategoryModel.objects.get(cm_id = item["im_categoryid_id"]).cm_unitname
                catname.write(cat_row+1,cat_col,item["im_name"],border_style2)
                catname.write(cat_row+1,cat_col+1,unit_name ,border_style)
                if item["im_assetcode"] == 'False' or item["im_assetcode"] == 'None':
                    asset_code ='-'
                else:
                    asset_code = item["im_assetcode"]
                catname.write(cat_row+1,cat_col+2,asset_code,border_style)
                catname.write(cat_row+1,cat_col+3,(item["im_lastupdated"]).strftime("%d-%m-%Y %H:%M"),border_style)
                initemcount+=1
                cat_row+=1
            incount+=1
        #OutwardZonesData
        outcount=1
        for zone in OutwardReaders:
            zoneid=zone["bg_zoneid_id"]
            if outcount==1:
                catname.col(cat_col+4).width = 11500
                catname.col(cat_col+5).width = 6500
                catname.col(cat_col+6).width = 5000
                catname.write_merge(cat_row+2,cat_row+2,1,2,"Assets Outside the Plant",font_style)
                catname.write(cat_row+3,cat_col,"Asset Name",font_style)
                catname.write(cat_row+3,cat_col+1,"Unit Name",font_style)
                catname.write(cat_row+3,cat_col+2, "Asset Code", font_style)
                catname.write(cat_row+3,cat_col+3,"Last Read Time",font_style)
                # cat_rrow+=1
            itemdata = ItemModel.objects.filter(im_companyid_id=plantid,im_zonecurrentid_id=zoneid,im_categoryid_id=catid).values()
            # print("OutWardZone",itemdata)
            outitemcount=1
            for item in itemdata:
                unit_name = CategoryModel.objects.get(cm_id = item["im_categoryid_id"]).cm_unitname
                catname.write(cat_row+4, cat_col,item["im_name"],border_style2)
                catname.write(cat_row+4, cat_col+1,unit_name,border_style)
                if item["im_assetcode"] == 'False' or item["im_assetcode"] == 'None':
                    asset_code ='-'
                else:
                    asset_code = item["im_assetcode"]
                catname.write(cat_row+4, cat_col+2,asset_code, border_style)
                catname.write(cat_row+4, cat_col+3,(item["im_lastupdated"]).strftime("%d-%m-%Y %H:%M"),border_style)
                outitemcount+=1
                cat_row+=1
            outcount+=1

    _datetime = datetime.datetime.now()
    datetime_str = _datetime.strftime("%d-%m-%Y-%H-%M-%S")
    savepath = os.path.join(BASE_DIR,'Report','AssetsReport'+datetime_str+'.xls')
    wb.save(savepath)
    return savepath, CatgryNames
    # return HttpResponse ("Report Generated")

def LastTable(request,wfeventcode, CatgryNames):
    request=""
    workflowtab = WorkflowModel.objects.get(wfeventcode=wfeventcode)
    plantid=workflowtab.wfplantname_id
    # plantid = 1
    #Getting Inward Reader Names
    InwardReaders=ReaderModel.objects.filter(Q(bg_inorout="Inward") | Q(bg_inorout="In"),bg_companyid_id=plantid).values('bg_lastupdt','bg_zoneid_id')
    #Getting Outward Reader Names
    OutwardReaders=ReaderModel.objects.filter(bg_inorout="Outward",bg_companyid_id=plantid).values('bg_lastupdt','bg_zoneid_id')
    #Getting Category Names
    # CatgryNames = CategoryModel.objects.all().values("cm_name","cm_id")
    html_data='''<style>
                    table {
                    font-family: arial, sans-serif;
                    border-collapse: collapse;
                    width: 100%;
                    }

                    td, th {
                    border: 1px solid #dddddd;
                    text-align: left;
                    padding: 8px;
                    }

                    tr:nth-child(even) {
                    background-color: #dddddd;
                    }
                </style>'''
    html_data = html_data+'''<table><tr> 
                             <th>Category Name</th> <th>Total Count</th> <th>In Count</th> 
                             <th>Out Count</th> <th>Assets Not returned <1 day</th>
                             <th>Assets Not returned from Last 1 to 3 days</th> 
                             <th>Assets Not returned from Last 4 to 10 days</th> 
                             <th>Assets Not returned from Last 11 to 30 days</th>
                             <th>Assets Not returned >30 days</th></tr>
    '''   
    Totalcount=0; TotIncount=0; TotOutcount=0; Cat_Totbw0to1=0; Cat_Totbw1to3=0; Cat_Totbw4to10=0; Cat_Totbw11to30=0; Cat_Totgte30=0
    for category in CatgryNames:
        catnme=category["cm_name"]
        catid=category["cm_id"]
        #InwardZonesData
        Totalcount,incount,outcount,Totlessthan1,Totbw1to3,Totbw4to10,Totbw11to30,Totgte30,less1data,less3data,btw3to10data,btw10to30data,grtr30data=catwise(plantid,catid,InwardReaders,OutwardReaders)
        
        html_data=html_data+"<tr>"  
        html_data=html_data+"<td>"+str(catnme)+"</td>"
        html_data=html_data+"<td>"+str(Totalcount)+"</td>"
        html_data=html_data+"<td>"+str(incount)+"</td>"
        html_data=html_data+"<td>"+str(outcount)+"</td>"
        html_data=html_data+"<td>"+str(Totlessthan1)+"</td>"
        html_data=html_data+"<td>"+str(Totbw1to3)+"</td>"
        html_data=html_data+"<td>"+str(Totbw4to10)+"</td>"
        html_data=html_data+"<td>"+str(Totbw11to30)+"</td>"
        html_data=html_data+"<td>"+str(Totgte30)+"</td>"
        html_data=html_data+"</tr>"
        Totalcount=incount+outcount
        TotIncount+=incount
        TotOutcount+=outcount
        Cat_Totbw0to1+=Totlessthan1
        Cat_Totbw1to3+=Totbw1to3
        Cat_Totbw4to10+=Totbw4to10
        Cat_Totbw11to30+=Totbw11to30
        Cat_Totgte30+=Totgte30
    html_data=html_data+"<tr>"
    html_data=html_data+"<th>"+"Total"+"</th>"
    html_data=html_data+"<th>"+str(TotIncount + TotOutcount)+"</th>"
    html_data=html_data+"<th>"+str(TotIncount)+"</th>"
    html_data=html_data+"<th>"+str(TotOutcount)+"</th>"
    html_data=html_data+"<th>"+str(Cat_Totbw0to1)+"</th>"
    html_data=html_data+"<th>"+str(Cat_Totbw1to3)+"</th>"
    html_data=html_data+"<th>"+str(Cat_Totbw4to10)+"</th>"
    html_data=html_data+"<th>"+str(Cat_Totbw11to30)+"</th>"
    html_data=html_data+"<th>"+str(Cat_Totgte30)+"</th>"
    html_data=html_data+"</tr>"
    html_data=html_data+"</table>" 
    return (html_data)

def catwise(plantid,catid,InwardReaders,OutwardReaders):

    crntdte = datetime.datetime.now()                      
    strcrntdte=crntdte.strftime("%Y-%m-%d 00:00:01")

    crntdte1 = crntdte-datetime.timedelta(days=1)
    strcrntdte1 =  crntdte1.strftime("%Y-%m-%d 23:59:59")
    
    crntdte3 =  crntdte - datetime.timedelta(days=3)
    strcrntdte3 = crntdte3.strftime("%Y-%m-%d 00:00:01")

    crntdte4 = crntdte - datetime.timedelta(days=4)
    strcrntdte4 =  crntdte4.strftime("%Y-%m-%d 23:59:59")
    
    crntdte10 = crntdte - datetime.timedelta(days=10)
    strcrntdte10 = crntdte10.strftime("%Y-%m-%d 00:00:01")

    crntdte11 = crntdte - datetime.timedelta(days=11)
    strcrntdte11 = crntdte11.strftime("%Y-%m-%d 23:59:59")
    
    crntdte30 = crntdte - datetime.timedelta(days=30)
    strcrntdte30 = crntdte30.strftime("%Y-%m-%d 00:00:01")

    crntdte31 = crntdte - datetime.timedelta(days=31)
    strcrntdte31 = crntdte31.strftime("%Y-%m-%d 23:59:59")

    incount=0
    for zone in InwardReaders:
        zoneid=zone["bg_zoneid_id"]
        initemdata = ItemModel.objects.filter(im_companyid_id=plantid,im_zonecurrentid_id=zoneid,im_categoryid_id=catid).values('im_name','im_lastupdated').count()
        incount+=initemdata

    outcount=0; outless1Tot=0; outbw1to3Tot=0; outbw4to10Tot=0; outbw11to30Tot=0; outgte30Tot=0

    for zone in OutwardReaders:
        zoneid=zone["bg_zoneid_id"]
        outitemdata = ItemModel.objects.filter(im_companyid_id=plantid,im_zonecurrentid_id=zoneid,im_categoryid_id=catid).values('im_name', 'im_lastupdated').count()
        # print(outitemdata)                                                               
        
        less1out_data=ItemModel.objects.filter(im_companyid_id=plantid, im_zonecurrentid_id=zoneid, im_categoryid_id=catid, im_lastupdated__gte =strcrntdte)
        less1outcount=less1out_data.count()

        out1to3_data = ItemModel.objects.filter(im_companyid_id=plantid,im_zonecurrentid_id=zoneid,im_categoryid_id=catid,im_lastupdated__range=[strcrntdte3,strcrntdte1])
        outcount1to3=out1to3_data.count()

        #Count and data between 4 to 10 days
        btw4to10out_data = ItemModel.objects.filter(im_companyid_id=plantid,im_zonecurrentid_id=zoneid,im_categoryid_id=catid,im_lastupdated__range=[strcrntdte10,strcrntdte4])
        outcount4to10=btw4to10out_data.count()
        # print(btw4to10out)

        #Count and data between 10 to 30 days
        btw11to30out_data = ItemModel.objects.filter(im_companyid_id=plantid,im_zonecurrentid_id=zoneid,im_categoryid_id=catid,im_lastupdated__range=[strcrntdte30,strcrntdte11])
        outcount11to30=btw11to30out_data.count()
        # print(btw10to30out)

        #Count and data greater than 30 days
        greater30out_data = ItemModel.objects.filter(im_companyid_id=plantid,im_zonecurrentid_id=zoneid,im_categoryid_id=catid,im_lastupdated__lte=strcrntdte31)
        greater30out=greater30out_data.count()
        # print(greater30out)

        outcount+=outitemdata
        outless1Tot+=less1outcount 
        outbw1to3Tot+=outcount1to3
        outbw4to10Tot+=outcount4to10
        outbw11to30Tot+=outcount11to30
        outgte30Tot+=greater30out

    Totalcount=outcount+incount
    Totalless1 = outless1Tot
    Totbw1to3 = outbw1to3Tot
    Totbw4to10 = outbw4to10Tot
    Totbw11to30 = outbw11to30Tot
    Totoutgreater30 = outgte30Tot

    return  Totalcount,incount,outcount,Totalless1,Totbw1to3,Totbw4to10,Totbw11to30,Totoutgreater30,less1out_data,out1to3_data,btw4to10out_data,btw11to30out_data,greater30out_data
 
@csrf_exempt
def sendmail(request,wfeventcode,html_data):
    workflowtab = WorkflowModel.objects.get(wfeventcode=wfeventcode)
    ccmail = workflowtab.accmail
    tomail = workflowtab.atoemail
    sub = workflowtab.asubject  
    messg = workflowtab.amessage
    message = messg+html_data
    msg = MIMEMultipart('alternative')
    msg['Subject'] = sub
    msg['From'] = "R-Asset Tracking <no-reply@rassetracking.com>"
    msg['To'] = tomail
    text = str(messg)
    html = html_data
    part1 = MIMEText(text, 'plain')
    part2 = MIMEText(html, 'html')
    msg.attach(part1)
    msg.attach(part2)
    part = MIMEBase('application','octet-stream')
    part.set_payload(open(request, "rb").read())
    encoders.encode_base64(part)
    part.add_header('Content-Disposition', 'attachment; filename="AssetReport.xls"')
    msg.attach(part)
    smtpObj = smtplib.SMTP(EMAIL_HOST,EMAIL_PORT)
    smtpObj.ehlo()
    smtpObj.starttls()
    smtpObj.login(EMAIL_HOST_USER, EMAIL_HOST_PASSWORD)
    smtpObj.sendmail(EMAIL_HOST_USER,tomail.split(';'),msg.as_string()) 
    smtpObj.quit()
    return HttpResponse("Mail Sent")

@csrf_exempt
@shared_task
def gensendmail(request):
    if request.method == 'GET':
        wfeventcode='WORKFLOW_1'
        rqst=""
        # #print(wfeventcode)
        # wfeventcode="WORKFLOW_1"
        workflowrow = WorkflowModel.objects.get(wfeventcode=wfeventcode)
        workflow_type = workflowrow.wftype
        remindme = workflowrow.rmeacht
        #print("gensendmail executing")
        if workflow_type == "Last Report":
            filepath, ctnames = LastReport(rqst,wfeventcode)
            html_data = LastTable(rqst,wfeventcode, ctnames)
            sendmail(filepath,wfeventcode,html_data)
            # #print("LastReport",html_data)
        elif workflow_type == "Absence":
            plantid=workflowrow.wfplantname_id
            #Need to chage in future
            # wfeventcode="WORKFLOW_1"
            wfdays = workflowrow.wfdays
            wfmins = workflowrow.wfmins
            wfhrs = workflowrow.wfhrs
            wfseconds = (wfdays*24*3600.00)+(wfhrs*3600.00)+(wfmins*60)
            #print(wfseconds)
            outrow = ReaderModel.objects.filter(bg_inorout="Outward",bg_companyid_id=plantid).values('bg_zoneid_id')
            OutLocations=zonelocation(outrow)
            outzones=[]
            for zoneid in outrow:
                # #print(zoneid)
                outzones.append(zoneid['bg_zoneid_id'])
            dtetime = datetime.datetime.now()
            for outzoneid in outzones:
                TotalItems = ItemModel.objects.filter(im_companyid_id=plantid,im_zonecurrentid_id=outzoneid).values('im_name'
                                                                                        ,'im_lastupdated'
                                                                                        ,'im_id'
                                                                                        ,'im_categoryid_id'
                                                                                        ,'im_zonecurrentid_id'
                                                                                        ,'im_firstupdate'
                                                                                        )
                absence=0                                                                       
                for item in TotalItems:
                    diff_time =(dtetime-(item["im_firstupdate"])).total_seconds()
                    #print(item["im_firstupdate"])
                    # #print(diff_time)
                    # if diff_time>=wfseconds:
                    if diff_time>=wfseconds:
                        absence+=1
            if absence>0:
                filepath = AbsenceReport(request,wfeventcode)
                html_data = AbsenceTable(request,wfeventcode)
                #print("gensendemail",html_data)
                sendmail(filepath,wfeventcode,html_data)
        print("Mail Generated Successfully")
        return HttpResponse("Mail Sent")

  #--------------------------------------------------------------------------------------------------------------------------------------------

def AbsenceReport(request,wfeventcode):
    # if request.method == "GET":
    request=""
    workflowtab = WorkflowModel.objects.get(wfeventcode=wfeventcode)
    plantid=workflowtab.wfplantname_id
    #Need to chage in future
    # workflowtab = WorkflowModel.objects.get(wfeventcode=wfeventcode)
    # plantid=workflowtab.wfplantname_id
    # wfeventcode="WORKFLOW_1"
    wfdays = workflowtab.wfdays
    wfmins = workflowtab.wfmins
    wfhrs = workflowtab.wfhrs
    # wfdays =0
    # wfmins = 5
    # wfhrs = 0
    wfseconds = (wfdays*24*3600.00)+(wfhrs*3600.00)+(wfmins*60.00)
    # #print(wfseconds)
    # plantid=1
    response = HttpResponse(content_type='application/ms-excel')
    response['Content-Disposition'] = 'attachment; filename=AssetTrackingAbsenceReport' + \
                                    str(datetime.datetime.now())+'.xls'
    wb=xlwt.Workbook(encoding='utf-8')
    ws1=wb.add_sheet("Absence Report")
    row_num = 2
    col_num = 2
    col1=ws1.col(col_num)
    col1.width=720*8
    col2=ws1.col(col_num+1)
    col2.width=720*8
    col3=ws1.col(col_num+2)
    col3.width=720*8
    col4=ws1.col(col_num+3)
    col4.width=720*8
    font_style = xlwt.XFStyle()
    font_style.font.bold = True
    pattern = xlwt.Pattern()
    pattern.pattern = xlwt.Pattern.SOLID_PATTERN
    pattern.pattern_fore_colour = xlwt.Style.colour_map['pale_blue']
    font_style.pattern=pattern
    # #print("absence")
    dtetime = datetime.datetime.now()
    ws1.write(row_num,col_num,"Item Name",font_style)
    ws1.write(row_num,col_num+1,"Category Name",font_style)
    ws1.write(row_num,col_num+2,"Last Found Location",font_style)
    ws1.write(row_num,col_num+3,"Last Found Time",font_style)
    outrow = ReaderModel.objects.filter(bg_inorout="Outward",bg_companyid_id=plantid).values('bg_zoneid_id')
    # OutLocations=zonelocation(outrow)
    outzones=[]
    for zoneid in outrow:
        # #print(zoneid)
        outzones.append(zoneid['bg_zoneid_id'])
    itm_col=2
    itm_row=3
    for outzoneid in outzones:
        dtetime = datetime.datetime.now()
        TotalItems = ItemModel.objects.filter(im_companyid_id=plantid,im_zonecurrentid_id=outzoneid).values('im_name'
                                                                            ,'im_lastupdated'
                                                                            ,'im_id'
                                                                            ,'im_categoryid_id'
                                                                            ,'im_firstupdate'
                                                                            ,'im_zonecurrentid_id'
                                                                            )
        # #print(TotalItems)
        for item in TotalItems:
            diff_time =(dtetime-(item["im_firstupdate"])).total_seconds()
            #print(diff_time,wfseconds)
            # if diff_time>=wfseconds:
            if diff_time>=wfseconds:
                # #print(item["im_name"])
                zonerow = ZoneConfiguration.objects.get(pk=item["im_zonecurrentid_id"])
                zone=zonerow.zn_name
                catrow = CategoryModel.objects.get(pk=item["im_categoryid_id"])
                category = catrow.cm_name
                # #print(str(item["im_name"]),category,zone,item["im_firstupdate"])
                ws1.write(itm_row,itm_col,item["im_name"])
                ws1.write(itm_row,itm_col+1,category)
                ws1.write(itm_row,itm_col+2,zone)
                ws1.write(itm_row,itm_col+3,(item["im_firstupdate"]).strftime("%d-%m-%Y %H:%M"))
                itm_row+=1
    #Generating Time to append with the file name        
    _datetime = datetime.datetime.now()
    datetime_str = _datetime.strftime("%d-%m-%Y-%H-%M-%S")
    #Joining the file path with the base directory
    absence_savepath = os.path.join(BASE_DIR,'Report','AssetsReport'+datetime_str+'.xls')
    wb.save(absence_savepath)
    # #print(savepath)
    return absence_savepath

def AbsenceTable(request,wfeventcode):
    request=" "
    workflowtab = WorkflowModel.objects.get(wfeventcode=wfeventcode)
    plantid=workflowtab.wfplantname_id
    #Need to chage in future
    # wfeventcode="WORKFLOW_1"
    wfdays = workflowtab.wfdays
    wfmins = workflowtab.wfmins
    wfhrs = workflowtab.wfhrs
    # plantid=1
    # wfdays =0
    # wfmins = 2
    # wfhrs = 0
    wfseconds = (wfdays*24*3600.00)+(wfhrs*3600.00)+(wfmins*60)
    #print(wfseconds)
    outrow = ReaderModel.objects.filter(bg_inorout="Outward",bg_companyid_id=plantid).values('bg_zoneid_id')
    OutLocations=zonelocation(outrow)
    outzones=[]
    for zoneid in outrow:
        # #print(zoneid)
        outzones.append(zoneid['bg_zoneid_id'])
    # #print(outzones)
    html_data='''<style>
                    table {
                    font-family: arial, sans-serif;
                    border-collapse: collapse;
                    width: 100%;
                    }

                    td, th {
                    border: 1px solid #dddddd;
                    text-align: left;
                    padding: 8px;
                    }

                    tr:nth-child(even) {
                    background-color: #dddddd;
                    }
                </style>'''
    html_data = html_data+"<table><tr> <th>Item Name</th> <th>Category Name</th> <th>Last Found Location</th> <th>Last Found Time</th> </tr>"
    for outzoneid in outzones:
        dtetime = datetime.datetime.now()
        TotalItems = ItemModel.objects.filter(im_companyid_id=plantid,im_zonecurrentid_id=outzoneid).values('im_name'
                                                                            ,'im_lastupdated'
                                                                            ,'im_id'
                                                                            ,'im_categoryid_id'
                                                                            ,'im_firstupdate'
                                                                            ,'im_zonecurrentid_id'
                                                                            )
        # #print(TotalItems)
        for item in TotalItems:
            diff_time =(dtetime-(item["im_firstupdate"])).total_seconds()
            #print(diff_time,wfseconds)
            # if diff_time>=wfseconds:
            if diff_time>=wfseconds:
                # #print(item["im_name"])
                zonerow = ZoneConfiguration.objects.get(pk=item["im_zonecurrentid_id"])
                zone=zonerow.zn_name
                catrow = CategoryModel.objects.get(pk=item["im_categoryid_id"])
                category = catrow.cm_name
                # #print(str(item["im_name"]),category,zone,item["im_firstupdate"])
                html_data=html_data+"<tr>"
                html_data=html_data+"<td>"+str(item["im_name"])+"</td>"
                html_data=html_data+"<td>"+str(category)+"</td>"
                html_data=html_data+"<td>"+str(zone)+"</td>"
                html_data=html_data+"<td>"+str((item["im_firstupdate"]).strftime("%d-%m-%Y %H:%M"))+"</td>"
                html_data=html_data+"</tr>"
    #Generating Time to append with the file name  
    html_data=html_data+"</table>" 
    # #print("absencetable",html_data)     
    return (html_data)
