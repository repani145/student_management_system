from django.contrib import admin
from . models import CustomUser,Student,Teacher
# Register your models here.
admin.site.register(CustomUser)
# admin.site.register(models.Teacher)
# admin.site.register(Student)

@admin.register(Teacher)
class TeacherAdmin(admin.ModelAdmin):
    list_display = ('full_name', 'phone_number', 'email')

    exclude = ('user',)

    def save_model(self, request, obj, form, change):
        if not obj.user:
            user = CustomUser.objects.create_user(
                username=obj.phone_number,
                password=obj.phone_number[-4:],
                role='TEACHER'
            )
            user.is_staff = True
            user.save()
            obj.user = user

        super().save_model(request, obj, form, change)

@admin.register(Student)
class StudentAdmin(admin.ModelAdmin):
    list_display = ("full_name",'gender','roll_number','parent_email','parent_phone_number','study_class')
    exclude = ('user',)

    def save_model(self, request, obj, form, change):
        if not obj.user:
            user = CustomUser.objects.create_user(
                username=obj.roll_number,
                password=str(obj.parent_phone_number[-4:])+ str(obj.roll_number),
                role='TEACHER'
            )
            user.save()
            obj.user = user

        super().save_model(request, obj, form, change)