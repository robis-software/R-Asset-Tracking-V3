from user_management.models import AddUser
from rest_framework import serializers

class UserManagementDbSerializer(serializers.ModelSerializer):
    class Meta:
        model = AddUser
        fields = ['udid',
                  'udusercode',
                  'udusername',
                  'udtype',
                  'udfirstName',
                  'udlastName',
                  'udemail',
                  'udpassword',
                  'udconfirmpassword',
                  'udaddress1',
                  'udaddress2',
                  'udplantname',
                  'udlanguage'
                  ]
        depth = 1