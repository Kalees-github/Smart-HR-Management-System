from django.db import models
from django.contrib.auth.models import AbstractUser
from django.conf import settings
import numpy as np
from django.contrib.auth.hashers import make_password
from django.utils.timezone import now
from datetime import date, datetime
from django.contrib.auth.models import User
import pickle 
from django.db import models
from django.contrib.auth.models import User
from django.contrib.auth import get_user_model

User = get_user_model()

class UserProfile(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE)
    face_image = models.ImageField(upload_to='profile_images/', blank=True, null=True)

    def __str__(self):
        return self.user.username

# Department model
class Department(models.Model):
    name = models.CharField(max_length=100, unique=True)

    def __str__(self):
        return self.name


# Designation model
class Designation(models.Model):
    name = models.CharField(max_length=100, unique=True)
    department = models.ForeignKey(Department, on_delete=models.CASCADE, null=False)

    def __str__(self):
        return self.name


class Employee(models.Model):
    username = models.CharField(max_length=150, unique=True)  
    email = models.EmailField(unique=True)
    password = models.CharField(max_length=255, null=True, blank=True)  
    department = models.ForeignKey('Department', on_delete=models.CASCADE, null=True, blank=True)
    designation = models.ForeignKey('Designation', on_delete=models.CASCADE, null=True, blank=True)
    face_image = models.ImageField(upload_to='faces/', null=True, blank=True) 
    #face_encoding = models.TextField(blank=True, null=True)  # Add this line
    date_of_joining = models.DateField('Date Joined',auto_now_add=True)  
    is_staff = models.BooleanField(default=False)  
    is_superuser = models.BooleanField(default=False)  

    # Add related_name to avoid clashes
    '''groups = models.ManyToManyField(
        'auth.Group',
        related_name='employee_groups',  # Unique from auth.User's 'user_set'
        blank=True,
        help_text='The groups this employee belongs to.'
    )
    user_permissions = models.ManyToManyField(
        'auth.Permission',
        related_name='employee_permissions',  # Unique from auth.User's 'user_set'
        blank=True,
        help_text='Specific permissions for this employee.'
    )'''

    REQUIRED_FIELDS = ['email']

    def save(self, *args, **kwargs):
        if not self.pk or not Employee.objects.filter(pk=self.pk, password=self.password).exists():
            self.password = make_password(self.password)
        super().save(*args, **kwargs)

    def clean(self):
        if self.is_staff or self.is_superuser:  
            self.department = None
            self.designation = None
        super().clean()

    def __str__(self):  
        return self.username


# Face Data Model
'''class EmployeeFaceData(models.Model):
    employee = models.OneToOneField(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='face_data')
    face_encoding = models.BinaryField(blank=True, null=True)  # Allow NULL values'''
def face_upload_path(instance, filename):
    """Correct path: media/faces/username_face.png"""
    return f'faces/{instance.employee.username}_face.png'  # ✅ Single 'faces' folder

class EmployeeFaceData(models.Model):
    employee = models.OneToOneField(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='face_data')
    face_image = models.ImageField(
        upload_to=face_upload_path,  # Use the corrected function above
        blank=True,
        null=True
    )

    def __str__(self):
        return f"Face Data for {self.employee.username}"

@property
def decoded_face_encoding(self):
        if self.face_encoding:
            return pickle.loads(self.face_encoding)
        return None

@decoded_face_encoding.setter
def decoded_face_encoding(self, value):
        self.face_encoding = pickle.dumps(value)

# Attendance Model
class Attendance(models.Model):
    employee = models.ForeignKey(User, on_delete=models.CASCADE)
    date = models.DateField()
    check_in_time = models.TimeField(null=True, blank=True)
    check_out_time = models.TimeField(null=True, blank=True)
    status = models.CharField(max_length=20, choices=[("Present", "Present"), ("Absent", "Absent")], default="Present")

    def __str__(self):
        return f"{self.employee.username} - {self.date}"

'''from django.db import models
from django.contrib.auth.models import User
from django.utils import timezone

class Attendance(models.Model):
    employee = models.ForeignKey(
        User, 
        on_delete=models.CASCADE,
        related_name='attendances'  # Added for reverse lookups
    )
    date = models.DateField(default=timezone.now)  # Auto-set to current date
    check_in_time = models.TimeField(null=True, blank=True)
    check_out_time = models.TimeField(null=True, blank=True)
    status = models.CharField(
        max_length=20,
        choices=[("Present", "Present"), ("Absent", "Absent")],
        default="Present"
    )

    class Meta:
        verbose_name_plural = "Attendance Records"  # Better admin display
        ordering = ['-date', 'employee']  # Default sorting
        unique_together = ['employee', 'date']  # Prevent duplicate entries

    def __str__(self):
        return f"{self.employee.username} - {self.date} ({self.status})"

    def save(self, *args, **kwargs):
        # Auto-update status based on check-in/out
        if self.check_out_time:
            self.status = "Present"
        elif self.check_in_time:
            self.status = "Present"
        else:
            self.status = "Absent"
            
        super().save(*args, **kwargs)'''


# Wallet Model
class Wallet(models.Model):
    user = models.OneToOneField(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='wallet')
    balance = models.DecimalField(max_digits=10, decimal_places=2, default=0.00)
    
    def __str__(self):
        return f"{self.user.username} Wallet - Balance: ${self.balance}"

    def add_balance(self, amount):
        if amount <= 0:
            raise ValueError("Amount must be positive.")
        self.balance += amount
        self.save()


# Expense Model
class Expense(models.Model):
    STATUS_CHOICES = [
        ('Pending', 'Pending'),
        ('Approved', 'Approved'),
        ('Rejected', 'Rejected'),
    ]
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='expenses')
    amount = models.DecimalField(max_digits=10, decimal_places=2)
    description = models.TextField()
    created_at = models.DateTimeField(default=datetime.now)
    status = models.CharField(max_length=10, choices=STATUS_CHOICES, default='Pending')
    receipt = models.FileField(upload_to='receipts/', null=True, blank=True)
    date = models.DateField(auto_now_add=True)
    def __str__(self):
        return f"{self.user.username} - {self.description}- {self.amount} - {self.status}"





















'''class CustomUser(AbstractUser):
    is_employee = models.BooleanField(default=False)
    department = models.ForeignKey(Department, on_delete=models.SET_NULL, null=True, blank=True)
    designation = models.ForeignKey(Designation, on_delete=models.SET_NULL, null=True, blank=True)
    date_of_joining = models.DateField(blank=True, null=True)
    face_image = models.ImageField(upload_to='face_images/', blank=True, null=True)


    groups = models.ManyToManyField(
        "auth.Group",
        related_name="customuser_groups",
        blank=True,
        help_text="The groups this user belongs to.",
        verbose_name="groups",
    )
    user_permissions = models.ManyToManyField(
        "auth.Permission",
        related_name="customuser_permissions",
        blank=True,
        help_text="Specific permissions for this user.",
        verbose_name="user permissions",
    )

    def __str__(self):
        return self.username'''
    




'''class Meta:
        verbose_name = "Employee"
        verbose_name_plural = "Employees"'''




    
