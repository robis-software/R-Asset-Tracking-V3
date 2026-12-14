from django.http.response import JsonResponse
from django.shortcuts import render
from rest_framework.parsers import JSONParser
from user_management.models import AddUser
from plant_management.models import PlantManagement
from django.views.decorators.csrf import csrf_exempt
from django.contrib.sessions.backends.db import SessionStore  # For session handling
import uuid

@csrf_exempt
@csrf_exempt
def validateuser(request):
    if request.method == "POST":
        lgndata = JSONParser().parse(request)
        email = lgndata["email"]
        pwd = lgndata["password"]

        usrdata = AddUser.objects.filter(udemail=email).values()
        if usrdata.exists():
            for s in usrdata:
                if s["udpassword"] == pwd:
                    # Invalidate old session if it exists
                    old_session_key = s["udsession_id"]
                    if old_session_key:
                        try:
                            session = SessionStore(session_key=old_session_key)
                            session.delete()  # Invalidate the old session
                        except:
                            pass  # If session doesn't exist or can't be deleted, ignore

                    # Generate new session ID
                    session = SessionStore()
                    session['email'] = email
                    session['username'] = s["udusername"]
                    session.save()  # Save the session to the database

                    # Update session ID in AddUser
                    AddUser.objects.filter(udemail=email).update(udsession_id=session.session_key)

                    # Retrieve plant data
                    plantname = ""
                    plntdata = PlantManagement.objects.filter(pmid=s["udplantname_id"]).values()
                    for i in plntdata:
                        plantname = i["pmcompanyname"]

                    userlogin = s["udusername"]
                    emailval = s["udemail"]
                    firstname = s["udfirstName"]
                    lastname = s["udlastName"]
                    address1 = s["udaddress1"]
                    address2 = s["udaddress2"]
                    udtype = s["udtype"]
                    langval = s["udlanguage"]
                    plant = s["udplantname_id"]

                    return JsonResponse({
                        "validationstring": "Email ID and Password matches",
                        "plantname": plantname,
                        "username": userlogin,
                        "emailid": emailval,
                        "firstname": firstname,
                        "lastname": lastname,
                        "address1": address1,
                        "address2": address2,
                        "type": udtype,
                        "language": langval,
                        "plant" : plant,
                        "session_id": session.session_key  # Include session ID in the response
                    }, safe=False)

                else:
                    return JsonResponse("Username and Password doesn't match", safe=False)

        else:
            return JsonResponse("Email ID doesn't exist", safe=False)
