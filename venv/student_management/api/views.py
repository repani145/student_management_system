from django.shortcuts import render
from rest_framework.views import APIView
from rest_framework.permissions import IsAuthenticated,AllowAny
from rest_framework_simplejwt.authentication import JWTAuthentication
from rest_framework.response import Response
from . import validators
from .exceptions import SerializerError
from . import models
from authentication import models as auth_models
from . import serializers
from collections import defaultdict
import calendar
from django.core.mail import send_mail
from django.conf import settings
from django.http import FileResponse
from openpyxl import load_workbook

# Create your views here.
# ADMIN OR TEACHER CAN DO CRUD for marks
class MarksView(APIView):
    authentication_classes = [JWTAuthentication]
    permission_classes = [IsAuthenticated]

    def get(self, request):
        """
        fetch flow:
        get single student marks using roll_number or subject or exam_type
        if flag is only roll_number ->> return data by sorting on exam_type
        if roll_number + subject -->> return data by sorting on exam_type
        """
        context = {
            "success": 1,
            "message": "marks fetched successfully",
            "data": []
        }

        try:
            if str(request.user.role).upper() not in ["ADMIN", "TEACHER"]:
                raise ValueError("Only teacher or admin can only review the marks here")

            roll_number = request.query_params.get("roll_number")
            subject = request.query_params.get("subject")
            exam_type = request.query_params.get("exam_type")

            if not roll_number:
                raise ValueError("roll_number is required")

            student = auth_models.Student.objects.filter(roll_number=roll_number).first()

            if not student:
                raise ValueError(f"No student found with roll_number {roll_number}")

            queryset = models.Marks.objects.filter(student=student).order_by("exam_type")

            if subject:
                queryset = queryset.filter(subject__iexact=subject)

            if exam_type:
                queryset = queryset.filter(exam_type__iexact=exam_type)

            if not queryset.exists():
                raise ValueError("No marks records found for given filters")

            for obj in queryset:
                context["data"].append({
                    "student": student.roll_number,
                    "subject": obj.subject,
                    "exam_type": obj.exam_type,
                    "marks": obj.marks,
                    "max_marks":obj.max_marks
                })

        except Exception as e:
            context["success"] = 0
            context["message"] = str(e)

        return Response(context)

    def post(self,request):
        """
        data need to sen  in this format
        {
        "roll_number":145,
        "subject":"maths",
        "exam_type":"unit test 1",
        "marks":99,
        "max_marks":100
        }
        """
        context = {
            "success":1,
            "message":"marks added",
            "data":[]
        }
        try:
            data = request.data

            if str(request.user.role).upper() not in ['ADMIN','TEACHER']:
                raise ValueError("only Admin or Teacher can add marks")

            validator = validators.MarksValidator(data=data,context={"request":request})
            if not validator.is_valid():
                raise SerializerError(validator.errors)

            validated_data = validator.validated_data
            
            marks = models.Marks.objects.create(
                student = validator.context['student'],
                subject = validated_data['subject'],
                exam_type=validated_data['exam_type'],
                marks=validated_data['marks'],
                max_marks=validated_data['max_marks'],
                marks_added_by=request.user
            )

            context["data"] = {
                    "id": marks.id,
                    "student": marks.student.roll_number,
                    "subject": marks.subject,
                    "exam_type": marks.exam_type,
                    "marks": marks.marks,
                    "max_marks":marks.max_marks
                }

        except Exception as e:
            context['success']=0
            context['message']=str(e)        
        return Response(context)

    def put(self, request):
        """
        Update Marks:
        data need to send in this format
        {
        "roll_number":145,
        "subject":"maths",
        "exam_type":"unit test 1",
        "marks":95,
        "max_marks":100
        }
        """

        context = {
            "success": 1,
            "message": "marks updated",
            "data": []
        }

        try:
            data = request.data

            if str(request.user.role).upper() not in ['ADMIN','TEACHER']:
                raise ValueError("only Admin or Teacher can update marks")

            validator = validators.MarksValidator(
                data=data,
                context={"request": request}
            )

            if not validator.is_valid():
                raise SerializerError(validator.errors)

            validated_data = validator.validated_data

            marks = models.Marks.objects.get(
                student=validator.context['student'],
                subject=validated_data['subject'],
                exam_type=validated_data['exam_type']
            )

            marks.marks = validated_data['marks']
            marks.marks_added_by = request.user
            marks.save()

            context["data"] = {
                "id": marks.id,
                "student": marks.student.roll_number,
                "subject": marks.subject,
                "exam_type": marks.exam_type,
                "marks": marks.marks,
                "max_marks":marks.max_marks
            }

        except models.Marks.DoesNotExist:
            context["success"] = 0
            context["message"] = "Marks record not found for given subject and exam type"

        except Exception as e:
            context["success"] = 0
            context["message"] = str(e)

        return Response(context)

    def delete(self, request):
        """
        delete marks:
        data need to send in this format
        {
        "roll_number":145,
        "subject":"maths",
        "exam_type":"unit test 1"
        }
        """

        context = {
            "success": 1,
            "message": "marks deleted",
            "data": []
        }

        try:
            data = request.data

            if str(request.user.role).upper() not in ['ADMIN','TEACHER']:
                raise ValueError("only Admin or Teacher can delete marks")

            validator = validators.MarksValidator(
                data=data,
                context={"request": request}
            )

            if not validator.is_valid():
                raise SerializerError(validator.errors)

            validated_data = validator.validated_data

            marks = models.Marks.objects.get(
                student=validator.context['student'],
                subject=validated_data['subject'],
                exam_type=validated_data['exam_type']
            )

            marks.delete()

            context["data"] = {
                "student": validated_data['roll_number'],
                "subject": validated_data['subject'],
                "exam_type": validated_data['exam_type']
            }

        except models.Marks.DoesNotExist:
            context["success"] = 0
            context["message"] = "Marks record not found"

        except Exception as e:
            context["success"] = 0
            context["message"] = str(e)

        return Response(context)


# ADMIN OR TEACHER CAN DO CRUD for attendance
class AttendanceView(APIView):
    authentication_classes=[JWTAuthentication]
    permission_classes=[IsAuthenticated]

    def post(self,request):
        """
        data receive format:
                            {
                            "roll_number":"145",
                            "date":"DD-MM-YYYY",
                            "status":true,        or False
                            } 

            FOR UPDATE PREVIOUS ATTENDANCE :
                            {
                            "roll_number":"145",
                            "date":"DD-MM-YYYY",
                            "status":true,        or False
                            "is_pre_date":true
                            } 
        """

        context = {
            "success":1,
            "message":"Attendance marked successfully !",
            "data":[]
        }
        try:
            data = request.data
            update_previous_date_attendance = data.get("is_pre_date",None)
            if update_previous_date_attendance not in (True,False,None):
                raise ValueError("is_pre_type value should be a boolian value (True or False)")
            serialiser = validators.AttendanceValidator(data=data,context={"request":request})
            
            if not serialiser.is_valid():
                raise SerializerError(serialiser.errors)
            validated_data = serialiser.validated_data

            if not update_previous_date_attendance :
                # create an instance in Attendance model
                attendance = models.Attendance.objects.create(
                    student = serialiser.context['student'],
                    date=validated_data['date'],
                    status=validated_data['status'],
                    marked_by = request.user
                )
            else:
                # need to update the existing instance
                attendance = models.Attendance.objects.get(student=serialiser.context['student'],date=validated_data['date'])
                attendance.status = validated_data['status']
                attendance.marked_by=request.user
                attendance.save()
                context['message']='attendance updated successfully '

            context["data"]={
                    "roll_number" : validated_data['roll_number'],
                    "date":validated_data['date'],
                    "status":validated_data['status'],
                    "marked_by": str(request.user)
                }
                
        except Exception as e:
            context['success']=0
            context['message']=str(e)
        return Response(context)

    def delete(self, request):
        """
        delete Attendance
        data receive format:
                            {
                            "roll_number":"145",
                            "date":"DD-MM-YYYY"
                            }
        """

        context = {
            "success": 1,
            "message": "Attendance deleted successfully",
            "data": []
        }

        try:
            data = request.data
            if str(request.user.role).upper() not in ['ADMIN','TEACHER']:
                raise ValueError("only Admin or Teacher can delete attendance")

            serializer = validators.AttendanceValidatorForDelete(
                data=data,
                # context={"request": request}
            )

            if not serializer.is_valid():
                raise SerializerError(serializer.errors)

            validated_data = serializer.validated_data

            attendance = models.Attendance.objects.get(
                student=serializer.context['student'],
                date=validated_data['date']
            )

            attendance.delete()

            context["data"] = {
                "roll_number": validated_data['roll_number'],
                "date": validated_data['date']
            }

        except models.Attendance.DoesNotExist:
            context["success"] = 0
            context["message"] = "Attendance record not found"

        except Exception as e:
            context["success"] = 0
            context["message"] = str(e)

        return Response(context)



# FOR STUDENT ONLY
class StudentMarksView(APIView):
    authentication_classes = [JWTAuthentication]
    permission_classes = [IsAuthenticated]

    def get(self, request):
        """
        student marks fetch along with filter using query params

        ex: http://127.0.0.1:8000/api/single-student/?marks=90&subject=maths

        String Filters : ?subject=maths, ?exam_type=unit test 1
        Marks filters: ?marks=90, ?marks_gt=80, ?marks_gte=80, ?marks_lt=95, ?marks_lte=95
        """
        context = {
            "success": 1,
            "message": "marks fetched successfully",
            "data": []
        }

        try:
            subject = request.query_params.get("subject")
            exam_type = request.query_params.get("exam_type")
            marks = request.query_params.get("marks")
            marks_gt = request.query_params.get("marks_gt")
            marks_gte = request.query_params.get("marks_gte")
            marks_lt = request.query_params.get("marks_lt")
            marks_lte = request.query_params.get("marks_lte")

            student = auth_models.Student.objects.get(user=request.user)

            if not student:
                raise ValueError("student not found")

            queryset = models.Marks.objects.filter(student=student)

            if subject:
                queryset = queryset.filter(subject__iexact=subject)

            if exam_type:
                queryset = queryset.filter(exam_type__iexact=exam_type)

            if marks is not None:
                queryset = queryset.filter(marks=int(marks))

            if marks_gt is not None:
                queryset = queryset.filter(marks__gt=int(marks_gt))

            if marks_gte is not None:
                queryset = queryset.filter(marks__gte=int(marks_gte))

            if marks_lt is not None:
                queryset = queryset.filter(marks__lt=int(marks_lt))

            if marks_lte is not None:
                queryset = queryset.filter(marks__lte=int(marks_lte))

            if not queryset.exists():
                raise models.Marks.DoesNotExist("No marks found for given filters")

            for obj in queryset:
                context["data"].append({
                    "subject": obj.subject,
                    "exam_type": obj.exam_type,
                    "marks": obj.marks,
                    "max_marks":obj.max_marks
                })

        except Exception as e:
            context["success"] = 0
            context["message"] = str(e)

        return Response(context)

# FOR STUDENT ONLY
class StudentsAttendanceView(APIView):
    authentication_classes = [JWTAuthentication]
    permission_classes=[IsAuthenticated]
    # need to return summery 
    # monthly report filter + array of attendance monthly basis
    def get(self,request):
        """"""
        context = {
            "success":1,
            "message":"data fetched successfully!",
            "data":[]
        }
        try:
            single_month = request.query_params.get('month',None)

            student = auth_models.Student.objects.get(user=request.user)

            if not student:
                raise ValueError("student not found")
            
            queryset = models.Attendance.objects.filter(student=student)

            if not queryset.exists():
                raise ValueError("no attendance data found")
            
            if not single_month:
                monthly_summary = defaultdict(lambda: {"present": 0, "absent": 0})
                monthly_data = {}
                for obj in queryset:
                    month_name = calendar.month_abbr[obj.date.month].lower()
                    if month_name not in monthly_data.keys():
                        monthly_data[month_name] = []
                    monthly_data[month_name].append({
                        "date": obj.date,
                        "status":'present' if obj.status else 'absent'
                    })
                    if obj.status:
                        monthly_summary[month_name]["present"] += 1
                    else:
                        monthly_summary[month_name]["absent"] += 1

                context['data'] = {
                    "monthly_data":monthly_data,
                    "summery":monthly_summary
                }
            else:
                # month = 1 or 2 or 3 ... 12
                # month attendence and month summery
                month = int(single_month)
                if 1 > month > 12:
                    raise ValueError("month must be between 1 and 12")

                month_name = calendar.month_name[month]

                monthly_data = []
                summary = {"present": 0, "absent": 0}

                month_queryset = queryset.filter(date__month=month)

                for obj in month_queryset:
                    monthly_data.append({
                        "date": obj.date,
                        "status": "present" if obj.status else "absent"
                    })

                    if obj.status:
                        summary["present"] += 1
                    else:
                        summary["absent"] += 1

                context["data"] = {
                    "month": month_name,
                    "attendance": monthly_data,
                    "summary": summary
                }
        except Exception as e:
            context['success'] = 0
            context['message'] = str(e)
        
        return Response(context)



# FOR ADMIN --> USER MANAGEMENT
class ManageUsersProfile(APIView):
    authentication_classes = [JWTAuthentication]
    permission_classes = [IsAuthenticated]

    def get(self,request):
        """
        using flags:
        get admin data by username
        get teacher data by phone_number
        get student data by roll_number
        """
        context = {
            "success":1,
            "message":"user data fetched",
            "data":[]
        }

        flag = request.query_params.get("flag")
        data = request.data
        try:
            if flag=="admin":
                admin = auth_models.CustomUser.objects.filter(username=data.get("username")).first()
                if not admin:
                    raise ValueError(f"admin not found with {data.get('username')}")
                context['data']={"username":data.get("username")}
                context["message"] = f"admin {data.get('username')} data fetched"
            elif flag=="teacher":
                teacher = auth_models.Teacher.objects.filter(phone_number=data.get("phone_number")).first()
                if not teacher:
                    raise ValueError(f"No teacher data found with phone number:{data.get('phone_number')}")
                context['data']={
                    "id":teacher.id,
                    "full_name":teacher.full_name,
                    "gender":teacher.gender,
                    "phone_number":teacher.phone_number,
                    "email":teacher.email,
                    "salary":teacher.salary,
                    "joining_date":teacher.created_at.strftime("%d/%m/%Y")
                }

            elif flag=="student":
                student = auth_models.Student.objects.filter(roll_number=data.get("roll_number")).first()
                if not student:
                    raise ValueError(f"No Records found with roll number :{data.get('roll_number')}")
                context['data']={
                    "roll_number":student.roll_number,
                    "full_name":student.full_name,
                    "gender":student.gender,
                    "class":student.study_class,
                    "parent_phone_number":student.parent_phone_number,
                    "parent_email":student.parent_email
                }
                
            else:
                raise ValueError("Invalid flag")
            
        except Exception as e:
            context['success']=0
            context['message']=str(e)

        return Response(context)

    def post(self,request):
        context = {
            "success":1,
            "message":"new user profile created successsfully !",
            "data":[]
        }
        flag = request.query_params.get("flag")
        # flag = admin or teacher or student
        data = request.data
        try:
            if not str(request.user.role).upper() == "ADMIN":
                raise ValueError("Only admin can cerate the new users")

            if flag == 'admin':
                validator = validators.AdminUserValidator(data=data)
                if not validator.is_valid():
                    raise SerializerError(validator.errors)
                validated_data = validator.validated_data
                admin = auth_models.CustomUser(username=validated_data['username'],role="ADMIN",is_staff=True,is_superuser=True)
                admin.set_password(validated_data['password'])
                admin.save()
                context["message"] = f"{validated_data['username']} admin is created successsfully !"

            elif flag == "teacher":
                validator = validators.TeacherUserValidator(data=data)
                if not validator.is_valid():
                    raise SerializerError(validator.errors)

                validated_data = validator.validated_data

                user = auth_models.CustomUser(
                    role="TEACHER",
                    is_staff=True
                )
                user.set_password(validated_data['password'])
                user.save()

                teacher = auth_models.Teacher.objects.create(
                    user=user,
                    full_name=validated_data['full_name'],
                    gender=validated_data['gender'],
                    phone_number=validated_data['phone_number'],
                    email=validated_data['email'],
                    salary=validated_data['salary']
                )

                context["data"] = {
                    "id": teacher.id,
                    "full_name": teacher.full_name,
                    "phone_number": teacher.phone_number,
                    "role": "TEACHER"
                }
                context['message']=f"new teacher {validated_data['full_name']} is cerated successfully "
                
            elif flag == "student":
                validator = validators.StudentUserValidator(data=data)
                if not validator.is_valid():
                    raise SerializerError(validator.errors)

                validated_data = validator.validated_data

                user = auth_models.CustomUser(role="STUDENT")
                user.save()
                student = auth_models.Student.objects.create(
                    user=user,
                    full_name=validated_data['full_name'],
                    gender=validated_data['gender'],
                    roll_number=validated_data['roll_number'],
                    parent_email=validated_data['parent_email'],
                    parent_phone_number=validated_data['parent_phone_number'],
                    study_class=validated_data['study_class']
                )

                context["data"] = {
                    "id": student.id,
                    "full_name": student.full_name,
                    "roll_number": student.roll_number,
                    "role": "STUDENT"
                }
                context['message']=f"new Student {validated_data['full_name']} is created successfully "
                
            else:
                raise ValueError("invalid Flag entered")
        except Exception as e:
            context['success']=0
            context['message']=str(e)
        return Response(context)
    
    def put(self, request):
        context = {
            "success": 1,
            "message": "user profile updated successfully!",
            "data": []
        }

        flag = request.query_params.get("flag")
        data = request.data

        try:
            if str(request.user.role).upper() != "ADMIN":
                raise ValueError("only admin can update the users data")

            if flag == "admin":
                validator = validators.AdminUserValidator(data=data, partial=True)
                if not validator.is_valid():
                    raise SerializerError(validator.errors)

                validated_data = validator.validated_data

                username = validated_data.get("username")
                password = validated_data.get("password")

                if not username:
                    raise ValueError("username is required to update admin")

                admin = auth_models.CustomUser.objects.get(
                    username=username,
                    role="ADMIN"
                )

                if password:
                    admin.set_password(password)

                admin.save()
                context["message"] = f"admin {admin.username} updated successfully!"

            elif flag == "teacher":
                if not data.get("phone_number"):
                    raise ValueError("phone_number is required to update teacher")

                teacher = auth_models.Teacher.objects.get(phone_number=data.get("phone_number"))

                serializer = serializers.TeacherUpdateSerializer(teacher,data=data,partial=True)

                if not serializer.is_valid():
                    raise SerializerError(serializer.errors)

                serializer.save()

                context["data"] = {
                    "id": teacher.id,
                    "full_name": teacher.full_name,
                    "phone_number": teacher.phone_number,
                    "role": "TEACHER"
                }
                context["message"] = f"teacher {teacher.full_name} updated successfully!"

            elif flag == "student":
                if not data.get('roll_number'):
                    raise ValueError("need roll number to update student data")
                student = auth_models.Student.objects.get(roll_number = data.get("roll_number"))
                srialisor = serializers.StudentUpdateSerializer(student=student,data=data, partial=True)
                if not validator.is_valid():
                    raise SerializerError(validator.errors)

                srialisor.save()

                context["data"] = {
                    "id": student.id,
                    "full_name": student.full_name,
                    "roll_number": student.roll_number,
                    "role": "STUDENT"
                }
                context["message"] = f"student {student.full_name} updated successfully!"

            else:
                raise ValueError("invalid Flag entered")

        except auth_models.CustomUser.DoesNotExist:
            context["success"] = 0
            context["message"] = "Admin user not found"

        except auth_models.Teacher.DoesNotExist:
            context["success"] = 0
            context["message"] = "Teacher not found"

        except auth_models.Student.DoesNotExist:
            context["success"] = 0
            context["message"] = "Student not found"

        except Exception as e:
            context["success"] = 0
            context["message"] = str(e)

        return Response(context)

    def delete(self, request):
        context = {
            "success": 1,
            "message": "user deleted successfully!",
            "data": []
        }

        flag = request.query_params.get("flag")
        data = request.data

        try:
            if not str(request.user.role).upper() == "ADMIN":
                raise ValueError("Only admin can delete users")

            if flag == "admin":
                username = data.get("username")
                if not username:
                    raise ValueError("username is required to delete admin")

                admin = auth_models.CustomUser.objects.filter(username=username,role="ADMIN").first()
                
                if not admin:
                    raise ValueError(f"no admin existed with {username}")
                
                admin.delete()

                context["message"] = f"admin {username} deleted successfully!"

            elif flag == "teacher":
                phone_number = data.get("phone_number")
                if not phone_number:
                    raise ValueError("phone_number is required to delete teacher")

                teacher = auth_models.Teacher.objects.filter(phone_number=phone_number).first()

                if not teacher:
                    raise ValueError(f"No teacher existed with phone num :{phone_number}")
                
                teacher.user.delete()

                context["message"] = f"teacher {teacher.full_name} deleted successfully!"

            elif flag == "student":
                roll_number = data.get("roll_number")

                if not roll_number:
                    raise ValueError("roll_number is required to delete student")
            
                student = auth_models.Student.objects.filter(roll_number=roll_number).first()

                if not student:
                    raise ValueError(f"student not existed with roll number {roll_number}")
                
                student.user.delete()
                context["message"] = f"student {student.full_name} deleted successfully!"

            else:
                raise ValueError("invalid flag entered")

        except auth_models.CustomUser.DoesNotExist:
            context["success"] = 0
            context["message"] = "user not found"

        except Exception as e:
            context["success"] = 0
            context["message"] = str(e)

        return Response(context)

class UploadStudentsByExcel(APIView):
    authentication_classes = [JWTAuthentication]
    permission_classes = [IsAuthenticated]

    def post(self,request):
        "need to take file from admin and create student users"

        context = {
            'success':1,
            "messsage":'list of students created successfully',
            'data':[]
        }

        if str(request.user.role).upper() != "ADMIN":
            raise ValueError("only Admin can add the students")

        file = request.FILES.get("file")

        if not file:
            raise ValueError("student file has to be upload")
        
        try:
            workbook = load_workbook(file,read_only=True)
            sheet = workbook.active

            created_students = []
            errors = []
            last_skipped_user = None
            for index, row in enumerate(sheet.iter_rows(min_row=2, values_only=True), start=2):
                full_name, gender, roll_number,parent_email,parent_phone_number,study_class = row

                if (not full_name) or (not gender) or(not roll_number) or (not parent_email) or (not  parent_phone_number)  or (not study_class):
                    errors.append(f"Row {index}: Data is missing and skipping this row")
                    continue
                if not last_skipped_user:
                    user = auth_models.CustomUser(role="STUDENT")
                    user.save()

                try:
                    student = auth_models.Student.objects.create(
                    user=user,
                    full_name=full_name,
                    gender=gender,
                    roll_number=str(roll_number),
                    parent_email=parent_email,
                    parent_phone_number=str(parent_phone_number),
                    study_class=str(study_class)
                )
                except Exception as e:
                    errors.append(f"error: {str(e)}")
                    last_skipped_user=user
                    continue

                last_skipped_user = None

                created_students.append(roll_number)
            context['data']={
                "students_created":created_students,
                "errors":errors
            }
        except Exception as e:
            context['success']=0
            context['messsage']=str(e)
        return Response(context)


# FOR ADMIN --> FETCH ALL EXISTING USERS DATA
class ReadAllUsers(APIView):
    authentication_classes=[JWTAuthentication]
    permission_classes=[IsAuthenticated]

    def get(self,request):
        """
        flag might be only admin,teacher,student
        """
        context = {
            "success":1,
            "message":"data had fetched",
            "data":[]
        }
        
        flag = request.query_params.get("flag")

        # check requesting user is admin or not
        if not str(request.user.role).upper()=='ADMIN':
            raise ValueError("Only Admin can access the all users data")
        
        try:
            if flag=="admin":
                admins = auth_models.CustomUser.objects.all()
                if not admins:
                    raise ValueError("No admin records found")
                
                for obj in admins:
                    context["data"].append(
                        {
                            "username":obj.username,
                            "created_at":obj.created_at.strftime("%d-%m-%Y")
                        }
                    )
                context['message'] = "all admins data fetched successfully"
                
            elif flag=="teacher":
                teachers = auth_models.Teacher.objects.all()
                if not teachers:
                    raise ValueError(f"No teachers data found")
                for obj in teachers:
                    context['data'].append(
                                        {
                                    "id":obj.id,
                                    "full_name":obj.full_name,
                                    "gender":obj.gender,
                                    "phone_number":obj.phone_number,
                                    "email":obj.email,
                                    "salary":obj.salary,
                                    "joining_date":obj.created_at.strftime("%d/%m/%Y")
                                }
                              )
                context['message']="teachers data fetched successfully "

            elif flag=="student":
                students = auth_models.Student.objects.all()
                if not students:
                    raise ValueError(f"No Records found for students")
                for obj in students:
                    context['data'].append(
                                        {
                                    "roll_number":obj.roll_number,
                                    "full_name":obj.full_name,
                                    "gender":obj.gender,
                                    "class":obj.study_class,
                                    "parent_phone_number":obj.parent_phone_number,
                                    "parent_email":obj.parent_email
                                })
                context['message'] = "All students data fetched successfully"

            else:
                raise ValueError("Invalid flag")
            
        except Exception as e:
            context['success']=0
            context['message']=str(e)

        return Response(context)


## FOR ADMIN -->fetch marks, attendance with filter
class ReadMarksAttendance(APIView):
    authentication_classes = [JWTAuthentication]
    permission_classes = [IsAuthenticated]

    def get(self, request):
        """
        1.default by single flag=marks or flag=attendance
        get all students attendance(sorting by study_class and month) , marks using flags(by sorting study_class,high marks)
        
        2.add on flags :
        filters for marks can be - subject,exam_type,marks(>,<,=,>=,<=)
        filters for attendance can be - study_class, month wise(month=1), 
        """

        context = {
            "success":1,
            "message":"data fetched successfully",
            "data":[]
        }

        try:
            if not str(request.user.role).upper() == "ADMIN":
                raise ValueError("Only Admin can see all marks and attendance records")

            flag = request.query_params.get("flag")

            if not flag:
                raise ValueError("flag is required (marks or attendance)")

            if flag == "marks":
                queryset = models.Marks.objects.all().order_by("study_class","student","exam_type")

                study_class = request.query_params.get("study_class")
                subject = request.query_params.get("subject")
                exam_type = request.query_params.get("exam_type")

                marks_gt = request.query_params.get("marks_gt")
                marks_lt = request.query_params.get("marks_lt")
                marks_gte = request.query_params.get("marks_gte")
                marks_lte = request.query_params.get("marks_lte")
                marks_eq = request.query_params.get("marks_eq")

                # high level filtering
                if study_class:
                    queryset=queryset.filter(student__study_class=study_class)
                if subject:
                    queryset=queryset.filter(subject__iexact=subject)
                if exam_type:
                    queryset=queryset.filter(exam_type__iexact=exam_type)

                # filter with marks
                if marks_gt:
                    queryset = queryset.filter(marks__gt=int(marks_gt))
                if marks_lt:
                    queryset = queryset.filter(marks__lt=int(marks_lt))
                if marks_gte:
                    queryset = queryset.filter(marks__gte=int(marks_gte))
                if marks_lte:
                    queryset = queryset.filter(marks__lte=int(marks_lte))
                if marks_eq:
                    queryset = queryset.filter(marks=int(marks_eq))

                for obj in queryset.order_by("-marks"):
                    context["data"].append({
                        "student": obj.student.roll_number,
                        "study_class": obj.student.study_class,
                        "subject": obj.subject,
                        "exam_type": obj.exam_type,
                        "marks": obj.marks,
                        "max_marks":obj.max_marks
                    })

            elif flag == "attendance":
                queryset = models.Attendance.objects.all().order_by("student","date")

                study_class = request.query_params.get("study_class")
                month = request.query_params.get("month")

                if study_class:
                    queryset = queryset.filter(student__study_class=study_class)

                if month:
                    queryset = queryset.filter(date__month=int(month))

                for obj in queryset:
                    context["data"].append({
                        "student":obj.student.roll_number,
                        "study_class":obj.student.study_class,
                        "date":obj.date,
                        "status":"present" if obj.status else "absent"
                    })
            else:
                raise ValueError("Invalid flag. use only 'marks' or 'attendance' as flags")

        except Exception as e:
            context["success"] = 0
            context["message"] = str(e)

        return Response(context)


class EmailStudentReport(APIView):
    authentication_classes = [JWTAuthentication]
    permission_classes = [IsAuthenticated]

    def post(self, request):
        context = {
            "success":1,
            "message":"Report sent successfully",
            "data":[]
        }

        try:
            if str(request.user.role).upper() not in ["ADMIN", "TEACHER"]:
                raise ValueError("Only Admin or Teacher can send student reports")
            
            data = request.data

            validator = validators.SendEmailValidator(data=data)
            if not validator.is_valid():
                raise SerializerError(validator.errors)

            roll_number = request.data.get("roll_number")
            exam_type = request.data.get("exam_type")

            if not roll_number or not exam_type:
                raise ValueError("roll_number and exam_type are required")

            student = auth_models.Student.objects.filter(roll_number=roll_number).first()

            if not student:
                raise ValueError(f"student not found with given roll number {roll_number}")

            marks_queryset = models.Marks.objects.filter(student=student,exam_type__iexact=exam_type)

            if not marks_queryset.exists():
                raise ValueError("No marks found for this exam_type")

            school_name = "ABCD"
            subject = f"{school_name} - Exam Report ({exam_type})"

            message_lines = [
                f"School Name : {school_name}",
                f"Student Name : {student.full_name}",
                f"Roll Number : {student.roll_number}",
                f"Exam Type : {exam_type}",
                "",
                "Marks Details:"
            ]

            total_marks = 0
            out_of_marks = 0
            for obj in marks_queryset:
                message_lines.append(
                    f"- {obj.subject} : {obj.marks}"
                )
                total_marks+=obj.marks
                out_of_marks+=obj.max_marks

            message_lines.append("")
            message_lines.append(f"Marks Gained : {total_marks}")
            message_lines.append(f"Total OutOf Marks : {out_of_marks}")
            message_lines.append("")
            message_lines.append("Regards,")
            message_lines.append(f"{school_name} School")

            message_body = "\n".join(message_lines)

            send_mail(
                subject=subject,
                message=message_body,
                from_email=settings.DEFAULT_FROM_EMAIL,
                recipient_list=[student.parent_email],
                fail_silently=False
            )

            context["data"] = {
                "student": student.full_name,
                "roll_number": student.roll_number,
                "exam_type": exam_type,
                "parent_email": student.parent_email
            }

        except Exception as e:
            context["success"] = 0
            context["message"] = str(e)

        return Response(context)

import os
# download sample student excel file templete to up
class DownloadStudentSampleTemplate(APIView):
    permission_classes = [AllowAny]

    def get(self,request):
        context = {
            "success":1,
            "message":"student template downloades successfully",
            "data":[]
        }

        template_file_path = os.path.join(settings.MEDIA_DIR,'students_sample_template.xlsx')
        
        if not os.path.exists(template_file_path):
            context['success']=0
            context['message'] = "file not found"
            return Response(context)
        
        return FileResponse(
            open(template_file_path,'rb'),
            as_attachment=True,
            filename="student_sample_template.xlsx"
        )

