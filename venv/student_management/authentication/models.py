from django.db import models
from django.contrib.auth.models import AbstractBaseUser,BaseUserManager,PermissionsMixin

class CustomUserManager(BaseUserManager):
    def create_user(self, username, password=None, role='STUDENT', **extra_fields):
        if not username:
            raise ValueError("Username is required")

        if password is None:
            raise ValueError("Password is required")

        user = self.model(username=username, role=role, **extra_fields)
        # if role=="STUDENT":
        #     # password = parent_phone_number[-4:] + roll_number
        #     parent_phone_number = extra_fields.get("parent_phone_number")
        #     roll_number = extra_fields.get("roll_number")
        #     password = parent_phone_number[-4:] + roll_number
        user.set_password(password)
        user.save(using=self._db)
        return user

    def create_superuser(self, username, password, **extra_fields):
        user = self.create_user(
            username=username,
            password=password,
            role='ADMIN',
            **extra_fields
        )
        user.is_staff = True
        user.is_superuser = True
        user.save(using=self._db)
        return user
  

class CommonModel(models.Model):
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    class Meta:
        abstract = True

class CustomUser(CommonModel, AbstractBaseUser, PermissionsMixin):
    ROLE_CHOICES = (
        ('STUDENT', 'Student'),
        ('TEACHER', 'Teacher'),
        ('ADMIN', 'Admin'),
    )

    username = models.CharField(max_length=50, unique=True)
    role = models.CharField(max_length=10, choices=ROLE_CHOICES)

    is_active = models.BooleanField(default=True)
    is_staff = models.BooleanField(default=False)

    objects = CustomUserManager()

    USERNAME_FIELD = 'username'

    def __str__(self):
        return f"{self.username} ({self.role})"


class Teacher(CommonModel):
    GENDER_CHOICES = (
        ('male', "Male"),
        ('female', "Female"),
        ('other', "Other"),
    )
    user = models.OneToOneField(CustomUser,on_delete=models.CASCADE,related_name='teacher_profile',null=True,blank=True)
    full_name = models.CharField(max_length=100)
    gender = models.CharField(max_length=10,choices=GENDER_CHOICES)
    phone_number = models.CharField(max_length=15, unique=True)
    email = models.EmailField(unique=True)
    salary = models.DecimalField(max_digits=10, decimal_places=2)

    def save(self, *args, **kwargs):
        if self.user:
            self.user.username = self.phone_number
            self.user.role = 'TEACHER'
            self.user.is_staff = True
            self.user.save(update_fields=['username', 'role', 'is_staff'])
        super().save(*args, **kwargs)

class Student(CommonModel):
    GENDER_CHOICES = (
        ('male', "Male"),
        ('female', "Female"),
        ('other', "Other"),
    )
    user = models.OneToOneField(CustomUser,on_delete=models.CASCADE,related_name='student_profile',null=True,blank=True)
    full_name = models.CharField(max_length=100)
    gender = models.CharField(max_length=10, choices=GENDER_CHOICES)
    roll_number = models.CharField(max_length=20, unique=True)
    parent_email = models.EmailField(unique=True)
    parent_phone_number = models.CharField(max_length=15)
    study_class = models.CharField(max_length=20)

    def save(self, *args, **kwargs):
        if self.user:
            self.user.username = self.roll_number
            self.user.role = 'STUDENT'

            if not self.user.password:
                default_password = (
                    self.parent_phone_number[-4:] + self.roll_number
                )
                self.user.set_password(default_password)

            self.user.save(update_fields=['username', 'role', 'password'])

        super().save(*args, **kwargs)
        
    def __str__(self):
        return f"{self.full_name} - {self.roll_number}"
