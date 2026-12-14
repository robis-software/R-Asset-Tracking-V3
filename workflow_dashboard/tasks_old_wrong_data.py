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
    # request=""
    #Need to chage in future
    workflowtab = WorkflowModel.objects.get(wfeventcode=wfeventcode)
    plantid=workflowtab.wfplantname_id
    # plantid=1
    response = HttpResponse(content_type='application/ms-excel')
    response['Content-Disposition'] = 'attachment; filename=AssetTracking' + \
                                    str(datetime.datetime.now())+'.xls'
    wb=xlwt.Workbook(encoding='utf-8')
    ws1=wb.add_sheet("Categorywise Asset Count")
    row_num = 2
    col_num = 2
    font_style = xlwt.XFStyle()
    font_style.font.bold = True
    pattern = xlwt.Pattern()
    pattern.pattern = xlwt.Pattern.SOLID_PATTERN
    pattern.pattern_fore_colour = xlwt.Style.colour_map['pale_blue']
    font_style.pattern=pattern
    #Adding Borders to the Excel
    borders = xlwt.Borders()
    borders.left=2
    borders.right=2
    borders.top=2
    borders.bottom=2
    font_style.borders=borders
    thinborder=xlwt.Borders()
    thinborder.left=1
    thinborder.right=1
    thinborder.top=1
    thinborder.bottom=1
    border_style=xlwt.XFStyle()
    border_style.borders=thinborder
    '''
    #LOGIC TO GET THE INWARD COUNT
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
    
    # #print(InLocations)
    # #print(OutLocations)
    
    #Getting Current Location Name of all the Items (beacon or tag)
    itemrow = ItemModel.objects.filter(im_companyid_id=plantid).values('im_zonecurrentid_id')
    tagcrntzone=[]
    for i in itemrow:
        zonerow = ZoneConfiguration.objects.get(pk=i['im_zonecurrentid_id'])
        # #print(zonerow.zn_name)
        tagcrntzone.append(zonerow.zn_name)
    # #print(tagcrntzone)
    #Getting the IN and OUT count of all the tags
    
    #Gettig INWARD Tags Count
    InCount=0
    for location in InLocations:
        for czone in tagcrntzone:
            if location == czone:
                InCount+=1

    #Getting OUTWARD Tags Count
    OutCount=0
    for location in OutLocations:
        for czone in tagcrntzone:
            if location == czone:
                OutCount+=1

    #Getting Inside Tags Count
    InsideCount=0
    for location in InsideLocations:
        for czone in tagcrntzone:
            if location == czone:
                InsideCount+=1

    InCount=InsideCount+InCount
    # #print(InCount,OutCount)

    #Code to get the LastIn and LastOut Tags InCount
    #Code to get the LastIn count
    inwardupdtrow = ReaderModel.objects.filter(bg_inorout="Inward",bg_companyid_id=plantid).values('bg_lastupdt','bg_zoneid_id').latest('bg_lastupdt')
    # #print(inwardupdtrow)
    yesterday = datetime.datetime.now() - timedelta(days=1)
    # #print(yesterday)
    ystrdaytime = yesterday.strftime("%Y-%m-%d %H:%M")
    # #print(ystrdaytime)
    inwardtime = inwardupdtrow["bg_lastupdt"].strftime("%Y-%m-%d %H:%M")
    inwardzone = inwardupdtrow["bg_zoneid_id"]
    # #print(inwardtime)
    LastInwardName = ItemModel.objects.filter(im_companyid_id=plantid,im_lastupdated__gte=ystrdaytime,im_zonecurrentid_id=inwardzone).values('im_name'
                                                                                                                                            ,'im_conditionid_id'
                                                                                                                                            ,'im_statusid_id'
                                                                                                                                            ,'im_categoryid_id'
                                                                                                                                                ,'im_zonecurrentid_id'
                                                                                                                                                ,'im_lastupdated')
    LastInwardCount = LastInwardName.count()

    #Code to get the LastOut count
    outwardupdtrow = ReaderModel.objects.filter(bg_inorout="Outward",bg_companyid_id=plantid).values('bg_lastupdt','bg_zoneid_id').latest('bg_lastupdt')
    outwardtime = outwardupdtrow["bg_lastupdt"].strftime("%Y-%m-%d %H:%M")
    outwardzone = outwardupdtrow["bg_zoneid_id"]
    # #print(outwardtime,outwardzone)
    LastOutwardName = ItemModel.objects.filter(im_companyid_id=plantid,im_lastupdated__gte=ystrdaytime,im_zonecurrentid_id=outwardzone).values('im_name'
                                                                                                                        ,'im_conditionid_id'
                                                                                                                        ,'im_statusid_id'
                                                                                                                        ,'im_categoryid_id'
                                                                                                                        ,'im_zonecurrentid_id'
                                                                                                                        ,'im_lastupdated')
    LastOutwardCount = LastOutwardName.count()
    # #print(LastInwardCount,LastOutwardCount)
    #Writing Last Day Outward and Inward count in the excel sheet
    ws1.write(row_num,col_num,"S.No.",font_style)
    ws1.write(row_num,col_num+1,"Asset Movement",font_style)
    ws1.write(row_num,col_num+2,"Asset Count",font_style)
    ws1.write(row_num+1,col_num,"1")
    ws1.write(row_num+1,col_num+1,"Inward")
    ws1.write(row_num+1,col_num+2,LastInwardCount)
    ws1.write(row_num+2,col_num,"2")
    ws1.write(row_num+2,col_num+1,"Outward")
    ws1.write(row_num+2,col_num+2,LastOutwardCount)
'''
    #Heading of Categorywise sheet
    ws1.write(row_num,col_num,"Category Name",font_style)    
    ws1.write(row_num,col_num+1,"Total Count",font_style)
    ws1.write(row_num,col_num+2,"In Count",font_style)
    ws1.write(row_num,col_num+3,"Out Count",font_style)
    ws1.write(row_num,col_num+4,"Assets Not Found within Last 0 to 1 days",font_style)
    ws1.write(row_num,col_num+5,"Assets Not Found within Last 1 to 3 days",font_style)
    ws1.write(row_num,col_num+6,"Assets Not Found within Last 4 to 10 days",font_style)
    ws1.write(row_num,col_num+7,"Assets Not Found within Last 11 to 30 days",font_style)
    ws1.write(row_num,col_num+8,"Assets Not Found more than 30 days",font_style)

    #Creating Sheet for Assets Not found within Last 1 to 30 days
    ws2=wb.add_sheet("Assets Not Found")

    InwardReaders=ReaderModel.objects.filter(Q(bg_inorout="Inward") | Q(bg_inorout="In"),bg_companyid_id=plantid).values('bg_lastupdt','bg_zoneid_id')
    # #print(InwardReaders)
    #Getting Outward Reader Names
    OutwardReaders=ReaderModel.objects.filter(bg_inorout="Outward",bg_companyid_id=plantid).values('bg_lastupdt','bg_zoneid_id')
    # #print(OutwardReaders)
    #Getting Category Names
    row_num=row_num+1
    CatgryNames = CategoryModel.objects.all().values("cm_name","cm_id")
    Totincount=0
    Totoutcount=0
    CatTottil1=0
    CatTottil3=0
    CatTottil10=0
    CatTottil30=0
    CatTotgrt30=0
    CatTotless1data=[]
    CatTotless3data=[]
    CatBet3to10data=[]
    CatBet10to30data=[]
    CatGrt30data=[]
    for category in CatgryNames:
        catnme=category["cm_name"]
        catid=category["cm_id"]
        #InwardZonesData
        incount,outcount,Totbw0to1,Totbw1to3,Totbw3to10,Totbw10to30,Totgte30,less1data,less3data,btw3to10data,btw10to30data,grtr30data=catwise(plantid,catid,InwardReaders,OutwardReaders)
        # #print(less3data,btw3to10data,btw10to30data,grtr30data)
        #print(less3data,btw3to10data,btw10to30data,grtr30data)
        # #print(type(less3data))
        CatTotless1data.extend(less1data)
        CatTotless3data.extend(less3data)
        CatBet3to10data.extend(btw3to10data)
        CatBet10to30data.extend(btw10to30data)
        CatGrt30data.extend(grtr30data)
        ws1.write(row_num,col_num,catnme,border_style)
        ws1.write(row_num,col_num+1,(incount+outcount),border_style)
        ws1.write(row_num,col_num+2,incount,border_style)
        ws1.write(row_num,col_num+3,outcount,border_style)
        ws1.write(row_num,col_num+4,Totbw0to1,border_style)
        ws1.write(row_num,col_num+5,Totbw1to3,border_style)
        ws1.write(row_num,col_num+6,Totbw3to10,border_style)
        ws1.write(row_num,col_num+7,Totbw10to30,border_style)
        ws1.write(row_num,col_num+8,Totgte30,border_style)
        Totincount+=incount
        Totoutcount+=outcount
        CatTottil1+=Totbw0to1
        CatTottil3+=Totbw1to3
        CatTottil10+=Totbw3to10
        CatTottil30+=Totbw10to30
        CatTotgrt30+=Totgte30
        row_num+=1
    row_num+=1
    ws1.write(row_num,col_num,"Total",border_style)
    ws1.write(row_num,col_num+1,(Totincount+Totoutcount),border_style)
    ws1.write(row_num,col_num+2,Totincount,border_style)
    ws1.write(row_num,col_num+3,Totoutcount,border_style)
    ws1.write(row_num,col_num+4,CatTottil1,border_style)
    ws1.write(row_num,col_num+5,CatTottil3,border_style)
    ws1.write(row_num,col_num+6,CatTottil10,border_style)
    ws1.write(row_num,col_num+7,CatTottil30,border_style)
    ws1.write(row_num,col_num+8,CatTotgrt30,border_style)

    # #print("Tot till 3",CatTotless3data
    #      ,"Tot btw 3 to 10:",CatBet3to10data
    #      ,"Tot btw 10 to 30:",CatBet10to30data
    #      ,"Tot greater 30:",CatGrt30data)
    catdata_row=2
    catdata_col=2

    #---
    ws2.write(catdata_row,catdata_col,"Assets Not Found Between 0 to 1 days",font_style)
    ws2.write(catdata_row+1,catdata_col,"Item Name",font_style)
    ws2.write(catdata_row+1,catdata_col+1,"Last Updated Date-Time",font_style)
    catdata_row+=2
    for less1data in CatTotless1data:
        # #print(less3data.im_name,less3data.im_lastupdated)
        #print(catdata_row,catdata_col)
        ws2.write(catdata_row,catdata_col,less1data.im_name,border_style)
        ws2.write(catdata_row,catdata_col+1,less1data.im_lastupdated.strftime("%d-%m-%Y %H:%M"),border_style)
        catdata_row+=1
    catdata_row+=2   

    #---
    ws2.write(catdata_row,catdata_col,"Assets Not Found Between 1 to 3 days",font_style)
    ws2.write(catdata_row+1,catdata_col,"Item Name",font_style)
    ws2.write(catdata_row+1,catdata_col+1,"Last Updated Date-Time",font_style)
    catdata_row+=2
    for less3data in CatTotless3data:
        # #print(less3data.im_name,less3data.im_lastupdated)
        #print(catdata_row,catdata_col)
        ws2.write(catdata_row,catdata_col,less3data.im_name,border_style)
        ws2.write(catdata_row,catdata_col+1,less3data.im_lastupdated.strftime("%d-%m-%Y %H:%M"),border_style)
        catdata_row+=1
    catdata_row+=2    
    #Assets Not found between 3 to 10 days
    ws2.write(catdata_row,catdata_col,"Assets Not Found Between 3 to 10 days",font_style)
    ws2.write(catdata_row+1,catdata_col,"Item Name",font_style)
    ws2.write(catdata_row+1,catdata_col+1,"Last Updated Date-Time",font_style)
    catdata_row+=2
    for bet3to10data in CatBet3to10data:
        # #print(bet3to10data.im_name,bet3to10data.im_lastupdated)
        ws2.write(catdata_row,catdata_col,bet3to10data.im_name,border_style)
        ws2.write(catdata_row,catdata_col+1,bet3to10data.im_lastupdated.strftime("%d-%m-%Y %H:%M"),border_style)
        catdata_row+=1
        #print(bet3to10data.im_name,"3to10",catdata_row)
    catdata_row+=2
    #Assets Not found between 10 to 30 days
    ws2.write(catdata_row,catdata_col,"Assets Not Found Between 10 to 30 days",font_style)
    ws2.write(catdata_row+1,catdata_col,"Item Name",font_style)
    ws2.write(catdata_row+1,catdata_col+1,"Last Updated Date-Time",font_style)
    catdata_row+=2
    #print(catdata_row,catdata_col)
    for bet10to30data in CatBet10to30data:
        # #print(bet10to30data.im_name,bet10to30data.im_lastupdated)
        ws2.write(catdata_row,catdata_col,bet10to30data.im_name,border_style)
        ws2.write(catdata_row,catdata_col+1,bet10to30data.im_lastupdated.strftime("%d-%m-%Y %H:%M"),border_style)
        catdata_row+=1
        # #print(bet10to30data.im_name)
    catdata_row+=2
    #Assets Not found greater than 30 days
    ws2.write(catdata_row,catdata_col,"Assets Not Found More than 30 days",font_style)
    ws2.write(catdata_row+1,catdata_col,"Item Name",font_style)
    ws2.write(catdata_row+1,catdata_col+1,"Last Updated Date-Time",font_style)
    # #print(catdata_row,catdata_col)
    catdata_row+=2
    # #print(catdata_row,catdata_col)
    for grt30data in CatGrt30data:
        # #print(grtr30data.im_name,grtr30data.im_lastupdated)
        # #print(catdata_row,catdata_col)
        ws2.write(catdata_row,catdata_col,grt30data.im_name,border_style)
        # #print(catdata_row,catdata_col)
        ws2.write(catdata_row,catdata_col+1,grt30data.im_lastupdated.strftime("%d-%m-%Y %H:%M"),border_style)
        # #print("error")
        catdata_row+=1
   
    CatgryNames = CategoryModel.objects.all().values("cm_name","cm_id")
    cat_col=2
    for category in CatgryNames:
        cat_row=3
        # #print(category["cm_name"])
        catname=wb.add_sheet(category["cm_name"])
        catid=category["cm_id"]
        #InwardZonesData
        incount=1
        for zone in InwardReaders:
            zoneid=zone["bg_zoneid_id"]
            if incount==1:
                catname.write(1,1,"Inward Items",font_style)
                catname.write(cat_row-1,cat_col,"Item Name",font_style)
                catname.write(cat_row-1,cat_col+1,"Last Updated Date-Time",font_style)
                # cat_row+=1  
            itemdata = ItemModel.objects.filter(im_companyid_id=plantid,im_zonecurrentid_id=zoneid,im_categoryid_id=catid).values()
            # #print("InWardZone:",itemdata)
            initemcount=1
            for item in itemdata:
                catname.write(cat_row,cat_col,item["im_name"],border_style)
                catname.write(cat_row,cat_col+1,(item["im_lastupdated"]).strftime("%d-%m-%Y %H:%M"),border_style)
                initemcount+=1
                cat_row+=1
            incount+=1
        #OutwardZonesData
        outcount=1
        for zone in OutwardReaders:
            zoneid=zone["bg_zoneid_id"]
            if outcount==1:
                cat_row+=2
                catname.write(cat_row-1,1,"Outward Items",font_style)
                catname.write(cat_row,cat_col,"Item Name",font_style)
                catname.write(cat_row,cat_col+1,"Last Updated Date-Time",font_style)
                cat_row+=1
            itemdata = ItemModel.objects.filter(im_companyid_id=plantid,im_zonecurrentid_id=zoneid,im_categoryid_id=catid).values()
            # #print("OutWardZone",itemdata)
            outitemcount=1
            for item in itemdata:
                # #print(item["im_name"])
                catname.write(cat_row,cat_col,item["im_name"],border_style)
                catname.write(cat_row,cat_col+1,(item["im_lastupdated"]).strftime("%d-%m-%Y %H:%M"),border_style)
                outitemcount+=1
                cat_row+=1
            outcount+=1
    _datetime = datetime.datetime.now()
    datetime_str = _datetime.strftime("%d-%m-%Y-%H-%M-%S")
    savepath = os.path.join(BASE_DIR,'Report','AssetsReport'+datetime_str+'.xls')
    # #print(savepath)
    # wb.save(response)
    wb.save(savepath)
    # #print(savepath)
    return savepath

@csrf_exempt
def sendmail(request,wfeventcode,html_data):
    # wfeventcode="WORKFLOW_5"
    workflowtab = WorkflowModel.objects.get(wfeventcode=wfeventcode)
    #print(workflowtab)
    #print("This is eventcode")
    #print(wfeventcode)
    ccmail = workflowtab.accmail
    tomail = workflowtab.atoemail
    sub = workflowtab.asubject
    messg = workflowtab.amessage
    #print(messg)
    #print(type(messg))
    # #print("SendEmail",html_data)
    message = messg+html_data
    # subject = sub
    # mailid = [ccmail,tomail]
    # email = EmailMessage(subject,message,EMAIL_HOST_USER,mailid)
    # email.content_subtype='html'
    # part = MIMEBase('application','octet-stream')
    # part.set_payload(open(request, "rb").read())
    # encoders.encode_base64(part)
    # part.add_header('Content-Disposition', 'attachment; filename="AssetReport.xls"')
    # email.attach(part)
    # email.send()
    msg = MIMEMultipart('alternative')
    msg['Subject'] = sub
    msg['From'] = "R-Asset Tracking <no-reply@rassetracking.com>"
    msg['To'] = tomail
    text = str(messg)
    html = html_data
    #print(text)
    part1 = MIMEText(text, 'plain')
    part2 = MIMEText(html, 'html')
    msg.attach(part1)
    msg.attach(part2)
    part = MIMEBase('application','octet-stream')
    part.set_payload(open(request, "rb").read())
    encoders.encode_base64(part)
    part.add_header('Content-Disposition', 'attachment; filename="AssetReport.xls"')
    msg.attach(part)
    # smtpObj = smtplib.SMTP('smtp.int.motherson.com',25)
    # # smtpObj.content_subtype='html'
    
    # smtpObj.sendmail('ntpdpmt1@int.motherson.com',tomail.split(';'),msg.as_string()) 
    # smtpObj.quit()
    smtpObj = smtplib.SMTP(EMAIL_HOST,EMAIL_PORT)
    # smtpObj.content_subtype='html'
    smtpObj.ehlo()
    smtpObj.starttls()
    smtpObj.login(EMAIL_HOST_USER, EMAIL_HOST_PASSWORD)
    smtpObj.sendmail(EMAIL_HOST_USER,tomail.split(';'),msg.as_string()) 
    
    smtpObj.quit()
    return HttpResponse("Mail Sent")


@csrf_exempt
@shared_task
def gensendmail(wfeventcode):
    request=""
    # #print(wfeventcode)
    # wfeventcode="WORKFLOW_1"
    workflowrow = WorkflowModel.objects.get(wfeventcode=wfeventcode)
    workflow_type = workflowrow.wftype
    remindme = workflowrow.rmeacht
    #print("gensendmail executing")
    if workflow_type == "Last Report":
        filepath = LastReport(request,wfeventcode)
        html_data = LastTable(request,wfeventcode)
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
    # return HttpResponse("Mail Sent")
'''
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
    font_style = xlwt.XFStyle()
    font_style.font.bold = True
    pattern = xlwt.Pattern()
    pattern.pattern = xlwt.Pattern.SOLID_PATTERN
    pattern.pattern_fore_colour = xlwt.Style.colour_map['pale_blue']
    font_style.pattern=pattern
    # #print("absence")
    dtetime = datetime.datetime.now()
    TotalItems = ItemModel.objects.filter(im_companyid_id=plantid).values('im_name'
                                                                            ,'im_lastupdated'
                                                                            ,'im_id'
                                                                            ,'im_categoryid_id'
                                                                            ,'im_zonecurrentid_id'
                                                                            )
    # #print(TotalItems)
    ws1.write(row_num,col_num,"Item Name",font_style)
    ws1.write(row_num,col_num+1,"Category Name",font_style)
    ws1.write(row_num,col_num+2,"Last Found Location",font_style)
    ws1.write(row_num,col_num+3,"Last Found Time",font_style)
    itm_col=2
    itm_row=3
    for item in TotalItems:
        diff_time =(dtetime-(item["im_lastupdated"])).total_seconds()
        # #print(diff_time)
        if diff_time>=wfseconds:
            #print(item["im_name"])
            zonerow = ZoneConfiguration.objects.get(pk=item["im_zonecurrentid_id"])
            zone=zonerow.zn_name
            catrow = CategoryModel.objects.get(pk=item["im_categoryid_id"])
            category = catrow.cm_name
            # #print(zone)
            ws1.write(itm_row,itm_col,item["im_name"])
            ws1.write(itm_row,itm_col+1,category)
            ws1.write(itm_row,itm_col+2,zone)
            ws1.write(itm_row,itm_col+3,(item["im_lastupdated"]).strftime("%d-%m-%Y %H:%M"))
            itm_row+=1
    #Generating Time to append with the file name        
    _datetime = datetime.datetime.now()
    datetime_str = _datetime.strftime("%d-%m-%Y-%H-%M-%S")
    #Joining the file path with the base directory
    absence_savepath = os.path.join(BASE_DIR,'Report','AssetsReport'+datetime_str+'.xls')
    wb.save(absence_savepath)
    # #print(savepath)
    return absence_savepath
'''
'''
def AbsenceTable(request,wfeventcode):
    request=""
    workflowtab = WorkflowModel.objects.get(wfeventcode=wfeventcode)
    plantid=workflowtab.wfplantname_id
    #Need to chage in future
    # wfeventcode="WORKFLOW_1"
    wfdays = workflowtab.wfdays
    wfmins = workflowtab.wfmins
    wfhrs = workflowtab.wfhrs
    wfseconds = (wfdays*24*3600.00)+(wfhrs*3600.00)+(wfmins*60)
    #print(wfseconds)
    # plantid=1
    # #print("absence")
    dtetime = datetime.datetime.now()
    TotalItems = ItemModel.objects.filter(im_companyid_id=plantid).values('im_name'
                                                                            ,'im_lastupdated'
                                                                            ,'im_id'
                                                                            ,'im_categoryid_id'
                                                                            ,'im_zonecurrentid_id'
                                                                            )
    # #print(TotalItems)
    html_data='''    '''<style>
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
                </style>'''  '''
    html_data = html_data+"<table><tr> <th>Item Name</th> <th>Category Name</th> <th>Last Found Location</th> <th>Last Found Time</th> </tr>"
    for item in TotalItems:
        diff_time =(dtetime-(item["im_lastupdated"])).total_seconds()
        # #print(diff_time)
        # if diff_time>=wfseconds:
        if diff_time>=wfseconds:
            #print(item["im_name"])
            zonerow = ZoneConfiguration.objects.get(pk=item["im_zonecurrentid_id"])
            zone=zonerow.zn_name
            catrow = CategoryModel.objects.get(pk=item["im_categoryid_id"])
            category = catrow.cm_name
            # #print(zone)
            html_data=html_data+"<tr>"
            html_data=html_data+"<td>"+str(item["im_name"])+"</td>"
            html_data=html_data+"<td>"+str(category)+"</td>"
            html_data=html_data+"<td>"+str(zone)+"</td>"
            html_data=html_data+"<td>"+str((item["im_lastupdated"]).strftime("%d-%m-%Y %H:%M"))+"</td>"
            html_data=html_data+"</tr>"
    #Generating Time to append with the file name  
    html_data=html_data+"</table>" 
    #print("absencetable",html_data)     
    return html_data

'''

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

def LastTable(request,wfeventcode):
    request=""
    workflowtab = WorkflowModel.objects.get(wfeventcode=wfeventcode)
    plantid=workflowtab.wfplantname_id
    # plantid = 1
    #Getting Inward Reader Names
    InwardReaders=ReaderModel.objects.filter(Q(bg_inorout="Inward") | Q(bg_inorout="In"),bg_companyid_id=plantid).values('bg_lastupdt','bg_zoneid_id')
    # #print(InwardReaders)
    #Getting Outward Reader Names
    OutwardReaders=ReaderModel.objects.filter(bg_inorout="Outward",bg_companyid_id=plantid).values('bg_lastupdt','bg_zoneid_id')
    # #print(OutwardReaders)
    #Getting Category Names
    CatgryNames = CategoryModel.objects.all().values("cm_name","cm_id")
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
    TotCount = 0
    TotIncount=0
    TotOutcount=0
    Cat_Totbw0to1=0
    Cat_Totbw1to3=0
    Cat_Totbw3to10=0
    Cat_Totbw10to30=0
    Cat_Totgte30=0
    for category in CatgryNames:
        catnme=category["cm_name"]
        catid=category["cm_id"]
        #InwardZonesData
        # incount,outcount,Totbw1to3,Totbw3to10,Totbw10to30,Totgte30,less3data,btw3to10data,btw10to30data,grtr30data=catwise(plantid,catid,InwardReaders,OutwardReaders)
        incount,outcount,Totbw0to1,Totbw1to3,Totbw3to10,Totbw10to30,Totgte30,less1data,less3data,btw3to10data,btw10to30data,grtr30data=catwise(plantid,catid,InwardReaders,OutwardReaders)
        # #print(outcount)
        #print(catnme,incount,outcount,Totbw1to3,Totbw3to10,Totbw10to30)
        html_data=html_data+"<tr>"
        html_data=html_data+"<td>"+str(catnme)+"</td>"
        html_data=html_data+"<td>"+str(incount+outcount)+"</td>"
        html_data=html_data+"<td>"+str(incount)+"</td>"
        html_data=html_data+"<td>"+str(outcount)+"</td>"
        html_data=html_data+"<td>"+str(Totbw0to1)+"</td>"
        html_data=html_data+"<td>"+str(Totbw1to3)+"</td>"
        html_data=html_data+"<td>"+str(Totbw3to10)+"</td>"
        html_data=html_data+"<td>"+str(Totbw10to30)+"</td>"
        html_data=html_data+"<td>"+str(Totgte30)+"</td>"
        html_data=html_data+"</tr>"
        TotIncount+=incount
        TotOutcount+=outcount
        Cat_Totbw0to1+=Totbw0to1
        Cat_Totbw1to3+=Totbw1to3
        Cat_Totbw3to10+=Totbw3to10
        Cat_Totbw10to30+=Totbw10to30
        Cat_Totgte30+=Totgte30
    html_data=html_data+"<tr>"
    html_data=html_data+"<th>"+"Total"+"</th>"
    html_data=html_data+"<th>"+str(TotIncount+TotOutcount)+"</th>"
    html_data=html_data+"<th>"+str(TotIncount)+"</th>"
    html_data=html_data+"<th>"+str(TotOutcount)+"</th>"    
    html_data=html_data+"<th>"+str(Cat_Totbw0to1)+"</th>"
    html_data=html_data+"<th>"+str(Cat_Totbw1to3)+"</th>"
    html_data=html_data+"<th>"+str(Cat_Totbw3to10)+"</th>"
    html_data=html_data+"<th>"+str(Cat_Totbw10to30)+"</th>"
    html_data=html_data+"<th>"+str(Cat_Totgte30)+"</th>"
    html_data=html_data+"</tr>"
    html_data=html_data+"</table>" 
    return (html_data)


def catwise(plantid,catid,InwardReaders,OutwardReaders):
    #Current Date
    crntdte = datetime.datetime.now()
    # strcrnt = crntdte.strftime("%Y-%m-%d %H:%M")
    strcrnt = crntdte.strftime("%Y-%m-%d")
    #print(strcrnt)

    #Sub date 1 from current date
    crntto1 = crntdte-datetime.timedelta(days=1)
    strcrntto1 = crntto1.strftime("%Y-%m-%d")

    #Sub date 2 from current date
    crntto2 = crntdte-datetime.timedelta(days=2)
    strcrntto2 = crntto2.strftime("%Y-%m-%d")
    #Date 3 from current
    crntto3 = crntdte-datetime.timedelta(days=3)
    strcrntto3 = crntto3.strftime("%Y-%m-%d")
    str3yr = crntto3.strftime("%Y")
    str3mnth = crntto3.strftime("%m")
    str3date = crntto3.strftime("%d")
    #print(strcrntto3)
    #Sub date 4 from current date
    crntto4 = crntdte-datetime.timedelta(days=4)
    strcrntto4 = crntto4.strftime("%Y-%m-%d")
    #Date 10 from current
    crntto10 = crntdte-datetime.timedelta(days=10)
    strcrntto10 = crntto10.strftime("%Y-%m-%d")
    #print(strcrntto10)
    #Date 30 from Current
    crntto30 = crntdte-datetime.timedelta(days=30)
    strcrntto30 = crntto30.strftime("%Y-%m-%d")
    #print(strcrntto30)
    #Hence Absence is only for Outward Trolley's commenting InWard Reader
    
    incount=0
    for zone in InwardReaders:
        zoneid=zone["bg_zoneid_id"]
        initemdata = ItemModel.objects.filter(im_companyid_id=plantid,im_zonecurrentid_id=zoneid,im_categoryid_id=catid).values('im_name','im_lastupdated').count()
        # indata = ItemModel.objects.filter(im_companyid_id=plantid,im_zonecurrentid_id=zoneid,im_categoryid_id=catid).values('im_name','im_lastupdated')
        # #print(indata)
        # less3incount = ItemModel.objects.filter(im_companyid_id=plantid,im_zonecurrentid_id=zoneid,im_categoryid_id=catid,im_lastupdated__range=[strcrntto3,strcrntto3]).count()
        # btw3to10in = ItemModel.objects.filter(im_companyid_id=plantid,im_zonecurrentid_id=zoneid,im_categoryid_id=catid,im_lastupdated__range=[strcrntto10,strcrntto3]).count()
        # btw10to30in = ItemModel.objects.filter(im_companyid_id=plantid,im_zonecurrentid_id=zoneid,im_categoryid_id=catid,im_lastupdated__range=[strcrntto30,strcrntto10]).count()
        incount+=initemdata
        # inbw1to3Tot+=less3incount
        # inbw3to10Tot+=btw3to10in
        # inbw10to30Tot+=btw10to30in
    # #print(incount,inbw1to3Tot,inbw3to10Tot,inbw10to30Tot)
    #OutwardZonesData
    # #print(incount)
    outcount=0
    outbw0to1Tot=0
    outbw1to3Tot=0
    outbw3to10Tot=0
    outbw10to30Tot=0
    outgte30Tot=0
    for zone in OutwardReaders:
        zoneid=zone["bg_zoneid_id"]
        outitemdata = ItemModel.objects.filter(im_companyid_id=plantid,im_zonecurrentid_id=zoneid,im_categoryid_id=catid).values('im_name','im_lastupdated').count()
        # less3outcount = ItemModel.objects.filter(im_companyid_id=plantid,im_zonecurrentid_id=zoneid,im_categoryid_id=catid
        #                                                                             ,im_lastupdated__year=str3yr
        #                                                                             ,im_lastupdated__month=str3mnth
        #                                                                             ,im_lastupdated__day=str3date).count()
        
        #Getting count and data of less than 3 days
        less1out = ItemModel.objects.filter(im_companyid_id=plantid,im_zonecurrentid_id=zoneid,im_categoryid_id=catid
                                                                                    ,im_lastupdated__range=[strcrntto1,strcrnt])
        less1outcount=less1out.count()
        
        #Getting count and data of less than 3 days
        less3out = ItemModel.objects.filter(im_companyid_id=plantid,im_zonecurrentid_id=zoneid,im_categoryid_id=catid
                                                                                    ,im_lastupdated__range=[strcrntto3,strcrntto1])
        less3outcount=less3out.count()
        #print(less3outcount)
        #Count and data between 3 to 10 days
        btw3to10out_data = ItemModel.objects.filter(im_companyid_id=plantid,im_zonecurrentid_id=zoneid,im_categoryid_id=catid,im_lastupdated__range=[strcrntto10,strcrntto3])
        btw3to10out=btw3to10out_data.count()
        #Count and data between 10 to 30 days
        btw10to30out_data = ItemModel.objects.filter(im_companyid_id=plantid,im_zonecurrentid_id=zoneid,im_categoryid_id=catid,im_lastupdated__range=[strcrntto30,strcrntto10])
        btw10to30out=btw10to30out_data.count()
        #Count and data greater than 30 days
        greater30out_data = ItemModel.objects.filter(im_companyid_id=plantid,im_zonecurrentid_id=zoneid,im_categoryid_id=catid,im_lastupdated__lte=strcrntto30)
        greater30out=greater30out_data.count()
        outcount+=outitemdata
        outbw0to1Tot+=less1outcount
        outbw1to3Tot+=less3outcount
        outbw3to10Tot+=btw3to10out
        outbw10to30Tot+=btw10to30out
        outgte30Tot+=greater30out

    Totbw0to1 = outbw0to1Tot
    Totbw1to3 = outbw1to3Tot
    Totbw3to10 = outbw3to10Tot
    Totbw10to30 = outbw10to30Tot
    Totout30 = outgte30Tot
    return incount,outcount,Totbw0to1,Totbw1to3,Totbw3to10,Totbw10to30,Totout30,less1out,less3out,btw3to10out_data,btw10to30out_data,greater30out_data