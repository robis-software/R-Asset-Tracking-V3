from item_management.models import ItemModel
from datetime import datetime, timedelta
from django.http.response import HttpResponse
from django.views.decorators.csrf import csrf_exempt
import smtplib
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from beacon_management.models import BeaconModel
# from celery.task import periodic_task
from celery.schedules import crontab

def send_mail (html_data):
    html = html_data
    try:
        # print(message)
        messg = '''<br>
        Dear Team, <br>
        <br>
        Below assets were not capturing for more than 30 days.
        <br>
        Please conduct the audit for individual asset in the list.
        <br>
        <br>
        Regards, <br>
        <br>
        R-Asset Team
        <br>
        Note: This is Auto generated mail. Please do no respond to this.

        <br>
        <br> 

        '''
        message = '\n' + messg  + '\n'+  html
        msg = MIMEMultipart('alternative')
        sub = "R - Asset Tracking Beacon Condition Monitoring"
        password = 'kkhdsqfarsdbpibl'
        receiver = 'Gokul.Annadurai@motherson.com;Gokulraj.Rajasekaran@motherson.com'
        sender = 'gokulannadurai123@gmail.com'
        msg.attach(MIMEText(messg , 'plain'))
        msg['Subject'] = sub
        msg['From'] = sender
        msg['To'] = receiver
        part = MIMEText(message, 'html')
        msg.attach(part)
        with smtplib.SMTP_SSL('smtp.gmail.com',465) as smtp:
            smtp.login(sender , password)
            print('successfully login')
            smtp.sendmail(sender , receiver ,msg.as_string())
            print('succcesfully  creatred')
        print("Mail generated successfully")
    except Exception as error:
        print('Error = ', error)

    # return ("Mail generated successfully")

# @periodic_task(run_every=crontab(minute=00, hour=18))
def beaconstatus():
    current_time = datetime.now()
    morethan_30dys = current_time - timedelta(days = 30)
    # print(current_time,  morethan_30dys)
    item_data = ItemModel.objects.filter(im_lastupdated__lte = morethan_30dys).values().order_by('im_id')
    # print(item_data)
    html_data = '''<style>
                    table {
                    font-family: atlanta, sans-serif;
                    border-collapse: collapse;
                    width: 100%;
                    }

                    td, th {
                    border: 1px solid #dddddd;
                    text-align: center;
                    padding: 8px;
                    }

                    tr:nth-child(even) {
                    background-color: #dddddd;
                    }
                </style>'''
    html_data = html_data+"<table><tr> <th> Item Name </th> <th> Mac Address </th> <th> Last Updated Time </th> </tr>"
    for k in item_data:
        mac_address = BeaconModel.objects.get(bcn_id = k['im_beaconid_id']).bcn_macid
        html_data = html_data+"<tr>"
        html_data = html_data + "<td>" + k['im_name'] + "</td>"
        html_data = html_data + "<td>" + str(mac_address) + "</td>"
        html_data = html_data + "<td>" + str(k['im_lastupdated']) + "</td>"
        html_data = html_data+"</tr>"
        # break
    if str(item_data) != "<QuerySet []>":
       send_mail(html_data)
       print("Mail Trigered")
    #    return HttpResponse(message)
    else:
        print("Data Not Found")
        # return HttpResponse("Data Not Found")