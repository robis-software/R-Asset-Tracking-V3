from django.test import TestCase
from plant_management.models import PlantManagement
from django.http import HttpResponse
from django.http.response import JsonResponse
from django.shortcuts import render
from rest_framework.parsers import JsonParser
from django.views.decorators.csrf import csrf_exempt

# Create your tests here.

def PlantData(request):
    if request.method =="GET":
        print("get")
        return HttpResponse("Plant Data Get Executed",safe=False)