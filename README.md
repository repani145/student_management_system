------------------------------------------------------------------ FOLLOW THESE STEPS FOR LOCAL SETUP -----------------------------------------------------
STEP1:
    gilt clone "HTTP URL"
STEP2:
    activete the environment (../venv/activate)
STEP3:
    run the server (py student_management\manage.py runserver)

This application is already Stored with admin data as

username = 'admin'
password = 'Admin@123'

by using these admin details and by floowing APIs we can create new admins, teachers, students

----------------------------------------------------------------------------- API CALLs ----------------------------------------------------------------------

USER LOGIN API

Base URL: [http://127.0.0.1:8000/auth/]

1. Login
URL : "login/"
METHOD : POST
input data format:
for admin :-
{
	"usename":"admin",
	"password":"Admin@123"
}
for Student:-
{
	"username":"phone_number",
	"password":"password"
}
for Student:-
{
	"username":"roll_number",
	"password":"last four digits of parent phone num + roll_number"
}

Response: After login we get access_token and provide that token in every api call as per the menstioned User/Role in below All APIs

STUDENT MANAGEMENT API

Base URL: [http://127.0.0.1:8000/api/]

1. MARKS APIs (ADMIN / TEACHER)
---
* TO get single student marks using roll_number
URL : '/marks/'
METHOD : GET
query_param:
?roll_number=145   (required)
?subject=maths
?exam_type=unit test 1

---
* To add marks of a Student
URL : '/marks/'
METHOD : POST
input data format :
{
"roll_number": "145",
"subject": "maths",
"exam_type": "unit test 1",
"marks": 99,
"max_marks": 100
}

---
* To Update Marks of a Student
URL : '/marks/'
METHOD : PUT
input data format :
{
"roll_number": "145",
"subject": "maths",
"exam_type": "unit test 1",
"marks": 95,
"max_marks": 100
}

---
* To Delete Student Marks
URL : '/marks/'
METHOD : DELETE
input data format :
{
"roll_number": "145",
"subject": "maths",
"exam_type": "unit test 1"
}

---

2. ATTENDANCE APIs (ADMIN / TEACHER)

---
* To Mark Student Attendance
URL : '/mark-attendance/'
METHOD : POST (create)
input data format :
{
"roll_number": "145",
"date": "25-01-2026",
"status": true
}

---
* To Update or Correct Student Attendance
URL : '/mark-attendance/'
METHOD : POST (update previous date)
input data format :
{
"roll_number": "145",
"date": "25-01-2026",
"status": false,
"is_pre_date": true       #if want to update
}

---
* To Delete an Attendance Record
URL : '/mark-attendance/'
METHOD : DELETE
input data format :
{
"roll_number": "145",
"date": "25-01-2026"
}

---
3. STUDENT APIs (STUDENT ONLY)
---
* To See his(student) own Marks
URL : '/student-marks/'
METHOD : GET
query_param:
?subject=maths
?exam_type=unit_test_1
?marks=90
?marks_gt=80
?marks_gte=80
?marks_lt=95
?marks_lte=95

---
* To see his(student) own Attendance
URL : '/student-attendence/'
METHOD : GET
input data format : None
query_param:
?month=1   (1 to 12)

---
4. USER MANAGEMENT (ADMIN ONLY)
---
* To See Single Admin Data
URL : '/manage-users-profiles/?flag=admin'
METHOD : GET
input data format :
{
"username": "admin1"
}
query_param:
?flag=admin

---
* To See Single Teacher Data
URL : '/manage-users-profiles/?flag=teacher'
METHOD : GET
input data format :
{
"phone_number": "9999999999"
}
query_param:
?flag=teacher

---
* To see Single Student Data
URL : '/manage-users-profiles/?flag=student'
METHOD : GET
input data format :
{
"roll_number": "145"
}
query_param:
?flag=student

---

* To Create New Admin
URL : '/manage-users-profiles/?flag=admin'
METHOD : POST
input data format :
{
"username": "admin1",
"password": "123456"
}
query_param:
?flag=admin

---

* To Create New Teacher
URL : '/manage-users-profiles/?flag=teacher'
METHOD : POST
input data format :
{
"full_name": "Ravi",
"gender": "M",
"phone_number": "9999999999",
"email": "ravi@gmail.com",
"salary": 30000,
"password": "123456"
}
query_param:
?flag=teacher

---
* To Create New Sudent
URL : '/manage-users-profiles/?flag=student'
METHOD : POST
input data format :
{
"full_name": "Rahul",
"gender": "M",
"roll_number": "145",
"parent_email": "[parent@gmail.com](mailto:parent@gmail.com)",
"parent_phone_number": "8888888888",
"study_class": "10A"
}
query_param:
?flag=student

---

* To Update Teacher Data
URL : '/manage-users-profiles/?flag=teacher'
METHOD : PUT
input data format :
{
"phone_number": "9999999999",  (required)
"salary": 35000
}
query_param:
?flag=teacher

---

* To Update Student Data
URL : '/manage-users-profiles/?flag=student'
METHOD : PUT
input data format :
{
"roll_number":145,  (required)
""
}
query_param:
?flag=student

---
* To Delete admin Data
URL : '/manage-users-profiles/?flag=admin'
METHOD : DELETE
input data format :
{
"username":""
}
query_param:
?flag=admin

---
* To Delete Teacher Data
URL : '/manage-users-profiles/?flag=teacher'
METHOD : DELETE
input data format :
{
"phone_number":999999999
}
query_param:
?flag=teacher

---
* To Delete Student Data
URL : '/manage-users-profiles/?flag=student'
METHOD : DELETE
input data format :
{
"roll_number": "145"
}
query_param:
?flag=student

---
5. UPLOAD STUDENTS BY EXCEL (ADMIN)
---
* Add More Students Using excel
URL : '/upload-student-file/'
METHOD : POST
input data format : multipart/form-data
file : students.xlsx
query_param:
None

---
6. READ ALL USERS (ADMIN)
---
* To Fetch All Users(admin or teacher or student)
URL : '/read-all-users/'
METHOD : GET
input data format : None
query_param:
?flag=admin
?flag=teacher
?flag=student

---
7. READ ALL MARKS / ATTENDANCE (ADMIN)
---
* To Fetch Students Data (flag marks or attendance)
URL : '/read-all-students-data/'
METHOD : GET

query_param (marks):
?flag=marks
?study_class=10A
?subject=maths
?exam_type=unit test 1
?marks_gt=80
?marks_lt=90
?marks_gte=80
?marks_lte=95
?marks_eq=85

query_param (attendance):
?flag=attendance
?study_class=10A
?month=2

---
8. EMAIL STUDENT REPORT (ADMIN / TEACHER)
---
* To Send Email To a Single Student Parent email
URL : '/email-student-report/'
METHOD : POST
input data format :
{
"roll_number": "145",
"exam_type": "unit test 1"
}

---
9. DOWNLOAD STUDENT SAMPLE TEMPLATE
---
* Download this Student Template and fill students data and Upload (5. URL : '/upload-student-file/')
URL : '/download-student-sample-file/'
METHOD : GET

