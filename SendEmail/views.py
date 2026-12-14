from django.shortcuts import render
from django.http.response import JsonResponse
import xlwt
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
from plant_management.models import PlantManagement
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

# Create your views here.

#Excel Gernation Function
def LastReport():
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
    
    #Heading of Categorywise sheet
    ws1.write(row_num,col_num,"Category Name",font_style)    
    ws1.write(row_num,col_num+1,"Total Count",font_style)
    ws1.write(row_num,col_num+2,"In Count",font_style)
    ws1.write(row_num,col_num+3,"Out Count",font_style)
    ws1.write(row_num,col_num+4,"Assets Not Found within Last 1 to 3 days",font_style)
    ws1.write(row_num,col_num+5,"Assets Not Found within Last 4 to 10 days",font_style)
    ws1.write(row_num,col_num+6,"Assets Not Found within Last 11 to 30 days",font_style)
    ws1.write(row_num,col_num+7,"Assets Not Found more than 30 days",font_style)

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
    Totalcount=0
    Totincount=0
    Totoutcount=0
    CatTottil3=0
    CatTottil10=0
    CatTottil30=0
    CatTotgrt30=0
    CatTotless3data=[]
    CatBet3to10data=[]
    CatBet10to30data=[]
    CatGrt30data=[]
    for category in CatgryNames:
        catnme=category["cm_name"]
        catid=category["cm_id"]
        #InwardZonesData
        incount,outcount,Totbw1to3,Totbw3to10,Totbw10to30,Totgte30,less3data,btw3to10data,btw10to30data,grtr30data=catwise(plantid,catid,InwardReaders,OutwardReaders)
        # #print(less3data,btw3to10data,btw10to30data,grtr30data)
        #print(less3data,btw3to10data,btw10to30data,grtr30data)
        # #print(type(less3data))
        CatTotless3data.extend(less3data)
        CatBet3to10data.extend(btw3to10data)
        CatBet10to30data.extend(btw10to30data)
        CatGrt30data.extend(grtr30data)
        ws1.write(row_num,col_num,catnme,border_style)
        ws1.write(row_num,col_num+1,(incount+outcount),border_style)
        ws1.write(row_num,col_num+2,incount,border_style)
        ws1.write(row_num,col_num+3,outcount,border_style)
        ws1.write(row_num,col_num+4,Totbw1to3,border_style)
        ws1.write(row_num,col_num+5,Totbw3to10,border_style)
        ws1.write(row_num,col_num+6,Totbw10to30,border_style)
        ws1.write(row_num,col_num+7,Totgte30,border_style)
        Totincount+=incount
        Totoutcount+=outcount
        CatTottil3+=Totbw1to3
        CatTottil10+=Totbw3to10
        CatTottil30+=Totbw10to30
        CatTotgrt30+=Totgte30
        row_num+=1
        Totalcount += Totincount + Totoutcount
    row_num+=1
    ws1.write(row_num,col_num,"Total",border_style)
    ws1.write(row_num,col_num+1,Totalcount,border_style)
    ws1.write(row_num,col_num+2,Totincount,border_style)
    ws1.write(row_num,col_num+3,Totoutcount,border_style)
    ws1.write(row_num,col_num+4,CatTottil3,border_style)
    ws1.write(row_num,col_num+5,CatTottil10,border_style)
    ws1.write(row_num,col_num+6,CatTottil30,border_style)
    ws1.write(row_num,col_num+7,CatTotgrt30,border_style)

    # #print("Tot till 3",CatTotless3data
    #      ,"Tot btw 3 to 10:",CatBet3to10data
    #      ,"Tot btw 10 to 30:",CatBet10to30data
    #      ,"Tot greater 30:",CatGrt30data)
    catdata_row=2
    catdata_col=2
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


#Table
def LastTable(request):
    request=""
    # workflowtab = WorkflowModel.objects.get(wfeventcode=wfeventcode)
    # plantid=workflowtab.wfplantname_id
    # plantid = 2
    #Getting Inward Reader Names
    InwardReaders=ReaderModel.objects.filter(Q(bg_inorout="Inward") | Q(bg_inorout="In")).values('bg_lastupdt','bg_zoneid_id')
    InwardReaders_Id=ReaderModel.objects.filter(Q(bg_inorout="Inward") | Q(bg_inorout="In")).values('bg_zoneid_id').distinct()
    print(InwardReaders)
    #Getting Outward Reader Names
    OutwardReaders=ReaderModel.objects.filter(bg_inorout="Outward").values('bg_lastupdt','bg_zoneid_id')
    OutwardReaders_Id=ReaderModel.objects.filter(bg_inorout="Outward").values('bg_zoneid_id').distinct()
    # print(OutwardReaders)
    #Getting Category Names
    CatgryNames = CategoryModel.objects.values("cm_name","cm_id")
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
                             <th>Category Name</th> <th>In Count</th> 
                             <th>Out Count</th> <th>Assets Not Found within Last 1 to 3 days</th> 
                             <th>Assets Not Found within Last 3 to 10 days</th> 
                             <th>Assets Not Found within Last 10 to 30 days</th>
                             <th>Assets Not Found more than 30 days</th></tr>
                             '''
    #In and Out count 
    

    TotIncount=0
    TotOutcount=0
    Cat_Totbw1to3=0
    Cat_Totbw3to10=0
    Cat_Totbw10to30=0
    Cat_Totgte30=0
    for category in CatgryNames:
        catnme=category["cm_name"]
        catid=category["cm_id"]
        #InwardZonesData
        incount,outcount,Totbw1to3,Totbw3to10,Totbw10to30,Totgte30,less3data,btw3to10data,btw10to30data,grtr30data=catwise(catid,InwardReaders_Id,OutwardReaders_Id)
        
        # print(outcount)
        print(catnme,incount,outcount,Totbw1to3,Totbw3to10,Totbw10to30)
        html_data=html_data+"<tr>"
        html_data=html_data+"<td>"+str(catnme)+"</td>"
        html_data=html_data+"<td>"+str(incount)+"</td>"
        html_data=html_data+"<td>"+str(outcount)+"</td>"
        html_data=html_data+"<td>"+str(Totbw1to3)+"</td>"
        html_data=html_data+"<td>"+str(Totbw3to10)+"</td>"
        html_data=html_data+"<td>"+str(Totbw10to30)+"</td>"
        html_data=html_data+"<td>"+str(Totgte30)+"</td>"
        html_data=html_data+"</tr>"
        TotIncount+=incount
        TotOutcount+=outcount
        Cat_Totbw1to3+=Totbw1to3
        Cat_Totbw3to10+=Totbw3to10
        Cat_Totbw10to30+=Totbw10to30
        Cat_Totgte30+=Totgte30
    html_data=html_data+"<tr>"
    html_data=html_data+"<th>"+"Total"+"</th>"
    html_data=html_data+"<th>"+str(TotIncount)+"</th>"
    html_data=html_data+"<th>"+str(TotOutcount)+"</th>"
    html_data=html_data+"<th>"+str(Cat_Totbw1to3)+"</th>"
    html_data=html_data+"<th>"+str(Cat_Totbw3to10)+"</th>"
    html_data=html_data+"<th>"+str(Cat_Totbw10to30)+"</th>"
    html_data=html_data+"<th>"+str(Cat_Totgte30)+"</th>"
    html_data=html_data+"</tr>"
    html_data=html_data+"</table>" 
    return (html_data)


#Send Email
def sendmail(request,html_data, maildatas):
    # wfeventcode="WORKFLOW_5"
    print(maildatas)
    ccmail = maildatas['i_cc_mail']
    tomail =  maildatas['i_to_mail']
    sub = maildatas['i_subject']
    messg = maildatas['i_message']
    message = messg+html_data
    msg = MIMEMultipart('alternative')
    msg['Subject'] = sub
    msg['From'] = "R-Asset Tracking <no-reply@rassetracking.com>"
    msg['To'] = tomail
    text = str(messg)
    html = html_data
    print(text)
    part1 = MIMEText(text, 'plain')
    part2 = MIMEText(html, 'html')
    msg.attach(part1)
    msg.attach(part2)
    part = MIMEBase('application','octet-stream')
    print(request)
    part.set_payload(open(request, "rb").read())
    encoders.encode_base64(part)
    part.add_header('Content-Disposition', 'attachment; filename="AssetReport.xls"')
    msg.attach(part)
    smtpObj = smtplib.SMTP(EMAIL_HOST,EMAIL_PORT)
    # smtpObj.content_subtype='html'
    smtpObj.ehlo()
    smtpObj.starttls()
    smtpObj.login(EMAIL_HOST_USER, EMAIL_HOST_PASSWORD)
    smtpObj.sendmail(EMAIL_HOST_USER,tomail.split(';'),msg.as_string()) 
    
    smtpObj.quit()
    print('Mail Send Successfully to ', tomail)
    return HttpResponse("Mail Sent")

def catwise(catid,InwardReaders,OutwardReaders):
    #Current Date
    crntdte = datetime.datetime.now()
    # strcrnt = crntdte.strftime("%Y-%m-%d %H:%M")
    strcrnt = crntdte.strftime("%Y-%m-%d")
    print(strcrnt)
    #Sub date 2 from current date
    crntto2 = crntdte-datetime.timedelta(days=2)
    strcrntto2 = crntto2.strftime("%Y-%m-%d")
    #Date 3 from current
    crntto3 = crntdte-datetime.timedelta(days=3)
    strcrntto3 = crntto3.strftime("%Y-%m-%d")
    str3yr = crntto3.strftime("%Y")
    str3mnth = crntto3.strftime("%m")
    str3date = crntto3.strftime("%d")
    print(strcrntto3)
    #Sub date 4 from current date
    crntto4 = crntdte-datetime.timedelta(days=4)
    strcrntto4 = crntto4.strftime("%Y-%m-%d")
    #Date 10 from current
    crntto10 = crntdte-datetime.timedelta(days=10)
    strcrntto10 = crntto10.strftime("%Y-%m-%d")
    print(strcrntto10)
    #Date 30 from Current
    crntto30 = crntdte-datetime.timedelta(days=30)
    strcrntto30 = crntto30.strftime("%Y-%m-%d")
    print(strcrntto30)
    #Hence Absence is only for Outward Trolley's commenting InWard Reader
    
    incount=0
    for zone in InwardReaders:
        zoneid=zone["bg_zoneid_id"]
        initemdata = ItemModel.objects.filter(im_zonecurrentid_id=zoneid,im_categoryid_id=catid).values('im_name','im_lastupdated').count()
        # indata = ItemModel.objects.filter(im_companyid=plantid,im_zonecurrentid_id=zoneid,im_categoryid_id=catid).values('im_name','im_lastupdated')
        # print(indata)
        # less3incount = ItemModel.objects.filter(im_companyid=plantid,im_zonecurrentid_id=zoneid,im_categoryid_id=catid,im_lastupdated__range=[strcrntto3,strcrntto3]).count()
        # btw3to10in = ItemModel.objects.filter(im_companyid=plantid,im_zonecurrentid_id=zoneid,im_categoryid_id=catid,im_lastupdated__range=[strcrntto10,strcrntto3]).count()
        # btw10to30in = ItemModel.objects.filter(im_companyid=plantid,im_zonecurrentid_id=zoneid,im_categoryid_id=catid,im_lastupdated__range=[strcrntto30,strcrntto10]).count()
        incount+=initemdata
        # inbw1to3Tot+=less3incount
        # inbw3to10Tot+=btw3to10in
        # inbw10to30Tot+=btw10to30in
    # print(incount,inbw1to3Tot,inbw3to10Tot,inbw10to30Tot)
    #OutwardZonesData
    # print(incount)
    outcount=0
    outbw1to3Tot=0
    outbw3to10Tot=0
    outbw10to30Tot=0
    outgte30Tot=0
    for zone in OutwardReaders:
        zoneid=zone["bg_zoneid_id"]
        outitemdata = ItemModel.objects.filter(im_zonecurrentid_id=zoneid,im_categoryid_id=catid).values('im_name','im_lastupdated').count()
        # less3outcount = ItemModel.objects.filter(im_companyid=plantid,im_zonecurrentid_id=zoneid,im_categoryid_id=catid
        #                                                                             ,im_lastupdated__year=str3yr
        #                                                                             ,im_lastupdated__month=str3mnth
        #                                                                             ,im_lastupdated__day=str3date).count()
        #Getting count and data of less than 3 days
        less3out = ItemModel.objects.filter(im_zonecurrentid_id=zoneid,im_categoryid_id=catid
                                                                                    ,im_lastupdated__range=[strcrntto3,strcrnt])
        less3outcount=less3out.count()
        print(less3outcount)
        #Count and data between 3 to 10 days
        btw3to10out_data = ItemModel.objects.filter(im_zonecurrentid_id=zoneid,im_categoryid_id=catid,im_lastupdated__range=[strcrntto10,strcrntto3])
        btw3to10out=btw3to10out_data.count()
        #Count and data between 10 to 30 days
        btw10to30out_data = ItemModel.objects.filter(im_zonecurrentid_id=zoneid,im_categoryid_id=catid,im_lastupdated__range=[strcrntto30,strcrntto10])
        btw10to30out=btw10to30out_data.count()
        #Count and data greater than 30 days
        greater30out_data = ItemModel.objects.filter(im_zonecurrentid_id=zoneid,im_categoryid_id=catid,im_lastupdated__lte=strcrntto30)
        greater30out=greater30out_data.count()
        outcount+=outitemdata
        outbw1to3Tot+=less3outcount
        outbw3to10Tot+=btw3to10out
        outbw10to30Tot+=btw10to30out
        outgte30Tot+=greater30out
    Totbw1to3 = outbw1to3Tot
    Totbw3to10 = outbw3to10Tot
    Totbw10to30 = outbw10to30Tot
    Totout30 = outgte30Tot
    return incount,outcount,Totbw1to3,Totbw3to10,Totbw10to30,Totout30,less3out,btw3to10out_data,btw10to30out_data,greater30out_data

    
#Incoming Request
@csrf_exempt
def getDataforEmail(request):
    if request.method == 'POST':        
        # plntname = request.GET["plantname"]
        #Plant Name and Asset Count in Plant
        # plantrow = PlantManagement.objects.get(pmcompanyname=plntname)
        # plantid=plantrow.pmid
        # plantid = 1
        filepath = LastReport()
        html_data = LastTable(request)
        sendmail(filepath,html_data, json.loads(request.body))
        return JsonResponse('Hello user!', safe=False)

