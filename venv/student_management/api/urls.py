from django.urls import path
from . import views

urlpatterns= [
    # **teacher or admin** can add,update,delete marks,student-attendance
    path('marks/',views.MarksView.as_view(),name='marks'),
    path('mark-attendance/',views.AttendanceView.as_view(),name='mark-attendance'),

    # data fetch by student only
    path("single-student/",views.StudentMarksView.as_view(),name='single-student'),
    path('student-attendence/',views.StudentsAttendanceView.as_view(),name='student-attendence'),

    # admin ONLY
    # using flags - admins, teachers, students  (CRUD) - manage or read single user
    path("manage-users-profiles/",views.ManageUsersProfile.as_view(),name='manage-users-profiles'),
    # cRud - read all users using flags - all admins, all teachers, all students(with filters like  class)
    path("read-all-users/",views.ReadAllUsers.as_view(),name="read-all-users"),
    path("read-all-students-data/",views.ReadMarksAttendance.as_view(),name="read-all-students-data"),

    # email student report
    path("email-student-report/",views.EmailStudentReport.as_view(),name="email-student-report"),

    # download student sample template
    path("download-student-sample-file/",views.DownloadStudentSampleTemplate.as_view(),name=('sample-template')),
    path('upload-student-file/',views.UploadStudentsByExcel.as_view(),name='upload-student-file')
]
