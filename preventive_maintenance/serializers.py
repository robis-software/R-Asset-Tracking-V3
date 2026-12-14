from django.db import models
from rest_framework import serializers
from preventive_maintenance.models import PreventiveModel
from preventive_maintenance.models import TicketModel, RepairModel

class PreventiveSerializer(serializers.ModelSerializer):
    class Meta:
        model=PreventiveModel
        fields=[
                'pmt_id',
                'pmt_code',
                'pmt_tomail',
                'pmt_ccmail',
                'pmt_approvermail',
                'pmt_subject',
                'pmt_priority',
                'pmt_message',
                'pmt_plant'
                ]
        depth=1

class TicketSerializer(serializers.ModelSerializer):
    class Meta:
        model = TicketModel
        fields=[
                'tkt_id',
                'tkt_gatewayname',
                'tkt_ticketcode',
                'tkt_description',
                'tkt_ticketstatus',
                'tkt_issuedatetime',
                'tkt_remarks'
        ]
        depth=1

class RepairSerializer(serializers.ModelSerializer):
        class Meta:
                model = RepairModel
                fields=[
                        'pmtype',
                        'rpr_id',
                        'rpr_estimate',
                        'rpr_executedby',
                        'rpr_excutedcost',
                        'rpr_executedon',
                        'rpr_item',
                        'rpr_location',
                        'rpr_notes',
                        'rpr_planon',
                        'rpr_status',
                        'rpr_type',
                        'rpr_plant'
                ]