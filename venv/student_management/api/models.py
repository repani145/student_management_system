from django.db import models
from authentication import models as auth_models
from datetime import datetime
from django.utils import timezone

# Create your models here.
class CommonModel(models.Model):
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    class Meta:
        abstract = True


class Marks(CommonModel):
    student = models.ForeignKey(auth_models.Student, on_delete=models.CASCADE)
    subject = models.CharField(max_length=50,null=False,blank=False)
    exam_type = models.CharField(max_length=20,null=False,blank=False)
    marks = models.PositiveIntegerField()
    max_marks = models.PositiveIntegerField()
    marks_added_by = models.ForeignKey(auth_models.CustomUser,on_delete=models.CASCADE,null=True,blank=True)
    
    class Meta:
        unique_together = ('student', 'subject', 'exam_type')

    def clean(self):
        if self.marks_added_by.role not in ['ADMIN','TEACHER']:
            raise ValueError("only Teacher or Admin can only add Marks")

class Attendance(CommonModel):
    student = models.ForeignKey(auth_models.Student, on_delete=models.CASCADE,null=False,blank=False)
    date = models.DateField(default=timezone.now)
    status = models.BooleanField()
    marked_by = models.ForeignKey(auth_models.CustomUser,on_delete=models.CASCADE,null=True,blank=True)
    
    class Meta:
        unique_together = ('student', 'date')
    
    def clean(self):
        if self.marks_added_by.role not in ['ADMIN','TEACHER']:
            raise ValueError("only Teacher or Admin can only add Marks")

