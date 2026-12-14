from rest_framework import serializers
from rest_framework.exceptions import MethodNotAllowed
from workflow_dashboard.models import WorkflowModel, TicketModel

#################### Workflow Serializer ########################
class WorkflowSerializer(serializers.ModelSerializer):
    class Meta:
        model = WorkflowModel
        fields = ['wfid',
                  'wfeventcode',
                  'wfeventname',
                #   'wfeventgroup',
                  'wfresetinterval',
                #   'wfpriority',
                #   'wfactive',
                  'wfdescription',
                #   'wfalertmessage',
                #   'wfcorrectmessage',
                  'wfcreatedon',
                  'wfcreatedby',
                  'wfmodifiedon',
                  'wfmodifiedby',
                #   'sstatus',
                #   'scondition',
                #   'sclassification',
                #   'scategory',
                #   'sitem',
                #   'wfdays',
                #   'wfmins',
                #   'wfhrs',
                  'atoemail',
                #   'accmail',
                  'asubject',
                  'apriority',
                  'amessage',
                  'stime',
                  'schedule_days',
                  'wfplantname'
                #   'rmeacht',
                #   'wftype',
                  ]
        depth=5

########### Ticket Management Serializer #####################
class TicketSerializer(serializers.ModelSerializer):
   class Meta:
       model = TicketModel
       fields = "__all__"
       depth  = 5