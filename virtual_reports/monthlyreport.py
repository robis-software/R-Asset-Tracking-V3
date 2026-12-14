from django.shortcuts import render
from django.http.response import JsonResponse, HttpResponse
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
import pandas as pd
import xlwt
import os
from AssetTracking.settings import BASE_DIR
import calendar
##############  EMAIL CONFIGURATION #####################################
from workflow_dashboard.models import WorkflowModel
from AssetTracking.settings import BASE_DIR,EMAIL_HOST_USER,EMAIL_HOST,EMAIL_PORT,EMAIL_HOST_PASSWORD
import smtplib
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from email.mime.base import MIMEBase
from email import encoders
from django.db.models import Q, Count

@csrf_exempt
def monthly_reportexcel(request):
    # if request.method =="POST":
        current_month = (datetime.datetime.today()).date().month
        current_year  = (datetime.datetime.today()).date().year
        previous_month = current_month - 1
        next_monthyear = current_year
        if previous_month == 0:
            previous_month = 12
            current_year -= 1
        start_date = datetime.datetime(current_year, previous_month, 1).date()
        nextmonth_stdate = datetime.datetime(next_monthyear, current_month, 1).date()
        end_date = nextmonth_stdate - datetime.timedelta(days = 1)
        # print(start_date, end_date)
        daterange = pd.date_range(start = start_date, end = end_date)
        column_length = len(daterange)
        work_book = xlwt.Workbook(encoding='utf-8')
        xlwt.add_palette_colour("custom_colour", 0x11)
        work_book.set_colour_RGB(0x11, 255, 204, 153)
        Site_Name = SiteConfiguration.objects.values('sc_name').last()['sc_name']
        AreaCONFIG = AreaConfiguration.objects.values('ar_city').last()['ar_city']
        # Styles
        Heading_style1 = xlwt.XFStyle()
        Heading_style2 = xlwt.XFStyle()
        Heading_style4 = xlwt.XFStyle()
        Heading_style5 = xlwt.XFStyle()
        cell_style1    = xlwt.XFStyle()
        cell_style2    = xlwt.XFStyle()
        cell_style3    = xlwt.XFStyle()
        # In the below style is used for rotating the text in 90 degree angle
        Heading_style3 = xlwt.easyxf('font: bold 1, colour_index black; align: rotation 90; pattern: pattern solid, fore_colour custom_colour; align: wrap on, vert center, horiz center; border : bottom thin,right thin,top thin,left thin;')
        # Alignment
        # Center Alignment
        alignment1 = xlwt.Alignment()
        alignment1.horz = xlwt.Alignment.HORZ_CENTER
        alignment1.vert = xlwt.Alignment.VERT_CENTER
        alignment1.wrap = 1
        Heading_style1.alignment = alignment1
        Heading_style2.alignment = alignment1
        Heading_style4.alignment = alignment1
        cell_style1.alignment    = alignment1
        cell_style3.alignment    = alignment1
        Heading_style5.alignment = alignment1
        # Left Alignment 
        alignment2 = xlwt.Alignment()
        alignment2.horz = xlwt.Alignment.HORZ_LEFT
        alignment2.vert = xlwt.Alignment.VERT_CENTER
        alignment2.wrap = 1
        cell_style2.alignment = alignment2
        # Pattern
        # Pattern1
        pattern1 = xlwt.Pattern()
        pattern1.pattern = xlwt.Pattern.SOLID_PATTERN
        pattern1.pattern_fore_colour = xlwt.Style.colour_map['red']
        Heading_style2.font.bold = True
        Heading_style2.pattern = pattern1
        # Pattern2
        pattern2 = xlwt.Pattern()
        pattern2.pattern = xlwt.Pattern.SOLID_PATTERN
        pattern2.pattern_fore_colour = xlwt.Style.colour_map['pale_blue']
        Heading_style1.pattern = pattern2
        # Pattern3
        pattern3 = xlwt.Pattern()
        pattern3.pattern = xlwt.Pattern.SOLID_PATTERN
        pattern3.pattern_fore_colour = xlwt.Style.colour_map['tan']
        Heading_style4.pattern = pattern3
        # Pattern4
        pattern4 = xlwt.Pattern()
        pattern4.pattern = xlwt.Pattern.SOLID_PATTERN
        pattern4.pattern_fore_colour = xlwt.Style.colour_map['gray25']
        cell_style3.pattern = pattern4
        # Pattern5
        pattern5 = xlwt.Pattern()
        pattern5.pattern = xlwt.Pattern.SOLID_PATTERN
        pattern5.pattern_fore_colour = xlwt.Style.colour_map['pale_blue']
        Heading_style5.pattern = pattern5
        # Border
        borders = xlwt.Borders()
        borders.left=1
        borders.right=1
        borders.top=1
        borders.bottom=1
        Heading_style1.borders = borders
        Heading_style2.borders = borders
        Heading_style4.borders = borders
        cell_style1.borders    = borders
        cell_style2.borders    = borders
        cell_style3.borders    = borders
        Heading_style5.borders = borders
        # Font
        # Font 1
        font1 = xlwt.Font()
        font1.colour_index=xlwt.Style.colour_map['red']
        font1.name = 'Arial'
        font1.bold = True
        font1.height = 250
        Heading_style1.font = font1
        # Font 2
        font2 = xlwt.Font()
        font2.colour_index=xlwt.Style.colour_map['white']
        font2.name = 'Arial'
        font2.bold = True
        font2.height = 180
        Heading_style2.font = font2
        # Font 3
        font3 = xlwt.Font()
        font3.colour_index=xlwt.Style.colour_map['black']
        font3.name = 'Arial'
        font3.bold = True
        font3.height = 180
        Heading_style4.font = font3
        cell_style3.font    = font3
        Heading_style5.font = font3
        # Font 4 (cells font)
        font4 = xlwt.Font()
        font4.colour_index=xlwt.Style.colour_map['black']
        font4.name = 'Arial'
        font4.bold = False
        font4.height = 180
        cell_style1.font = font4
        cell_style2.font = font4
        # print(ZoneConfiguration.objects.filter(Q(zn_definition = 'In')|Q(zn_definition = 'Outward')).values('zn_name'))
        # Overall Dispatch Summmary Report 
        zonename_list1 = [z['zn_name'] for z in ZoneConfiguration.objects.filter(Q(zn_definition = 'Inward')).values('zn_name')]
        zonename_list2 = [z['zn_name'] for z in ZoneConfiguration.objects.filter(Q(zn_definition = 'Outward')).values('zn_name')]
        zonename_list = zonename_list1 + zonename_list2
        wb_sheet = work_book.add_sheet('Summary Sheet')
        wb_sheet.show_grid = False
        row = 2; col = 1
        wb_sheet.row(row).height_mismatch  = True
        wb_sheet.row(row).height = 400
        wb_sheet.row(row+1).height_mismatch  = True
        wb_sheet.row(row+1).height = 400
        wb_sheet.write(row, col, "Customer",Heading_style4)
        wb_sheet.write(row+1, col, "Location",Heading_style4)
        wb_sheet.write(row, col+1, Site_Name ,Heading_style4)
        wb_sheet.write(row+1, col+1, AreaCONFIG,Heading_style4)
        row = 6
        for plant in [{"location": 'DOMESTIC', "areaname":'MATE UNIT III DOMESTIC', "zonename":zonename_list}, 
                          {"location": 'EXPORT', "areaname":'MATE UNIT III EXPORT', "zonename":zonename_list}]:
            # print(plant['location'])
            category = CategoryModel.objects.filter(cm_unitname = plant['location']).values('cm_id', 'cm_name')
            wb_sheet.row(row).height_mismatch  = True
            wb_sheet.row(row).height = 500
            wb_sheet.write(row, col, 'S.No', Heading_style2)
            wb_sheet.col(col+2).width = 4000
            wb_sheet.col(col+3).width = 4000
            wb_sheet.col(col+4).width = 4000
            wb_sheet.col(col+5).width = 4000
            wb_sheet.col(col+6).width = 4000
            wb_sheet.write(row, col+1, 'category Name', Heading_style2)
            wb_sheet.write(row, col+2, 'Total Inwards', Heading_style2)
            wb_sheet.write(row, col+3, 'Total Outwards', Heading_style2)
            wb_sheet.write(row, col+4, '1 to 3 days', Heading_style2)
            wb_sheet.write(row, col+5, '4 to 10 days', Heading_style2)
            wb_sheet.write(row, col+6, '11 to 30 days', Heading_style2)
            wb_sheet.row(row-1).height_mismatch  = True
            wb_sheet.row(row-1).height = 500
            wb_sheet.write(row-1, col, 'Site', Heading_style5)
            wb_sheet.write(row-1, col+1, plant['areaname'],Heading_style5)
            wb_sheet.write_merge(row-1, row-1, col+2, col+6, "Asset Return Back Details",Heading_style5)
            serialnumber = 1; TotalCount_data = []; TotalCount_list = []
            for ct in category:
                items = ItemModel.objects.filter(im_categoryid_id = ct['cm_id']).values('im_beaconid_id')
                mac_id = [BeaconModel.objects.get( bcn_id = mac['im_beaconid_id']).bcn_macid for mac in items]
                wb_sheet.col(col+1).width = 7000
                wb_sheet.row(row+1).height_mismatch  = True
                wb_sheet.row(row+1).height = 500
                wb_sheet.write(row+1, col, serialnumber, cell_style1)
                wb_sheet.write(row+1, col+1, ct['cm_name'], cell_style1)
                # print(start_date, end_date)
                # print(ct['cm_name'])
                for zonename in plant['zonename']:
                    # print(zonename)
                    cummulative_count  = 0
                    for dte in daterange:
                        # date = str(dte.date())
                        date_year = dte.year
                        date_month = dte.month
                        date_day = dte.day
                        # print(date_year, date_month, date_day)
                        Totalcount = TagLocationModel.objects.filter(Q(tg_endlocation = zonename
                                                                ,tg_endtime__year = str(date_year)
                                                                ,tg_endtime__month = str(date_month)
                                                                ,tg_endtime__day = str(date_day)
                                                                ,tg_mac__in = mac_id
                                                                )).count()
                        cummulative_count = cummulative_count + Totalcount
                    # print(start_date, end_date, zonename)
                    # Totalcount = TagLocationModel.objects.filter(Q(tg_endlocation = zonename
                    #                                                 ,tg_endtime__range = (start_date, end_date)
                    #                                                 ,tg_mac__in = mac_id
                    #                                                 )).count()
                    # cummulative_count     
                    TotalCount_data.append(cummulative_count)
                    wb_sheet.write(row+1, col+2, cummulative_count, cell_style1)
                    col += 1
                # print(TotalCount_data)
                    # print(Totalcount)
                ##################################################################################################### 
                day3  = start_date + datetime.timedelta(days = 2)
                day4  = start_date + datetime.timedelta(days = 3)
                day10 = start_date + datetime.timedelta(days = 9)
                day11 = start_date + datetime.timedelta(days = 10)
                day30 = end_date
                # print(zonename)
                if  plant['zonename'][0] == 'MATE III - IN':
                    Totalcount1to3days = TagLocationModel.objects.filter(Q(tg_endlocation = zonename
                                                                        ,tg_endtime__range = (str(start_date), str(day3))
                                                                        ,tg_mac__in = mac_id
                                                                        )).count()
                    TotalCount_data.append(Totalcount1to3days)
                    Totalcount4to10days = TagLocationModel.objects.filter(Q(tg_endlocation = zonename
                                                                        ,tg_endtime__range = (str(day4), str(day10))
                                                                        ,tg_mac__in = mac_id
                                                                        )).count()
                    TotalCount_data.append(Totalcount4to10days)
                    Totalcount11to30days = TagLocationModel.objects.filter(Q(tg_endlocation = zonename
                                                                        ,tg_endtime__range = (str(day11), str(day30))
                                                                        ,tg_mac__in = mac_id
                                                                        )).count()
                    TotalCount_data.append(Totalcount11to30days)
                    wb_sheet.write(row+1, col+2, Totalcount1to3days, cell_style1)
                    wb_sheet.write(row+1, col+3, Totalcount4to10days, cell_style1)
                    wb_sheet.write(row+1, col+4, Totalcount11to30days, cell_style1)
                row += 1; col = 1; serialnumber += 1
                TotalCount_list.append(TotalCount_data)
                TotalCount_data = []
            col = 1
            wb_sheet.write_merge(row+1, row+1, col, col+1, "Total", cell_style3)
            totalcount = 0
            # print(TotalCount_list)
            for k in range(0, 5):
                col_count = k + 3
                for l in range(0, len(TotalCount_list)):
                    totalcount = TotalCount_list[l][k] + totalcount
                wb_sheet.row(row+1).height_mismatch  = True
                wb_sheet.row(row+1).height = 500
                wb_sheet.write(row+1, col_count, totalcount, cell_style3)
                totalcount = 0
            row += 5; col = 1
        # print(zonename_list)
        for plantwise in [{"location": 'DOMESTIC', "areaname":'MATE UNIT III DOMESTIC', "zonename":zonename_list}, 
                          {"location": 'EXPORT', "areaname":'MATE UNIT III EXPORT', "zonename":zonename_list}]:
            wb_sheet = work_book.add_sheet(plantwise['areaname'])
            wb_sheet.show_grid = False
            row = 5; col = 1; total_valuelist = []; totallist = []
            category = CategoryModel.objects.filter(cm_unitname = plantwise['location']).values('cm_id', 'cm_name')
            month_name = calendar.month_name[previous_month]
            # print(row-3, row-2, col, (column_length+2))
            wb_sheet.write_merge(row-3, row-2, col, (column_length+2), "R-Asset Tracking ("+Site_Name +")Summary Report -"+ month_name +' '+ str(current_year), Heading_style1)
            serialnumber = 1
            for zonename in plantwise['zonename']:
                if zonename in ['MATE III - IN']:
                    Assetname = 'Asset Inward Report'
                else:
                    Assetname = 'Asset Outward Report'
                wb_sheet.row(row).height_mismatch  = True
                wb_sheet.row(row).height = 500
                wb_sheet.write_merge(row, row, col, col+1, Assetname, Heading_style2)
                wb_sheet.write_merge(row, row, col+2, col+8, 'Zone Name: '+ zonename, Heading_style2)
                wb_sheet.write_merge(row, row, col+9, col+15, 'Site Name:'+Site_Name, Heading_style2)
                wb_sheet.write(row+1, col, 'S.No', Heading_style4)
                wb_sheet.write(row+1, col+1, 'Category Name', Heading_style4)
                for dte in daterange:
                    wb_sheet.row(row+1).height_mismatch  = True
                    wb_sheet.row(row+1).height = 1200
                    wb_sheet.col(col+2).width = 1300
                    wb_sheet.write(row+1, col+2, str(dte.date()), Heading_style3)
                    col += 1
                # print(col)
                wb_sheet.write_merge(row, row, 17, col+1, 'Area Name:'+ plantwise['areaname'], Heading_style2)
                # print("S.no, categoryname", row, row+1)
                col = 1
                for ct_nm in category:
                    items = ItemModel.objects.filter(im_categoryid_id = ct_nm['cm_id']).values('im_beaconid_id')
                    mac_id = [BeaconModel.objects.get( bcn_id = mac['im_beaconid_id']).bcn_macid for mac in items]
                    wb_sheet.write(row+2, col, serialnumber, cell_style1)
                    wb_sheet.col(col+1).width = 7000
                    wb_sheet.write(row+2, col+1, ct_nm['cm_name'], cell_style2)
                    # print(ct_nm['cm_name'])
                    # print("serialnumber, categoryname", row+2, col, col+1)
                    for dte in daterange:
                        # date = str(dte.date())
                        date_year = dte.year
                        date_month = dte.month
                        date_day = dte.day
                        # print(date_year, date_month, date_day)
                        Totalcount = TagLocationModel.objects.filter(Q(tg_endlocation = zonename
                                                                ,tg_endtime__year = str(date_year)
                                                                ,tg_endtime__month = str(date_month)
                                                                ,tg_endtime__day = str(date_day)
                                                                ,tg_mac__in = mac_id
                                                                )).count()
                        total_valuelist.append(Totalcount)
                        # print(date, zonename, ct_nm['cm_name'])
                        # print("datafeeding", row+1, row+2)
                        # wb_sheet.write(row+1, col+2, str(date))
                        wb_sheet.row(row+2).height_mismatch  = True
                        wb_sheet.row(row+2).height = 500
                        wb_sheet.write(row+2, col+2, Totalcount, cell_style1)
                        col += 1
                    totallist.append(total_valuelist)
                    row += 1; col = 1; serialnumber += 1; total_valuelist = []
                wb_sheet.row(row+2).height_mismatch  = True
                wb_sheet.row(row+2).height = 500
                wb_sheet.write_merge(row+2, row+2, 1, 2, "Total", cell_style3)
                totalcount = 0
                for m in range(0, len(daterange)):
                    col_count = m + 3 
                    for n in range(0, len(totallist)):
                        totalcount = totallist[n][m] + totalcount
                    wb_sheet.row(row+2).height_mismatch  = True
                    wb_sheet.row(row+2).height = 500
                    wb_sheet.write(row+2, col_count, totalcount, cell_style3)
                    totalcount = 0
                totallist = []
                row += 4; col = 1; serialnumber = 1
            row = 1; col = 1
        _datetime = datetime.datetime.now()
        datetime_str = _datetime.strftime("%d-%m-%Y-%H-%M-%S")
        savepath = os.path.join(BASE_DIR,'Report','AssetMonthlyReport'+datetime_str+'.xls')
        work_book.save(savepath)
        ################################### AUTO MAIL CONFIGURATION ########################################
        reportfile = savepath
        wfeventcode = 'WORKFLOW_1'
        workflowtab = WorkflowModel.objects.get(wfeventcode=wfeventcode)
        tomail = workflowtab.atoemail
        sub = "R-Asset Tracking Monthly Report"
        msg = MIMEMultipart('alternative')
        msg['Subject'] = sub
        msg['From'] = "R-Asset Tracking <no-reply@rassetracking.com>"
        msg['To'] = tomail
        body ='''Dear Team, <br> 
                    <br>
                    Please find the Monthly Report for RAsset Tracking. 
                    <br>
                    <br>
                Regards, <br>
                R-Asset Team. 
                <br>
                <br> 
                Note: This is an system generated mail.'''
        msg.attach(MIMEText(body, 'html'))
        part = MIMEBase('application','octet-stream')
        part.set_payload(open(reportfile, "rb").read())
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
def unit_name(request):
    unitrow = CategoryModel.objects.values('cm_unitname').distinct('cm_unitname')
    unitnamelist = [ut['cm_unitname'] for ut in unitrow]
    return JsonResponse (unitnamelist, safe = False)

@csrf_exempt
def monthly_report(request):
    if request.method == 'POST':
        response_data = json.loads(request.body)
        Plant_Name = request.GET['plantname']
        zone_name = response_data['zone_name']
        current_year = int(response_data['year'])
        current_month = int(response_data['month'])
        unit_name   = response_data['unitname']
        
        start_date = datetime.date(current_year, current_month, 1)
        if current_month == 12:
            next_year = current_year + 1
            next_month = 1
        else:
            next_year = current_year
            next_month = current_month + 1
        
        nextmonth_stdate = datetime.date(next_year, next_month, 1)
        end_date = nextmonth_stdate - datetime.timedelta(days=1)
        daterange = pd.date_range(start=start_date, end=end_date)
        API_List = []
        # Fetch category details
        category = CategoryModel.objects.filter(cm_unitname = unit_name).values('cm_id', 'cm_name').order_by('cm_id')
        for cate in category:
            # Fetch MAC IDs in a single query
            mac_ids = list(
                BeaconModel.objects.filter(
                    bcn_id__in=ItemModel.objects.filter(im_categoryid_id=cate['cm_id']).values_list('im_beaconid_id', flat=True)
                ).values_list('bcn_macid', flat=True)
            )
            # Pre-compute the total counts for each day in a single query
            total_counts = TagLocationModel.objects.filter(
                tg_endlocation=zone_name,
                tg_endtime__year=current_year,
                tg_endtime__month=current_month,
                tg_mac__in=mac_ids
            ).values('tg_endtime__date').annotate(total_count=Count('tg_id'))
            
            total_counts_dict = {entry['tg_endtime__date']: entry['total_count'] for entry in total_counts}
            # Build the monthly data list
            monthly_list = []
            for dte in daterange:
                date_str = dte.strftime('%Y-%m-%d')
                total_count = total_counts_dict.get(dte.date(), 0)
                monthly_list.append({"date": date_str, "Total_Count": total_count})
            
            API_List.append({"category_name": cate['cm_name'], "zone_name": zone_name, "monthly_data": monthly_list})
        return JsonResponse(API_List, safe=False)
