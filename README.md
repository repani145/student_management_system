------------------------------------------------------------------
FOLLOW THESE STEPS FOR LOCAL SETUP
------------------------------------------------------------------

STEP 1:
    git clone "HTTP URL"

STEP 2:
    activate the environment
    (../venv/activate)

STEP 3:
    run the server
    py student_management\manage.py runserver


This application is already stored with admin data as

username = admin
password = Admin@123

By using these admin details and by following APIs
we can create new admins, teachers, students


------------------------------------------------------------------
API CALLs
------------------------------------------------------------------


========================
USER LOGIN API
========================

Base URL:
http://127.0.0.1:8000/auth/


1) Login
------------------------

URL :
login/

METHOD :
POST


For Admin:

{
    "username": "admin",
    "password": "Admin@123"
}


For Teacher:

{
    "username": "phone_number",
    "password": "password"
}


For Student:

{
    "username": "roll_number",
    "password": "last four digits of parent phone number + roll_number"
}


Response:
After login we get access_token.
Provide that token in every API call in headers:

Authorization: Bearer <access_token>



==================================================================
STUDENT MANAGEMENT API
==================================================================

Base URL:
http://127.0.0.1:8000/api/


--------------------------------------------------
1) MARKS APIs (ADMIN / TEACHER)
--------------------------------------------------

To Get Single Student Marks
---------------------------

URL :
/marks/

METHOD :
GET

query_param:
    ?roll_number=145        (required)
    ?subject=maths
    ?exam_type=unit test 1


To Add Marks
------------

URL :
/marks/

METHOD :
POST

input data format:

{
    "roll_number": "145",
    "subject": "maths",
    "exam_type": "unit test 1",
    "marks": 99,
    "max_marks": 100
}


To Update Marks
---------------

URL :
/marks/

METHOD :
PUT

input data format:

{
    "roll_number": "145",
    "subject": "maths",
    "exam_type": "unit test 1",
    "marks": 95,
    "max_marks": 100
}


To Delete Marks
---------------

URL :
/marks/

METHOD :
DELETE

input data format:

{
    "roll_number": "145",
    "subject": "maths",
    "exam_type": "unit test 1"
}



--------------------------------------------------
2) ATTENDANCE APIs (ADMIN / TEACHER)
--------------------------------------------------

To Mark Attendance
------------------

URL :
/mark-attendance/

METHOD :
POST

input data format:

{
    "roll_number": "145",
    "date": "25-01-2026",
    "status": true
}


To Update Previous Attendance
-----------------------------

URL :
/mark-attendance/

METHOD :
POST

input data format:

{
    "roll_number": "145",
    "date": "25-01-2026",
    "status": false,
    "is_pre_date": true
}


To Delete Attendance
--------------------

URL :
/mark-attendance/

METHOD :
DELETE

input data format:

{
    "roll_number": "145",
    "date": "25-01-2026"
}



--------------------------------------------------
3) STUDENT APIs (STUDENT ONLY)
--------------------------------------------------

To View Own Marks
-----------------

URL :
/single-student/

METHOD :
GET

query_param:
    ?subject=maths
    ?exam_type=unit test 1
    ?marks=90
    ?marks_gt=80
    ?marks_gte=80
    ?marks_lt=95
    ?marks_lte=95


To View Own Attendance
----------------------

URL :
/student-attendence/

METHOD :
GET

query_param:
    ?month=1        (1 to 12)



--------------------------------------------------
4) USER MANAGEMENT (ADMIN ONLY)
--------------------------------------------------

Get Admin Data
--------------

URL :
/manage-users-profiles/

METHOD :
GET

query_param:
    ?flag=admin

input data format:

{
    "username": "admin1"
}


Get Teacher Data
----------------

query_param:
    ?flag=teacher

input data format:

{
    "phone_number": "9999999999"
}


Get Student Data
----------------

query_param:
    ?flag=student

input data format:

{
    "roll_number": "145"
}



Create Admin
------------

METHOD :
POST

query_param:
    ?flag=admin

input data format:

{
    "username": "admin1",
    "password": "123456"
}


Create Teacher
--------------

query_param:
    ?flag=teacher

input data format:

{
    "full_name": "Ravi",
    "gender": "M",
    "phone_number": "9999999999",
    "email": "ravi@gmail.com",
    "salary": 30000,
    "password": "123456"
}


Create Student
--------------

query_param:
    ?flag=student

input data format:

{
    "full_name": "Rahul",
    "gender": "M",
    "roll_number": "145",
    "parent_email": "parent@gmail.com",
    "parent_phone_number": "8888888888",
    "study_class": "10A"
}



Update Teacher
--------------

METHOD :
PUT

query_param:
    ?flag=teacher

input data format:

{
    "phone_number": "9999999999",
    "salary": 35000
}


Delete Student
--------------

METHOD :
DELETE

query_param:
    ?flag=student

input data format:

{
    "roll_number": "145"
}



--------------------------------------------------
5) UPLOAD STUDENTS BY EXCEL (ADMIN)
--------------------------------------------------

URL :
/upload-student-file/

METHOD :
POST

input data format:
multipart/form-data

file :
students.xlsx



--------------------------------------------------
6) READ ALL USERS (ADMIN)
--------------------------------------------------

URL :
/read-all-users/

METHOD :
GET

query_param:
    ?flag=admin
    ?flag=teacher
    ?flag=student



--------------------------------------------------
7) READ ALL MARKS / ATTENDANCE (ADMIN)
--------------------------------------------------

URL :
/read-all-students-data/

METHOD :
GET


Marks Filters:
--------------

query_param:
    ?flag=marks
    ?study_class=10A
    ?subject=maths
    ?exam_type=unit test 1
    ?marks_gt=80
    ?marks_lt=90
    ?marks_gte=80
    ?marks_lte=95
    ?marks_eq=85


Attendance Filters:
-------------------

query_param:
    ?flag=attendance
    ?study_class=10A
    ?month=2



--------------------------------------------------
8) EMAIL STUDENT REPORT (ADMIN / TEACHER)
--------------------------------------------------

URL :
/email-student-report/

METHOD :
POST

input data format:

{
    "roll_number": "145",
    "exam_type": "unit test 1"
}



--------------------------------------------------
9) DOWNLOAD STUDENT SAMPLE TEMPLATE
--------------------------------------------------

URL :
/download-student-sample-file/

METHOD :
GET
