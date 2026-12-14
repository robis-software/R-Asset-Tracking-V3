from django.http import HttpResponse
from django.http.response import JsonResponse
from django.shortcuts import render
from django.views.decorators.csrf import csrf_exempt
from plant_management.models import PlantManagement
from user_management.models import AddUser
from user_management.serializers import UserManagementDbSerializer
from rest_framework.parsers import JSONParser
from rest_framework import viewsets
from rest_framework.response import Response
import json
from user_management.models import AddUser
from email.mime.multipart import MIMEMultipart
from email.mime.text import MIMEText
from email.mime.base import MIMEBase
import smtplib
import random
from rest_framework import status


class UserViewset(viewsets.ModelViewSet):
    serializer_class = UserManagementDbSerializer

    def get_queryset(self):
        usermgmt = AddUser.objects.all().order_by('-udid')
        return usermgmt

    def create(self,request, *args, **kwargs):
        userdata = request.data
        plntname=request.GET['plantname']
        usercode = userdata["udusercode"]
        if AddUser.objects.filter(udemail = userdata["udemail"]).exists():
            return Response("Email ID is Already Exsists", status=status.HTTP_404_NOT_FOUND)
        else:
            getrow = AddUser.objects.all().order_by('udusercode')
            count=0
            for s in getrow:
                # print(s.udusercode)
                if usercode == s.udusercode:
                    count=count+1
                    break
            if count == 0:
                savedata = AddUser.objects.create(udusercode=userdata["udusercode"],udusername=userdata["udusername"]
                                                ,udtype=userdata["udtype"],udfirstName=userdata["udfirstName"]
                                                ,udlastName=userdata["udlastName"],udemail=userdata["udemail"]
                                                ,udpassword=userdata["udpassword"],udconfirmpassword=userdata["udconfirmpassword"]
                                                ,udaddress1=userdata["udaddress1"],udaddress2=userdata["udaddress2"]
                                                ,udlanguage=userdata["udlanguage"],udplantname=PlantManagement.objects.get(pmcompanyname=plntname))
                savedata.save()
                serializer = UserManagementDbSerializer(savedata)

                return Response(serializer.data)
            else:
                return Response("Data Already Exists")
    
    def put(self, request):
        plntname=request.GET["plantname"]
        # plntname = request.query_params["plantname"]
        data = request.data
            # Check if email exists excluding the current row
        if AddUser.objects.filter(udemail=data["udemail"]).exclude(udusercode=data["udusercode"]).exists():
            return Response("Email ID is Already Exists", status=status.HTTP_404_NOT_FOUND)

        # Get the row to update using the code
        try:
            updaterow = AddUser.objects.get(udusercode=data["udusercode"])
        except AddUser.DoesNotExist:
            return Response("User not found", status=status.HTTP_404_NOT_FOUND)

        # if AddUser.objects.filter(udemail = data["udemail"]).exists():
        #     return Response("Email ID is Already Exsists", status=status.HTTP_404_NOT_FOUND)
        #GETTING THE ROW TO UPDATE USING THE CODE
        updaterow = AddUser.objects.get(udusercode=data["udusercode"])
        #CHANGING THE DATA'S IN THE ROW
        updaterow.udusername = data["udusername"]
        updaterow.udplantname = PlantManagement.objects.get(pmcompanyname=plntname)
        updaterow.udtype = data["udtype"]
        updaterow.udfirstName = data["udfirstName"]
        updaterow.udlastName = data["udlastName"]
        updaterow.udemail = data["udemail"]
        updaterow.udpassword = data["udpassword"]
        updaterow.udconfirmpassword = data["udconfirmpassword"]
        updaterow.udaddress1 = data["udaddress1"]
        updaterow.udaddress2 = data["udaddress2"]
        updaterow.udlanguage = data["udlanguage"]
    
        #SAVING THE CHANGED ROW TO THE DATABASE
        updaterow.save()
        #RETURNING THE SAVED DATA AS A JSON RESPONSE
        serializer = UserManagementDbSerializer(updaterow)
        return Response(serializer.data)
    
    def delete(self, request):
        plntname=request.GET["plantname"]
        data = request.data
        updaterow = AddUser.objects.filter(udusercode = data['code']).delete()
        return Response("Data Successfully Deleted")
    
@csrf_exempt
def EmailReset(request):
    if request.method == 'POST':
        plntname = request.GET["plantname"]
        plantrow = PlantManagement.objects.get(pmcompanyname=plntname)
        plantid=plantrow.pmid
        # data = json.loads(request.body)
        data = request.body.decode("utf-8")
        # email_id = data['fp_mailid']
        email_id = data
        print(email_id)
        users = AddUser.objects.filter(udemail=email_id)
        UserExist=AddUser.objects.filter(udemail=email_id).exists()
        # print(users)
        if UserExist:
            password=random.randrange(5,1000000000000,56)
            AddUser.objects.filter(udemail=email_id).update(udresetpass=password)
            resp_data = "Reset password mailed to your User EMail"
            mailto = str(email_id)
            sub = "R-Asset Tracking Password Reset Link"
            body = '''
                Dear User,
                <br>
                You have been requested for password reset. Kindly click the below link to reset your password
                <br>
                Click <a href="http://localhost:4200/#/reset_password">here </a> to reset the password.<br>
                New Password:<b>'''+ str(password) + ''' </b>  
                <br>
                <br>
                Regards,<br>
                R-Asset Tracking Team.<br>'''
            msg = MIMEMultipart('alternative')
            msg['Subject'] = sub
            msg['From'] = "R-Asset Tracking <no-reply@r-assettracking.com>"
            msg['To'] = mailto
            part2 = MIMEText(body, 'html')
            msg.attach(part2)
            message = """From: R-Asset Tracking Team
                        To: """+ mailto +""";
                        Subject: """+ sub +"""
                        """+ body +""".
                      """
            # print("Hi")
            smtpObj = smtplib.SMTP('smtp.int.motherson.com',25)
            smtpObj.sendmail('ntpdpmt1@int.motherson.com',mailto,msg.as_string())    
            smtpObj.quit() 


        else:
            resp_data = "User does not exists"
        return JsonResponse(resp_data,safe=False)

@csrf_exempt
def PasswdVerify(request):
    if request.method == 'POST':
        plntname = request.GET["plantname"]
        plantrow = PlantManagement.objects.get(pmcompanyname=plntname)
        plantid=plantrow.pmid
        data = json.loads(request.body)
        email_id= data['rp_mailid']
        reset_key = data['rp_key']
        reset_pass = data['rp_pass']
        user = AddUser.objects.filter(udemail=email_id).exists
        if user:
            passwd = AddUser.objects.filter(udemail=email_id).values('udresetpass')
            check_pass=passwd[0]['udresetpass']
            if check_pass==reset_key:
                passwd = AddUser.objects.filter(udresetpass=check_pass).update(udpassword=reset_pass,udconfirmpassword=reset_pass)
                return JsonResponse("Password has been successfully reset",safe=False)
            else:
                return JsonResponse("Reset Key does not match",safe=False)
            