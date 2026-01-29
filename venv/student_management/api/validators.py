from rest_framework import serializers
from authentication import models as auth_models
from . import models

def validate_user_is_admin_or_teacher_only(user):
    if user.role not in ['ADMIN', 'TEACHER']:
        raise serializers.ValidationError("Only Admin or Teacher can add marks")
    return user

# def marks_validator(value):
#     if value < 0:
#         raise serializers.ValidationError("Marks cannot be negative")
#     if value > 100:
#         raise serializers.ValidationError("Marks cannot exceed 100.")
#     return value


class MarksValidator(serializers.Serializer):
    roll_number = serializers.IntegerField(required = True,error_messages={
        "required": "roll_number is required.","null": "roll_number cannot be null.","blank": "roll_number cannot be empty."
    })

    subject = serializers.CharField(required=True,allow_null=False,allow_blank=False,error_messages={
        "required": "Subject is required.","null": "Subject cannot be null.","blank": "Subject cannot be empty."})
    exam_type = serializers.CharField(required=True,allow_null=False,allow_blank=False,error_messages={
        "required": "exam type is required.","null": "exam type cannot be null.","blank": "exam type cannot be empty."})
    marks = serializers.IntegerField(required=True,allow_null=False,error_messages={
            "required": "Marks is required.","null": "Marks cannot be null."})
    max_marks = serializers.IntegerField(required=True,allow_null=False,error_messages={
            "required": "Max_marks is required.","null": "Max_marks cannot be null."})
    


    # def validate_student_id(self,value):
    #     try:
    #         student = auth_models.Student.get(id=value)
    #     except Exception as e:
    #         return serializers.ValidationError("student id should be existed")
    #     return student

    def validate_roll_number(self,value):
        try:
            student = auth_models.Student.objects.get(roll_number = value)
        except Exception as e:
            raise serializers.ValidationError("Student data not found in Recods")
        self.context['student'] = student
        return value
    
    def validate(self, attrs):
        # request = self.context.get('request')
        # validate_user_is_admin_or_teacher_only(request.user) # TO ADD THE MARKS
        student = self.context['student']
        subject = attrs.get('subject')
        exam_type = attrs.get("exam_type")

        marks = attrs.get('marks')
        max_marks = attrs.get("max_marks")

        if marks<0:
            raise serializers.ValidationError("marks can't be negetive")
        if max_marks<0:
            raise serializers.ValidationError("max_marks can't be negetive")
        if max_marks<marks:
            raise serializers.ValidationError("marks shuld be lessthan max_marks")
        
        # check to avoid duplicate entry
        if models.Marks.objects.filter(student=student,subject=subject,exam_type=exam_type).exists():
            raise serializers.ValidationError("Marks for this subject already exist for the student.")

        return attrs


from datetime import datetime,date

present_date = datetime.now().strftime("%d-%m-%Y")

class AttendanceValidator(serializers.Serializer):
    roll_number = serializers.IntegerField(required = True,error_messages={
        "required": "roll_number is required.","null": "roll_number cannot be null.","blank": "roll_number cannot be empty."
    })

    date = serializers.DateField(required = True,input_formats=["%d-%m-%Y"], allow_null=False,error_messages={
        "required":"date is required","null":"date can't be null","blank":"date can't be empty"
    })

    status = serializers.BooleanField(required = True, allow_null=False,error_messages={
        "required":"attendence status is required","null":"attendance status can't be null","blank":"attendance status can't be empty"
    })

    def validate_roll_number(self,value):
        try:
            student = auth_models.Student.objects.get(roll_number = value)
        except Exception as e:
            raise serializers.ValidationError("Student data not found in Recods")
        self.context['student'] = student
        return value
    
    def validate(self, attrs):
        request = self.context.get('request')
        user = request.user

        if user.role not in ['ADMIN',"TEACHER"]:
            raise serializers.ValidationError("only ADMIN or TEACHER CAN MARK THE ATTENDANCE")
        
        attendance_date = attrs['date']
        if attendance_date > date.today():
            raise serializers.ValidationError("FUTURE attendance can't markable")

        return attrs

class AttendanceValidatorForDelete(serializers.Serializer):
    roll_number = serializers.IntegerField(required = True,error_messages={
        "required": "roll_number is required.","null": "roll_number cannot be null.","blank": "roll_number cannot be empty."
    })

    date = serializers.DateField(required = True,input_formats=["%d-%m-%Y"], allow_null=False,error_messages={
        "required":"date is required","null":"date can't be null","blank":"date can't be empty"
    })

    def validate_roll_number(self,value):
        try:
            student = auth_models.Student.objects.get(roll_number = value)
        except Exception as e:
            raise serializers.ValidationError("Student data not found in Recods")
        self.context['student'] = student
        return value
    
    def validate(self, attrs):
        # request = self.context.get('request')
        # user = request.user

        # if user.role not in ['ADMIN',"TEACHER"]:
        #     raise serializers.ValidationError("only ADMIN or TEACHER CAN MARK THE ATTENDANCE")
        
        attendance_date = attrs['date']
        if attendance_date > date.today():
            raise serializers.ValidationError("FUTURE attendance can't markable")

        return attrs

class AdminUserValidator(serializers.Serializer):
    username = serializers.CharField(required=True,allow_null=False,allow_blank=False,error_messages={
        "required": "username is required.","null": "username cannot be null.","blank": "username cannot be empty."})
    password = serializers.CharField(required=True,allow_null=False,allow_blank=False,error_messages={
        "required": "password is required.","null": "password cannot be null.","blank": "password cannot be empty."})


class TeacherUserValidator(serializers.Serializer):
    full_name = serializers.CharField(required=True, allow_blank=False,error_messages={
        "required": "full_name is required.","null": "full_name cannot be null.","blank": "full_name cannot be empty."
    })
    gender = serializers.ChoiceField(choices=['male', 'female', 'other'],error_messages={
        "required":"gender can't be empty","null":"gender can't be null","blank":"gender can't be blank"
    })
    phone_number = serializers.CharField(required=True,error_messages={
        "required": "phone_number is required.","null": "phone_number cannot be null.","blank": "phone_number cannot be empty."
    })
    email = serializers.EmailField(required=True,error_messages={
        "required": "email is required.","null": "email cannot be null.","blank": "email cannot be empty."
    })
    salary = serializers.DecimalField(max_digits=10, decimal_places=2,error_messages={
        "required":"salary is required","null":"salary can't be null","blank":"salary can't be blank"
    })
    password = serializers.CharField(required=True,allow_blank=False,write_only=True,error_messages={
        "required": "password is required.","null": "password cannot be null.","blank": "password cannot be empty."
    })

class StudentUserValidator(serializers.Serializer):
    full_name = serializers.CharField(required=True, allow_blank=False,error_messages={
        "required": "full_name is required.","null": "full_name cannot be null.","blank": "full_name cannot be empty."
    })
    gender = serializers.ChoiceField(choices=['male', 'female', 'other'],error_messages={
        "required":"gender can't be empty","null":"gender can't be null","blank":"gender can't be blank"
    })
    roll_number = serializers.CharField(required=True, allow_blank=False,error_messages={
        "required": "roll_number is required.","null": "roll_number cannot be null.","blank": "roll_number cannot be empty."
    })
    parent_email = serializers.EmailField(required=True,error_messages={
        "required": "parent_email is required.","null": "parent_email cannot be null.","blank": "parent_email cannot be empty."
    })
    parent_phone_number = serializers.CharField(required=True, allow_blank=False,error_messages={
        "required": "parent_phone_number is required.","null": "parent_phone_number cannot be null.","blank": "parent_phone_number cannot be empty."
    })
    study_class = serializers.CharField(required=True, allow_blank=False,error_messages={
        "required": "study_class is required.","null": "study_class cannot be null.","blank": "study_class cannot be empty."
    })


class SendEmailValidator(serializers.Serializer):
    roll_number = serializers.IntegerField(required = True,error_messages={
        "required": "roll_number is required.","null": "roll_number cannot be null.","blank": "roll_number cannot be empty."
    })
    exam_type = serializers.CharField(required=True,allow_null=False,allow_blank=False,error_messages={
        "required": "exam type is required.","null": "exam type cannot be null.","blank": "exam type cannot be empty."})
