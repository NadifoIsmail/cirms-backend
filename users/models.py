# models.py
from django.db import models
from django.contrib.auth.hashers import make_password
from django.contrib.auth.hashers import check_password
from departments.models import Department

class User(models.Model):
    class Role(models.TextChoices):
        SUPER_ADMIN = 'SUPER_ADMIN', 'Super Admin'
        HOD = 'HOD', 'Head of Department'
        DEAN = 'DEAN', 'Dean'
        DEPARTMENT_ADMIN = 'DEPARTMENT_ADMIN', 'Department Admin'
        TECHNICIAN = 'TECHNICIAN', 'Technician'
        STUDENT = 'STUDENT', 'Student'
    
    first_name = models.CharField(max_length=50)
    last_name = models.CharField(max_length=50)
    email = models.EmailField(max_length=100, null=False, unique=True)
    password = models.CharField(max_length=512)
    
    # RBAC field - updated with new roles
    role = models.CharField(
        max_length=20,
        choices=Role.choices,
        default=Role.STUDENT
    )
    
    # Department field - ForeignKey to Department model
    department = models.ForeignKey(
        Department,
        on_delete=models.CASCADE,
        null=True,
    )
    
    # New fields for technicians (nullable for other roles)
    contact = models.CharField(max_length=20, null=True, blank=True)
    speciality = models.CharField(max_length=100, null=True, blank=True)
    
    # Timestamps
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)  # Added updated_at
    
    # Add these three for compatibility
    is_active = models.BooleanField(default=True)
    
    # Required by Django when using as AUTH_USER_MODEL
    USERNAME_FIELD = 'email'
    REQUIRED_FIELDS = ['first_name', 'last_name']
    
    class Meta:
        ordering = ['first_name', 'last_name']
  
    @property
    def is_authenticated(self):
        return True

    @property
    def is_anonymous(self):
        return False
  
    # Role checking methods - updated with new roles
    @property
    def is_super_admin(self):
        return self.role == self.Role.SUPER_ADMIN
    
    @property
    def is_hod(self):
        return self.role == self.Role.HOD
    
    @property
    def is_dean(self):
        return self.role == self.Role.DEAN
  
    @property
    def is_department_admin(self):
        return self.role == self.Role.DEPARTMENT_ADMIN
    
    @property
    def is_technician(self):
        return self.role == self.Role.TECHNICIAN
  
    @property
    def is_student(self):
        return self.role == self.Role.STUDENT
    
    @property
    def full_name(self):
        return f"{self.first_name} {self.last_name}"
  
    def __str__(self):
        return f"{self.first_name} {self.last_name} ({self.role})"
  
    def set_password(self, raw_password):
        self.password = make_password(raw_password)
  
    def check_password(self, raw_password):
        return check_password(raw_password, self.password)