from django.shortcuts import render
from django.http import HttpResponse , JsonResponse
import xlwt
from datetime import datetime
import os   
from AssetTracking.settings import BASE_DIR
from django.views.decorators.csrf import csrf_exempt 
import json
from  maintenance.models import Maintenance
from datetime import datetime
from category_management.models import CategoryModel
import pandas as pd
from item_management.models import ItemModel
from plant_management.models import PlantManagement
import calendar
import smtplib
from email.mime.multipart import MIMEMultipart
from email.mime.text import MIMEText
from email.mime.base import MIMEBase
from email import encoders
from email.mime.application import MIMEApplication
from AssetTracking.settings import BASE_DIR,EMAIL_HOST_USER,EMAIL_HOST,EMAIL_PORT,EMAIL_HOST_PASSWORD

def yermon_report(request):
    if request.method == 'POST':
        #################### GET THE DATA FROM FRONT END AS REQUEST #################
        data = json.loads(request.body)
        if data['value'] == "year":
            datetime_object = data['mnt_year']
            data_yr= datetime.strptime(datetime_object, "%Y")
            ###################### GENERATE THE EXCEL SHEET ###############################################
            response = HttpResponse(content_type='application/ms-excel')
            response['Content-Disposition'] = 'attachment; filename="yearly_Report.xls"'
            workbook_year = xlwt.Workbook(encoding='utf-8')
            year = workbook_year.add_sheet("Yearly_Report")
            style = xlwt.XFStyle()
            style_hdr = xlwt.XFStyle()
            style_unitname = xlwt.XFStyle()
            style_cells = xlwt.XFStyle()
            style_cell_trly = xlwt.XFStyle()
            style_actual = xlwt.XFStyle()

            #Set Alignment
            alignment       = xlwt.Alignment()
            alignment.horz  = xlwt.Alignment.HORZ_CENTER
            alignment.vert  = xlwt.Alignment.VERT_CENTER
            alignment.wrap  = 1
            style.alignment = alignment
            style_hdr.alignment = alignment
            style_cells.alignment = alignment
            style_actual.alignment = alignment
            
            alignment_unit_name = xlwt.Alignment()
            alignment_unit_name.horz  = xlwt.Alignment.HORZ_LEFT
            alignment_unit_name.vert  = xlwt.Alignment.VERT_CENTER
            alignment_unit_name.wrap  = 1
            style_unitname.alignment = alignment_unit_name
            style_cell_trly.alignment = alignment_unit_name 

            #Set Border
            border            = xlwt.Borders()
            border.left       = xlwt.Borders.THIN
            border.right      = xlwt.Borders.THIN
            border.top        = xlwt.Borders.THIN
            border.bottom     = xlwt.Borders.THIN
            style.borders     = border
            style_hdr.borders = border
            style_unitname.borders = border
            style_cells.borders = border
            style_cell_trly.borders = border
            style_actual.borders = border

            #Set Background Color
            pattern = xlwt.Pattern()
            pattern.pattern = xlwt.Pattern.SOLID_PATTERN
            pattern.pattern_fore_colour = xlwt.Style.colour_map['pale_blue']
            style.pattern = pattern
            
            pattern_cells = xlwt.Pattern()
            pattern_cells.pattern = xlwt.Pattern.SOLID_PATTERN
            pattern_cells.pattern_fore_colour = xlwt.Style.colour_map['white']
            style_cells.pattern = pattern_cells
            style_cell_trly.pattern = pattern_cells
            
            pattern_actual = xlwt.Pattern()
            pattern_actual.pattern = xlwt.Pattern.SOLID_PATTERN
            pattern_actual.pattern_fore_colour = xlwt.Style.colour_map['tan']
            style_actual.pattern = pattern_actual
            
            #Set Font
            font = xlwt.Font()
            font.colour_index=xlwt.Style.colour_map['black']
            font.name = 'Times New Roman'
            font.bold = True
            font.italic = False
            font.height = 250
            style.font = font
            
            font_cells = xlwt.Font()
            font_cells.colour_index=xlwt.Style.colour_map['black']
            font_cells.name = 'Times New Roman'
            font_cells.bold = False
            font_cells.italic = False
            font_cells.height = 250
            style_cells.font = font_cells
            style_cell_trly.font = font_cells
            style_actual.font = font_cells
            
            font_hdr = xlwt.Font()
            font_hdr.colour_index=xlwt.Style.colour_map['red']
            font_hdr.name = 'Times New Roman'
            font_hdr.bold = True
            font_hdr.italic = False
            font_hdr.height = 320
            style_hdr.font = font_hdr 
            
            font_unit = xlwt.Font()
            font_unit.colour_index=xlwt.Style.colour_map['red']
            font_unit.name = 'Times New Roman'
            font_unit.bold = True
            font_unit.italic = False
            font_unit.height = 250
            style_unitname.font = font_unit
            
            last_row_objects = PlantManagement.objects.values('pmid').last()
            for pm_value in last_row_objects.values():
                pm_data = pm_value
            plant_name = PlantManagement.objects.get(pmid = pm_data).pmcompanyname
            # print(plant_name)

        ########################## AUDIT YEARLY WISE PLAN ########################################
            row = 7
            col = 2
            year.col(col).width   = 2000
            year.col(col+1).width = 8000
            year.col(col+2).width = 8000
            year.col(col+3).width = 2500
            for table in ['S.No', 'Category Name', 'Trolley Name','Plan / Actual']: 
                year.write_merge(row, row+1, col, col, table, style)
                col += 1
            
            list_parameters = []
            ctgry_nme =  CategoryModel.objects.distinct('cm_maintenance_parameters').values('cm_maintenance_parameters')
            for j in ctgry_nme:
            # print(j['cm_maintenance_parameters'])
                for k in j['cm_maintenance_parameters']:
                    list_parameters.append(k)
            
            row_para = 8
            col_para = 6
            for parameter in list_parameters:
                year.col(col_para).width = 3500
                year.write(row_para, col_para, parameter, style)
                col_para += 1
            
            row = 7
            col = 6
            year.write_merge(row, row, col, col_para-1,"Audit Check Parameter's",style)
            
            row = 4
            col = 2
            year.write_merge(row, row+1, col, col_para-1,"Yearly Wise Report"+' ( '+str(data_yr.year)+' ) ',style_hdr)
            year.write_merge(row+2, row+2, col, col_para-1,"Unit Name : "+plant_name, style_unitname)
            
            yearly_data = Maintenance.objects.filter(mnt_planned_date__year = data_yr.year).count()
            # print(yearly_data)
            if yearly_data != 0:
                    ##########################  MAP THE CATEGORY AND TROLLEY DATAS ###########################
                    col_trly     = 4
                    row_trly     = 9
                    row_cat      = 9
                    serial_count = 1
                    category_name = CategoryModel.objects.values('cm_name','cm_id')
                    for cm in category_name:
                        category_id  = cm['cm_id']
                        if cm['cm_name'] != 'TRUCK':
                            # print("category :",category_id)
                            trly_name = Maintenance.objects.filter(mnt_category_name_id = category_id, mnt_planned_date__year = data_yr.year).distinct('mnt_trolley_name').values('mnt_trolley_name')
                            # print(trly_name)
                            if trly_name:
                                for trly in trly_name:
                                    year.col(col_trly).width = 10500
                                    year.write_merge(row_trly, row_trly+1, col_trly, col_trly, trly['mnt_trolley_name'].upper(), style_cell_trly)
                                    year.write(row_trly, col_trly+1, "Plan",style_cells)
                                    year.write(row_trly+1, col_trly+1, "Actual",style_actual)
                                    row_trly += 2
                                try:
                                    year.write_merge(row_cat, row_trly-1, col_trly-2, col_trly-2, serial_count, style_cells)
                                    year.write_merge(row_cat , row_trly-1, col_trly-1, col_trly-1, cm['cm_name'], style_cells)
                                except:
                                    Dummy_Value = None
                                serial_count +=1
                                row_cat = row_trly
                    
                    #####################   PLAN AND ACTUAL IN PARAMETER'S WISE ###############################################
                    row_PA = 9
                    col_PA = 6
                    parameter_data = Maintenance.objects.distinct("mnt_maintenance_description").values("mnt_maintenance_description")
                    for cm_pa in category_name:
                        if cm['cm_name'] != 'TRUCK':
                            trolley_name_pa = Maintenance.objects.filter(mnt_category_name_id = cm_pa['cm_id']).distinct("mnt_trolley_name").values("mnt_trolley_name")
                            if trolley_name_pa:
                                for trly_pa in trolley_name_pa:
                                    for prm in parameter_data: 
                                        plan_data = Maintenance.objects.filter(mnt_trolley_name = trly_pa["mnt_trolley_name"], mnt_maintenance_description = prm['mnt_maintenance_description'], mnt_planned_date__year = data_yr.year).count()
                                        if plan_data == 0:
                                            plan_data = "-"
                                        actual_data = Maintenance.objects.filter(mnt_trolley_name = trly_pa["mnt_trolley_name"], mnt_maintenance_description = prm['mnt_maintenance_description'], mnt_actual_date__year = data_yr.year).count()
                                        if actual_data == 0:
                                            actual_data = "-"
                                        year.write(row_PA, col_PA, plan_data, style_cells)
                                        year.write(row_PA+1, col_PA, actual_data, style_actual)
                                        col_PA += 1
                                    row_PA += 2; col_PA = 6
            else:
                year.write_merge(9, 11, col, col_para-1, "TROLLEYS ARE NOT PLANNED FOR THIS YEAR", style_hdr)

            savepath = os.path.join(BASE_DIR, 'Report', "Yearly_Report.xls")
            workbook_year.save(savepath)    
################################################# MONTHLY WISE REPORT ####################################################################
        if data['value'] == "month":
            reqdata_month = data['mnt_month']
            reqdata_year = data['mnt_year']
            month_data = datetime.strptime(reqdata_month, "%m")
            # print(month_data.month)
            year_data = datetime.strptime(reqdata_year, "%Y") 
            # print(year_data.year)
            print(month_data.month, year_data.year)
            response = HttpResponse(content_type='application/ms-excel')
            response['Content-Disposition'] = 'attachment; filename="Monthly_Report.xls"'
            workbook_month = xlwt.Workbook(encoding='utf-8')
            month = workbook_month.add_sheet("Monthly_report")
            style = xlwt.XFStyle()
            style_hdr = xlwt.XFStyle()
            style_cells = xlwt.XFStyle()
            style_cell_trly = xlwt.XFStyle()
            style_actual = xlwt.XFStyle()

            #Set Alignment
            alignment       = xlwt.Alignment()
            alignment.horz  = xlwt.Alignment.HORZ_CENTER
            alignment.vert  = xlwt.Alignment.VERT_CENTER
            alignment.wrap  = 1
            style.alignment = alignment
            style_hdr.alignment = alignment
            style_cells.alignment = alignment
            style_actual.alignment = alignment
            
            alignment_unit_name = xlwt.Alignment()
            alignment_unit_name.horz  = xlwt.Alignment.HORZ_LEFT
            alignment_unit_name.vert  = xlwt.Alignment.VERT_CENTER
            alignment_unit_name.wrap  = 1
            style_cell_trly.alignment = alignment_unit_name 

            #Set Border
            border            = xlwt.Borders()
            border.left       = xlwt.Borders.THIN
            border.right      = xlwt.Borders.THIN
            border.top        = xlwt.Borders.THIN
            border.bottom     = xlwt.Borders.THIN
            style.borders     = border
            style_hdr.borders = border
            style_cells.borders = border
            style_cell_trly.borders = border
            style_actual.borders = border

            #Set Background Color
            pattern = xlwt.Pattern()
            pattern.pattern = xlwt.Pattern.SOLID_PATTERN
            pattern.pattern_fore_colour = xlwt.Style.colour_map['pale_blue']
            style.pattern = pattern
            
            pattern_cells = xlwt.Pattern()
            pattern_cells.pattern = xlwt.Pattern.SOLID_PATTERN
            pattern_cells.pattern_fore_colour = xlwt.Style.colour_map['white']
            style_cells.pattern = pattern_cells
            style_cell_trly.pattern = pattern_cells
            
            pattern_actual = xlwt.Pattern()
            pattern_actual.pattern = xlwt.Pattern.SOLID_PATTERN
            pattern_actual.pattern_fore_colour = xlwt.Style.colour_map['tan']
            style_actual.pattern = pattern_actual
            
            #Set Font
            font = xlwt.Font()
            font.colour_index=xlwt.Style.colour_map['black']
            font.name = 'Times New Roman'
            font.bold = True
            font.italic = False
            font.height = 250
            style.font = font
            
            font_cells = xlwt.Font()
            font_cells.colour_index=xlwt.Style.colour_map['black']
            font_cells.name = 'Times New Roman'
            font_cells.bold = False
            font_cells.italic = False
            font_cells.height = 250
            style_cells.font = font_cells
            style_cell_trly.font = font_cells
            style_actual.font = font_cells
            
            font_hdr = xlwt.Font()
            font_hdr.colour_index=xlwt.Style.colour_map['red']
            font_hdr.name = 'Times New Roman'
            font_hdr.bold = True
            font_hdr.italic = False
            font_hdr.height = 250
            style_hdr.font = font_hdr 
            
            
            last_row_objects = PlantManagement.objects.values('pmid').last()
            for pm_value in last_row_objects.values():
                pm_data = pm_value
            plant_name = PlantManagement.objects.get(pmid = pm_data).pmcompanyname
            # print(plant_name)
            row = 7
            col = 2
            month.col(col).width   = 2000
            month.col(col+1).width = 10500
            month.col(col+2).width = 4000
            for table in ['S.No', 'Category Name','Plan / Actual']:
                month.write_merge(row, row+2, col, col, table, style)
                col += 1
            mnth = calendar.month_abbr[month_data.month]
            month.col(col).width = 3500
            month.write_merge(row, row+2, col, col, mnth.upper()+"'"+str(year_data.year), style)
            row = 5
            month.write_merge(row, row+1, 2, 3, "UNIT NAME :  "+ plant_name , style_hdr)
            month.write_merge(row, row+1, 4, col, "MONTHLY REPORT", style_hdr)
            row = 10
            col = 2
            category_name = CategoryModel.objects.values('cm_name', 'cm_id')
            serial_count = 1
            for ct in category_name:
                if ct['cm_name'] != "TRUCK":
                    month.write_merge(row, row+1, col, col, serial_count, style_cells)
                    month.write_merge(row, row+1, col+1, col+1, ct['cm_name'], style_cells)
                    month.write(row, col+2, "Plan", style_cells)
                    month.write(row+1, col+2, "Actual", style_actual)
                    row += 2; serial_count += 1
                    plan_month_data = Maintenance.objects.filter(mnt_category_name_id =  ct['cm_id'], mnt_planned_date__year = year_data.year, mnt_planned_date__month = month_data.month).count()
                    if plan_month_data != 0:
                       actual_month_data = Maintenance.objects.filter(mnt_category_name_id =  ct['cm_id'], mnt_actual_date__year = year_data.year, mnt_actual_date__month = month_data.month).count()
                    else:
                       plan_month_data = "-"
                       actual_month_data = "-"
                    month.write(row-2, col+3, plan_month_data, style_cells)
                    month.write(row-1, col+3, actual_month_data, style_actual)
            
            catgry_id =Maintenance.objects.filter(mnt_planned_date__year = year_data.year, mnt_planned_date__month = month_data.month).distinct("mnt_category_name_id").values('mnt_category_name_id')
            for c in catgry_id:
                catgry_name = CategoryModel.objects.get(cm_id = c['mnt_category_name_id']).cm_name
                if catgry_name != "TRUCK":
                    mon = workbook_month.add_sheet(catgry_name)
                    row = 4
                    col = 3
                    mon.col(col).width   = 1500
                    mon.col(col+1).width = 8000
                    mon.col(col+2).width = 2500
                    mon.col(col+3).width = 4000
                    mon.row(row).height_mismatch = True
                    mon.row(row).height = 500
                    for k in ['S.No', 'Trolley_Name', 'Plan / Actual', 'Date']:
                        mon.write_merge(row, row+1, col, col, k, style)
                        col += 1
                  
                    maintenance = Maintenance.objects.filter(mnt_category_name_id = c['mnt_category_name_id'],
                                                            mnt_planned_date__year = year_data.year,
                                                            mnt_planned_date__month = month_data.month).values("mnt_trolley_name", "mnt_planned_date", "mnt_actual_date", "mnt_maintenance_description")
                    row = 5
                    col = 7
                    problem_description = Maintenance.objects.distinct('mnt_maintenance_description').values('mnt_maintenance_description')
                    for pd in problem_description:
                        mon.col(col).width = 4000
                        mon.write(row, col, pd['mnt_maintenance_description'], style)
                        col += 1
                    mon.write_merge(4,4,7,col-1, "Parameter's",style)
                    mon.write_merge(2,3,3,col-1, catgry_name ,style_hdr)
                    serial_number = 1
                    row = 6
                    col = 3
                    col_parm = 7
                    plan_month = 0
                    actual_month = 0
                    for pm_data in maintenance:
                        mon.write_merge(row, row+1, col, col, serial_number, style_cells)
                        mon.write_merge(row, row+1, col+1, col+1, pm_data['mnt_trolley_name'], style_cells)
                        mon.write(row, col+2,"Plan", style_cells) 
                        mon.write(row+1, col+2,"Actual", style_actual)
                        mon.write(row, col+3, str(pm_data['mnt_planned_date']), style_cells) 
                        actual_date = pm_data['mnt_actual_date']
                        if actual_date == None:
                            actual_date = "-"
                        mon.write(row+1, col+3, str(actual_date), style_actual)
                        # print(pm_data['mnt_trolley_name'], pm_data['mnt_maintenance_description'])
                        for param in problem_description:
                            if pm_data['mnt_planned_date']!= None and pm_data['mnt_maintenance_description'] == param['mnt_maintenance_description']:
                               mon.write(row, col_parm, "1", style_cells)
                            else:
                                mon.write(row, col_parm, "-", style_cells) 
                            if pm_data['mnt_actual_date']  != None and pm_data['mnt_maintenance_description'] == param['mnt_maintenance_description']:
                                mon.write(row+1, col_parm, "1", style_actual)
                            else:
                                mon.write(row+1, col_parm, "-", style_actual)
                            col_parm += 1
                        row += 2; serial_number += 1; col_parm = 7
            savepath = os.path.join(BASE_DIR, 'Report', "Monthly_Report.xls")
            workbook_month.save(savepath)
    return ("Report_Generated")

def generate_mail(request):
    try:
        data = json.loads(request.body)
        tomail = data['mnt_mail']
        msg = MIMEMultipart('alternative')
        msg['Subject'] = data['mnt_mailsub']
        msg['From'] = EMAIL_HOST_USER
        msg['To'] = tomail
        text = str(data['mnt_mailmsg'])
        part1 = MIMEText(text, 'plain')
        msg.attach(part1)
        part = MIMEBase('application','octet-stream')
        if data['value'] == "month":
            file_nm = "D:\Gokul A\Projects\R-Asset Tracking\AssetTracking\Report\Monthly_Report.xls"
            part.set_payload(open(file_nm, "rb").read())
            encoders.encode_base64(part)
            part.add_header('Content-Disposition', 'attachment' , filename = "Monthly_Report.xls")
            msg.attach(part)
        if data['value'] == "year":
            file_nm = "D:\Gokul A\Projects\R-Asset Tracking\AssetTracking\Report\Yearly_Report.xls"
            part.set_payload(open(file_nm, "rb").read())
            encoders.encode_base64(part)
            part.add_header('Content-Disposition', 'attachment' , filename = "Yearly_Report.xls")
            msg.attach(part)
        smtpObj = smtplib.SMTP(EMAIL_HOST,EMAIL_PORT)
        smtpObj.ehlo()
        smtpObj.starttls()
        smtpObj.login(EMAIL_HOST_USER, EMAIL_HOST_PASSWORD)
        smtpObj.sendmail(EMAIL_HOST_USER,tomail.split(';'),msg.as_string()) 
        smtpObj.quit()
        print("mail_send_to_the_server")
    except Exception as error:
        print('Error = ', error)
    return ('MAIL_send_it')

@csrf_exempt
def sendmail(request):
    report = yermon_report(request)
    Mail   = generate_mail(request)
    print(report)
    print(Mail)
    return JsonResponse ("Mail_generated successfully", safe = False)