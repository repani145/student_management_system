from rest_framework import serializers

class UserLoginValidator(serializers.Serializer):
    username = serializers.CharField(required=True,allow_null=False,allow_blank=False,error_messages={
        "required":"username is required field",
        "null":"username can't be null",
        "blank":"username can't be empty"
    })

    password = password = serializers.CharField(required=True, allow_null=False, allow_blank=False, error_messages={
        'required': 'Password is required field',
        'null': 'password cannot be null',
        'blank': 'Password field cannot be empty'
    })
