from django.shortcuts import render
from django.http import HttpResponse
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

# Create your views here.

@csrf_exempt
def mnt_report(request):
    response = HttpResponse(content_type='application/ms-excel')
    response['Content-Disposition'] = 'attachment; filename="Maintenance_Report.xls"'
    wb = xlwt.Workbook(encoding='utf-8')
    vendor = wb.add_sheet("CHECK SHEET")
    vendor.show_grid = False
    ws_yr = wb.add_sheet("YEARLY REPORT")
    ws_yr.show_grid = False
    ws_mon = wb.add_sheet("MONTHLY REPORT")
    ws_mon.show_grid = False
    style = xlwt.XFStyle()
    style_1 = xlwt.XFStyle()
    style_2 = xlwt.XFStyle()
    style_tol = xlwt.XFStyle()
    style_3 = xlwt.XFStyle()
    style_actual = xlwt.XFStyle()
    style_nok   = xlwt.XFStyle()
    style_header = xlwt.XFStyle()
    
    #Set Alignment
    alignment       = xlwt.Alignment()
    alignment.horz  = xlwt.Alignment.HORZ_CENTER
    alignment.vert  = xlwt.Alignment.VERT_CENTER
    alignment.wrap  = 1

    style.alignment = alignment
    style_2.alignment = alignment
    style_tol.alignment = alignment
    style_1.alignment = alignment
    style_actual.alignment = alignment
    style_nok.alignment = alignment
    style_header.alignment = alignment
    
    alignment_1 = xlwt.Alignment()
    alignment_1.horz = xlwt.Alignment.HORZ_LEFT
    alignment_1.vert = xlwt.Alignment.VERT_CENTER
    alignment_1.wrap = 1
    style_3.alignment = alignment_1
    
    #Set Border
    border            = xlwt.Borders()
    border.left       = xlwt.Borders.THIN
    border.right      = xlwt.Borders.THIN
    border.top        = xlwt.Borders.THIN
    border.bottom     = xlwt.Borders.THIN
    style_1.borders   = border
    style_2.borders   = border
    style_tol.borders = border
    style_3.borders   = border
    style_actual.borders = border
    style_nok.borders = border
    
    border_1            = xlwt.Borders()
    border_1.left       = xlwt.Borders.THICK
    border_1.right      = xlwt.Borders.THICK
    border_1.top        = xlwt.Borders.THICK
    border_1.bottom     = xlwt.Borders.THICK
    style.borders     = border_1
    style_header.borders = border_1
    
    #Set Background Color
    pattern = xlwt.Pattern()
    pattern.pattern = xlwt.Pattern.SOLID_PATTERN
    pattern.pattern_fore_colour = xlwt.Style.colour_map['white']
    style.pattern = pattern
    style_2.pattern = pattern
    style_3.pattern = pattern
    style_nok.pattern = pattern
    style_header.pattern = pattern

    pattern_1 = xlwt.Pattern()
    pattern_1.pattern = xlwt.Pattern.SOLID_PATTERN
    pattern_1.pattern_fore_colour = xlwt.Style.colour_map['pale_blue']
    style_1.pattern = pattern_1
    
    pattern_2 = xlwt.Pattern()
    pattern_2.pattern = xlwt.Pattern.SOLID_PATTERN
    pattern_2.pattern_fore_colour = xlwt.Style.colour_map['tan']
    style_tol.pattern = pattern_2
    
    pattern_3 = xlwt.Pattern()
    pattern_3.pattern = xlwt.Pattern.SOLID_PATTERN
    pattern_3.pattern_fore_colour = xlwt.Style.colour_map['tan']
    style_actual.pattern = pattern_3
    
    #Set Font
    font = xlwt.Font()
    font.colour_index=xlwt.Style.colour_map['black']
    font.name = 'Times New Roman'
    font.bold = True
    font.italic = False
    font.height = 250
    style_1.font = font
    style_tol.font = font
    
    font_2 = xlwt.Font()
    font_2.colour_index = xlwt.Style.colour_map['red']
    font_2.name = 'Times New Roman'
    font_2.bold = True
    font_2.italic = False
    font_2.height = 300
    style.font = font_2
    
    font_1 = xlwt.Font()
    font_1.colour_index=xlwt.Style.colour_map['black']
    font_1.name = 'Times New Roman'
    font_1.bold = False
    font_1.italic = False
    font_1.height = 240
    style_2.font = font_1
    style_3.font = font_1
    style_actual.font = font_1

    font_nok = xlwt.Font()
    font_nok.colour_index=xlwt.Style.colour_map['red']
    font_nok.name = 'Times New Roman'
    font_nok.bold = False
    font_nok.italic = False
    font_nok.height = 240
    style_nok.font = font_nok 

    font_header = xlwt.Font()
    font_header.colour_index=xlwt.Style.colour_map['red']
    font_header.name = 'Times New Roman'
    font_header.bold = True
    font_header.italic = False
    font_header.height = 350
    style_header.font = font_header
    
    plant_name = PlantManagement.objects.get(pmid = 1).pmcompanyname
    
    #####################################################  VENDOR CHECK SHEET #################################################
    
    row = 4
    col = 1
    vendor.row(4).height_mismatch = True
    vendor.row(5).height_mismatch = True
    vendor.row(4).height = 500
    vendor.row(5).height = 600
    vendor.col(1).width  = 2500
    vendor.col(2).width  = 3500
    vendor.col(3).width  = 4000
    for  headers in [ 'S.No', 'Unit Name','Category', 'Trolley Name']:
        vendor.write_merge(row, row+1, col, col, headers, style_1)
        col+=1
        
    ######################################## FEED THE TROLLEY NAME AND PARAMETERS INTO THE REPORT ################################################
    
    list_parameters = []
    row_trly = 6
    col_trly = 3
    count = 1
    # print(trolley_name)
    ctgry_nme =  CategoryModel.objects.distinct('cm_maintenance_parameters').values('cm_maintenance_parameters')
    for j in ctgry_nme:
        # print(j['cm_maintenance_parameters'])
        for k in j['cm_maintenance_parameters']:
            list_parameters.append(k)
          
    row = 6
    category_name = CategoryModel.objects.values('cm_name','cm_id')
    for cm in category_name:
        category_id  = cm['cm_id']
        if cm['cm_name'] != 'TRUCK':
            # print("category :",category_id)
            trly_name = Maintenance.objects.filter(mnt_category_name_id = category_id).distinct('mnt_trolley_name').values('mnt_trolley_name')
            # print(trolley_name)
            if trly_name:
                for trly in trly_name:
                    vendor.row(row_trly).height_mismatch = True
                    vendor.row(row_trly).height = 500
                    vendor.col(col_trly+1).width = 10500
                    vendor.write(row_trly, col_trly+1, trly['mnt_trolley_name'].upper(), style_3)
                    row_trly += 1
                try:
                   vendor.write_merge(row, row_trly-1, col_trly-2, col_trly-2, count, style_2)
                   vendor.write_merge(row, row_trly-1, col_trly-1, col_trly-1, plant_name, style_2)
                   vendor.col(col_trly).width = 10000
                   vendor.write_merge(row , row_trly-1, col_trly, col_trly, cm['cm_name'], style_2)
                except:
                    Dummy_Value = None
                count +=1
                row = row_trly

    row_des = 5
    col_des = 6
    for m in list_parameters:
        vendor.col(col_des-1).width = 3500
        vendor.write(row_des, col_des-1, m, style_1)
        col_des+=1
    vendor.write_merge(4, 4, 5, col_des-2,"Audit Parameter's", style_1)
    vendor.write_merge(2, 3, 1, col_des-2, "VENDOR TROLLEY AUDIT CHECK SHEET", style)
    
    vendor_row = 6
    vendor_column = 5
    trolley_name = Maintenance.objects.distinct('mnt_trolley_name').values('mnt_trolley_name')
    for trly_nm in trolley_name:
        # print(a['mnt_trolley_name'])
        for parmtrs in list_parameters:
            # print(parmtrs)
            try:
                actual_date = Maintenance.objects.get( mnt_trolley_name = trly_nm['mnt_trolley_name'] , mnt_maintenance_description = parmtrs).mnt_actual_date
                # print("actual_date :",actual_date)
                if actual_date != None:
                    # print("OK")
                    vendor.write(vendor_row, vendor_column, "OK", style_2)
                else:
                    # print("NOT OK")
                    vendor.write(vendor_row, vendor_column, "NOK", style_nok)
            except:
                # print("-")
                vendor.write(vendor_row, vendor_column, "-", style_2)
            vendor_column += 1
        vendor_row += 1
        vendor_column = 5
                 
########################################### YEARLY WISE REPORT ##############################################################
    
    r = 4; c = 1
    ws_yr.write_merge(r-1,r,c,c+6,"YEARLY WISE REPORT",style)
    
    r = 5; c= 1
    ws_yr.col(c).width   = 1200
    ws_yr.col(c+1).width = 3500
    ws_yr.col(c+2).width = 3000
    ws_yr.col(c+3).width = 10000
    ws_yr.col(c+4).width = 4000
    ws_yr.col(c+5).width = 3000
    ws_yr.col(c+6).width = 3000
    for a in ['S.NO', 'UNIT', 'YEAR', 'CATEGORY', 'TOTAL TROLLEYS', 'PLAN', 'ACTUAL']:
        ws_yr.write(r, c, a, style_1)
        c = c+1
        
    r = 6; c = 1
    count_yr = 1
    tol_try_count = 0
    current_yr = (datetime.now()).year
    category = CategoryModel.objects.values('cm_name','cm_id')
    for categry in category:
        if categry['cm_name'] != 'TRUCK':
            ws_yr.row(r).height_mismatch = True
            ws_yr.row(r).height = 500
            ws_yr.write(r, c, count_yr, style_2)
            ws_yr.write(r, c+1, plant_name, style_2)
            ws_yr.write(r, c+3, categry['cm_name'].upper(), style_3)
            try:
                tol_try_count = Maintenance.objects.filter(mnt_category_name_id = int(categry['cm_id']) , mnt_planned_date__year = current_yr).count()
            except:
                tol_try_count = 0
            ws_yr.write(r, c+2, current_yr, style_2)
            ws_yr.write(r, c+4, tol_try_count, style_2)
            r += 1; count_yr += 1
    
    r = 6
    c = 6        
    for categry_mon in category:
        if categry_mon['cm_name'] != "TRUCK":
            # print(categry_mon)
            year_wise_plan = Maintenance.objects.filter(mnt_category_name_id = int(categry_mon['cm_id']), mnt_planned_date__year = current_yr).count()
            if year_wise_plan == 0:
                year_wise_plan = "-"
            ws_yr.write(r , c , year_wise_plan, style_2)
            if year_wise_plan != 0:
                year_wise_actual = Maintenance.objects.filter(mnt_category_name_id = int(categry_mon['cm_id']), mnt_actual_date__year = current_yr).count()
            if year_wise_actual == 0:
                year_wise_actual = "-"
            ws_yr.write(r, c+1, year_wise_actual, style_2)
            r += 1  
    
    ############################################### MONTH WISE REPORT  #############################################################
    # r = 3; c = 2
    # ws_mon.write_merge(r,r,c,c+10,"MONTH WISE REPORT",style_1)
    # ws_mon.write_merge(r+1,r+1,c,c+10,"VENDOR NAME : "+ plant_name,style_3)
    
    r = 5; c = 2
    ws_mon.col(c).width   = 2000
    ws_mon.col(c+1).width = 8000
    ws_mon.col(c+2).width = 3500
    ws_mon.col(c+3).width = 3000
    for x in ['S.No','Category', 'No of Assets Planned','PLAN / ACTUAL']:
        ws_mon.write_merge(r, r+2, c, c, x, style_1)
        c = c+1
    
    r = 3; c = 2
    ws_mon.write_merge(r,r+1,c,c+3,"UNIT NAME : "+ plant_name, style) 
    
    r = 5; c = 6
    for months in range(1,13):
        mnth = calendar.month_abbr[months]
        ws_mon.col(c).width = 3500
        ws_mon.write_merge(r, r+2, c, c, mnth.upper()+"'"+str(current_yr), style_1)
        c = c+1
        
    ws_mon.set_panes_frozen(True)
    ws_mon.set_vert_split_pos(6)
    
    r = 3; c = 6
    ws_mon.write_merge(r,r+1,c,c+11,"MONTH WISE REPORT",style)
    
    r = 8; c = 2
    count_mon = 1
    category = CategoryModel.objects.values('cm_name','cm_id')
    ws_mon.col(c+1).width = 10000
    for categry in category:
        if categry['cm_name'] != 'TRUCK':
            ws_mon.write_merge(r, r+1, c, c, count_mon, style_2)
            ws_mon.write_merge(r, r+1, c+1, c+1, categry['cm_name'].upper(), style_3)
            try:
                tol_try_count = Maintenance.objects.filter(mnt_category_name_id = int(categry['cm_id']) , mnt_planned_date__year = current_yr).count()
            except:
                tol_try_count = 0
            ws_mon.write_merge(r, r+1, c+2, c+2, tol_try_count, style_2)
            ws_mon.write(r, c+3, "Plan", style_2)
            ws_mon.write(r+1, c+3, "Actual", style_actual)
            r += 2; count_mon += 1
    
    r = 8
    c = 6        
    for categry_mon in category:
        if categry_mon['cm_name'] != "TRUCK":
            # print(categry_mon)
            for mon in range(1,13):
                month_wise_plan = Maintenance.objects.filter(mnt_category_name_id = int(categry_mon['cm_id']), mnt_planned_date__month = mon).count()
                if month_wise_plan == 0:
                    month_wise_plan = "-"
                ws_mon.write(r , c , month_wise_plan, style_2)
                if month_wise_plan != 0:
                    month_wise_actual = Maintenance.objects.filter(mnt_category_name_id = int(categry_mon['cm_id']), mnt_actual_date__month = mon).count()
                if month_wise_actual == 0:
                    month_wise_actual = "-"
                ws_mon.write(r+1, c, month_wise_actual, style_actual)
                c += 1
            r += 2; c = 6
        
####################################### weekly wise update for the monthly report #####################################################

    #             if month_maintenance != []:
    #                 for z in month_maintenance:
    #                     date = z['mnt_planned_date']
    #                     print(date)
    #                     week_date = date.weekday()
    #                     print(week_date)
                        # for week in range(1,5):
                #         for z in month_maintenance:
                #             print(z['mnt_planned_date'].weekday())
                            # if week == z['mnt_planned_date'].weekday():
                            #    count_wk1 +=1
                            # else:
                            #     count_wk1 = 0
                            # if week == z['mnt_planned_date'].weekday():
                            #    count_wk2 +=1
                            # else:
                            #     count_wk2 = 0
                            # if week == z['mnt_planned_date'].weekday():
                            #    count_wk3 +=1
                            # else:
                            #     count_wk3 = 0
                            # if week == z['mnt_planned_date'].weekday():
                            #    count_wk4 +=1
                            # else:
                            #     count_wk4 = 0
                # else: 
                #     count_wk1 = "-"
                #     count_wk2 = "-"
                #     count_wk3 = "-"
                #     count_wk4 = "-"
                # print("month :", mon)
                # print("wk1 :", count_wk1 , "wk2 :", count_wk2 , "wk3 :", count_wk3 , "wk4 :", count_wk4)
                # count_wk1 = 0; count_wk2 = 0; count_wk3 = 0; count_wk4 = 0
                
################################################### CATEGORY WISE REPORT ###########################################################
    
    catergory_id = Maintenance.objects.distinct('mnt_category_name_id').values('mnt_category_name_id')
    # print(catergory_id)
    problem_description = Maintenance.objects.distinct('mnt_maintenance_description').values('mnt_maintenance_description')
    # print(problem_description)
    r_b = 1 
    c_b = 1 
    r_a = 2
    c_a = 2
    current_date = ((datetime.today()).date())
    start_date   = (current_date.replace(day=1))
    daily_date = pd.date_range(start=start_date, end=current_date)
    for p in catergory_id:
        category_name = CategoryModel.objects.get(cm_id = p['mnt_category_name_id']).cm_name
        # print(category_name)
        if category_name != 'TRUCK':
            ws = wb.add_sheet(category_name)
            ws.show_grid = False
            # print('category_name', category_name)
            ws.row(2).height_mismatch = True
            ws.row(3).height_mismatch = True
            ws.row(2).height = 500
            ws.row(3).height = 500
            ws.write_merge(2, 3, 1, 1,"DATE",style_1)
            for d in problem_description:
                ws.write_merge(r_a, r_a, c_a, c_a+1, d['mnt_maintenance_description'],style_1)
                ws.col(c_a).width = 2500
                ws.write(r_a+1, c_a,"Plan", style_1)
                ws.col(c_a+1).width = 2500
                ws.write(r_a+1, c_a+1, "Actual", style_1)
                c_a+=2
                
############################################################ Plan Wise ########################################################################

            r_d = 4; c_d = 1; row_plan_actual = 4; col_plan = 2; tol_plan = 0; tol_acl  = 0; total_plan_ = 0; total_actual_ =0
            count_plan = 0 ; count_actual = 0
            ws.col(c_d).width = 3500
            for n in daily_date:
                ws.row(r_d).height_mismatch = True
                ws.row(r_d).height = 500
                ws.write(r_d, c_d, str(n.date()), style_2)
                # print(n.date())
                for r in problem_description:
                    # print(r['mnt_problem_description'])
                    try:
                        plan_date = Maintenance.objects.get(mnt_planned_date = n.date(), mnt_maintenance_description = r['mnt_maintenance_description'], mnt_category_name_id = p['mnt_category_name_id'])
                        if plan_date:
                            if plan_date.mnt_planned_date == n.date():
                                count_plan = 1
                                tol_plan = count_plan + tol_plan
                        ws.write(row_plan_actual, col_plan,   count_plan, style_2)
                    except:
                        ws.write(row_plan_actual, col_plan, "-", style_2)
                    col_plan +=2
                total_plan_ = tol_plan + total_plan_
                ws.write(row_plan_actual, col_plan, tol_plan, style_2)
                row_plan_actual +=1 ; col_plan = 2; tol_plan = 0 
                r_d +=1
                
    ################################################### Actaul Wise #########################################################
            
            col_actual = 3; row_plan_actual = 4
            for n in daily_date:
                for r in problem_description:
                    try:
                        actual_date = Maintenance.objects.get(mnt_actual_date = n.date(),mnt_maintenance_description = r['mnt_maintenance_description'], mnt_category_name_id = p['mnt_category_name_id'])
                        if actual_date:
                            if actual_date.mnt_actual_date == n.date():
                                count_actual = 1
                                tol_acl = count_actual + tol_acl
                        ws.write(row_plan_actual, col_actual, count_actual, style_2)
                    except:
                        ws.write(row_plan_actual, col_actual, "-", style_2)
                    col_actual +=2
                total_actual_ = tol_acl + total_actual_
                ws.write(row_plan_actual, col_actual, tol_acl, style_2)
                row_plan_actual +=1 ; col_actual = 3; tol_acl = 0
                
            ######################################################## Toatl for the plan and actaul wise ########################################
            total_col = 2   
            total_plan_count = 0
            total_actual_count = 0
            ws.row(r_d).height_mismatch = True
            ws.row(r_d).height = 500
            ws.write(r_d,1,"Total",style_tol)
            for h in problem_description:
                # print(h['mnt_maintenance_description'])
                total_prt_name = Maintenance.objects.filter(mnt_category_name_id = p['mnt_category_name_id']).values('mnt_maintenance_description','mnt_planned_date','mnt_actual_date')
                for n in daily_date:
                    for x in total_prt_name:
                        if n.date() == x['mnt_planned_date'] and h['mnt_maintenance_description'] == x['mnt_maintenance_description']:
                            total_plan_count +=1
                        if n.date() == x['mnt_actual_date'] and h['mnt_maintenance_description'] == x['mnt_maintenance_description']:
                            total_actual_count +=1
                # print(h['mnt_maintenance_description'] , total_plan_count)
                ws.write(r_d, total_col, total_plan_count, style_tol)
                ws.write(r_d, total_col+1, total_actual_count, style_tol)
                total_plan_count = 0; total_actual_count = 0
                total_col +=2
            ws.row(r_d).height_mismatch = True
            ws.row(r_d).height = 500
            ws.write(r_d, total_col, total_plan_, style_tol)
            ws.write(r_d, total_col+1, total_actual_, style_tol)   
            ws.row(r_b).height_mismatch = True
            ws.row(r_b).height = 800
            ws.write_merge(r_b, r_b, c_b, c_a+1, category_name, style_header) 
            ws.write_merge(r_a, r_a, c_a, c_a+1,"Total",style_1)
            ws.col(c_a).width = 2500
            ws.write(r_a+1, c_a, "Plan", style_1)
            ws.col(c_a+1).width = 2500
            ws.write(r_a+1, c_a+1, "Actual", style_1)
        
        ##########################################################################################################################################
        
        ws.col(c_a+3).width = 7500
        for g in ['Problem_Description','NG Trolleys', 'Trolley No']:
            # print(g)
            ws.write(r_b+1, c_a+3, g, style_1)
            c_a+=1
            ws.col(c_a+3).width = 4000
            
        ng_trolleys_count = 0; total_trolleys = []; my_tuple_tol = (); total_ng_count = 0
        prblm_des = Maintenance.objects.distinct('mnt_maintenance_description').values('mnt_maintenance_description')
        # print(prblm_des)
        for z in prblm_des:
            ws.write(r_b+2, c_a, z['mnt_maintenance_description'], style_2)
            ng_trolleys = Maintenance.objects.filter(mnt_maintenance_description = z['mnt_maintenance_description'], mnt_category_name_id = p['mnt_category_name_id']).values('mnt_maintenance_description','mnt_trolley_name','mnt_category_name_id')
            for t in ng_trolleys: 
                if t['mnt_maintenance_description'] == z['mnt_maintenance_description'] :
                    try:
                       try_nm =  ItemModel.objects.get(im_categoryid = t['mnt_category_name_id'], im_name = t['mnt_trolley_name'])
                       ng_trolleys_count += 1
                    except:
                        ng_trolleys_count = 0
                    total_trolleys.append(try_nm.im_name)
            total_ng_count = ng_trolleys_count + total_ng_count
            ws.write(r_b+2, c_a+1, ng_trolleys_count, style_2)
            ng_trolleys_count = 0
            if total_trolleys == []:
                total_trolleys = ["-"]
            if total_trolleys != []:
                num_list=[]
                N = 2
                for i in total_trolleys:
                    length = len(i)
                    Str2 = i[length - N:]
                    num_list.append(Str2)
                tp = tuple(num_list)
                my_tuple_tol = ','.join(tp)
                # print(my_tuple_tol) 
            ws.write(r_b+2, c_a+2,(my_tuple_tol), style_2)
            total_trolleys = [] 
            r_b+=1
            
        ws.write(r_b+2, c_a, "Total", style_tol)
        ws.write(r_b+2, c_a+1, total_ng_count,style_tol)   
        ws.write(r_b+2, c_a+2,None,style_tol) 
        c_a = 2; r_b = 1
    savepath = os.path.join(BASE_DIR,'Report','Maintenance_Report.xls')
    wb.save(savepath)

    return HttpResponse("Report Generated")
    