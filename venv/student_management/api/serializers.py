from rest_framework import serializers
from authentication import models as auth_models

class StudentUpdateSerializer(serializers.ModelSerializer):
    class Meta:
        model = auth_models.Student
        fields = ["full_name","gender","parent_email","parent_phone_number","study_class"]

class TeacherUpdateSerializer(serializers.ModelSerializer):
    password = serializers.CharField(write_only=True,required=False,allow_blank=False)

    class Meta:
        model = auth_models.Teacher
        fields = ["full_name","gender","email","salary","password"]

    def update(self, instance, validated_data):
        password = validated_data.pop("password", None)
        if password:
            instance.user.set_password(password)
            instance.user.save(update_fields=["password"])

        for attr, value in validated_data.items():
            setattr(instance, attr, value)

        instance.save()
        return instance
