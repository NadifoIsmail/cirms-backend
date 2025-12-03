# serializers.py
from rest_framework import serializers
from .models import User
import re
from departments.serializers import DepartmentSerializer

class UserSerializer(serializers.ModelSerializer):
   password = serializers.CharField(write_only=True, required=False)
   confirm_password = serializers.CharField(write_only=True, required=False)
   department_info = DepartmentSerializer(source='department', read_only=True)
  
   class Meta:
       model = User
       fields = ('id', 'email', 'first_name', 'last_name', 'role', 'department',
                'password', 'confirm_password', 'created_at', 'is_active', 
                'department_info', 'contact', 'speciality', 'updated_at')
       read_only_fields = ('id', 'created_at', 'updated_at')

   def create(self, validated_data):
       password = validated_data.pop("password", None)
       validated_data.pop("confirm_password", None)

       user = User(**validated_data)

       if password:
           user.set_password(password)

       user.save()
       return user
  
   def validate_email(self, value):
       if self.instance and self.instance.email == value:
           return value
       if User.objects.filter(email=value).exists():
           raise serializers.ValidationError("A user with this email already exists.")
       return value
  
   def validate(self, attrs):
       password = attrs.get('password')
       confirm_password = attrs.get('confirm_password')
       role = attrs.get('role', getattr(self.instance, 'role', None))
       department = attrs.get('department', getattr(self.instance, 'department', None))
       contact = attrs.get('contact')
       speciality = attrs.get('speciality')
      
       # Password validation (only if provided)
       if password and confirm_password:
           if password != confirm_password:
               raise serializers.ValidationError({"password": "Password fields didn't match."})
          
           if len(password) < 8:
               raise serializers.ValidationError({"password": "Password must be at least 8 characters long."})
       elif password and not confirm_password:
           raise serializers.ValidationError({"confirm_password": "Please confirm your password."})
       elif confirm_password and not password:
           raise serializers.ValidationError({"password": "Please enter your new password."})
      
       # Role and department validation
       if role in [User.Role.DEPARTMENT_ADMIN, User.Role.HOD] and not department:
           raise serializers.ValidationError({"department": "Department is required for department admins and HODs."})
      
       if role == User.Role.SUPER_ADMIN and department:
           raise serializers.ValidationError({"department": "Super admin cannot have a department."})
      
       if role == User.Role.DEAN and department:
           raise serializers.ValidationError({"department": "Dean cannot have a department."})
      
       if role == User.Role.STUDENT and department:
           raise serializers.ValidationError({"department": "Students cannot have a department."})
      
       # Technician validation
       if role == User.Role.TECHNICIAN:
           if not department:
               raise serializers.ValidationError({"department": "Department is required for technicians."})
           if not contact:
               raise serializers.ValidationError({"contact": "Contact information is required for technicians."})
           if not speciality:
               raise serializers.ValidationError({"speciality": "Speciality is required for technicians."})
       else:
           # Clear technician-specific fields for non-technician roles
           if contact:
               raise serializers.ValidationError({"contact": "Contact field is only for technicians."})
           if speciality:
               raise serializers.ValidationError({"speciality": "Speciality field is only for technicians."})
      
       return attrs
  
   def update(self, instance, validated_data):
       password = validated_data.pop('password', None)
       validated_data.pop('confirm_password', None)
      
       for attr, value in validated_data.items():
           setattr(instance, attr, value)
      
       if password:
           instance.set_password(password)
      
       instance.save()
       return instance

class AdminCreationSerializer(serializers.ModelSerializer):
   """Serializer for creating admin users (no tokens returned)"""
   password = serializers.CharField(write_only=True, required=True)
  
   class Meta:
       model = User
       fields = ('id', 'email', 'first_name', 'last_name', 'role', 'department', 'password')
       read_only_fields = ('id',)
  
   def validate_email(self, value):
       if User.objects.filter(email=value).exists():
           raise serializers.ValidationError("A user with this email already exists.")
       return value
  
   def validate(self, attrs):
       password = attrs.get('password')
       role = attrs.get('role')
       department = attrs.get('department')
      
       # Password validation
       if password :
           if len(password) < 8:
               raise serializers.ValidationError({"password": "Password must be at least 8 characters long."})
      
       # Role and department validation
       if role in [User.Role.DEPARTMENT_ADMIN, User.Role.HOD] and not department:
           raise serializers.ValidationError({"department": "Department is required for department admins and HODs."})
      
       if role == User.Role.SUPER_ADMIN and department:
           raise serializers.ValidationError({"department": "Super admin cannot have a department."})
      
       if role == User.Role.DEAN and department:
           raise serializers.ValidationError({"department": "Dean cannot have a department."})
      
       return attrs
  
   def create(self, validated_data):
       password = validated_data.pop('password')
      
       user = User(**validated_data)
       user.set_password(password)
       user.save()
      
       return user

class HODDeanCreationSerializer(serializers.ModelSerializer):
   """Serializer for creating HOD and Dean users (Super Admin only)"""
   password = serializers.CharField(write_only=True, required=True)
  
   class Meta:
       model = User
       fields = ('id', 'email', 'first_name', 'last_name', 'role', 'department', 'password')
       read_only_fields = ('id',)
  
   def validate_email(self, value):
       if User.objects.filter(email=value).exists():
           raise serializers.ValidationError("A user with this email already exists.")
       return value
  
   def validate(self, attrs):
       password = attrs.get('password')
       role = attrs.get('role')
       department = attrs.get('department')
      
       # Password validation
       if password:
           if len(password) < 8:
               raise serializers.ValidationError({"password": "Password must be at least 8 characters long."})
      
       # Role validation - only HOD and DEAN can be created with this serializer
       if role not in [User.Role.HOD, User.Role.DEAN]:
           raise serializers.ValidationError({"role": "This serializer can only create HOD or Dean users."})
      
       # Department validation
       if role == User.Role.HOD and not department:
           raise serializers.ValidationError({"department": "Department is required for HOD."})
      
       if role == User.Role.DEAN and department:
           raise serializers.ValidationError({"department": "Dean cannot have a department."})
      
       return attrs
  
   def create(self, validated_data):
       password = validated_data.pop('password')
      
       user = User(**validated_data)
       user.set_password(password)
       user.save()
      
       return user

class TechnicianCreateSerializer(serializers.ModelSerializer):
   """Serializer specifically for creating technicians"""
   password = serializers.CharField(write_only=True, required=True)
   class Meta:
       model = User
       fields = ('id', 'email', 'first_name', 'last_name', 'password', 
                'department', 'contact', 'speciality')
       read_only_fields = ('id',)
  
   def validate_email(self, value):
       if User.objects.filter(email=value).exists():
           raise serializers.ValidationError("A user with this email already exists.")
       return value
  
   def validate(self, attrs):
       password = attrs.get('password')
       department = attrs.get('department')
       contact = attrs.get('contact')
       speciality = attrs.get('speciality')
      
       # Password validation
       if password:
           if len(password) < 8:
               raise serializers.ValidationError({"password": "Password must be at least 8 characters long."})
       else:
           raise serializers.ValidationError({"password": "Both password and confirmation are required."})
      
       # Technician field validation
       if not department:
           raise serializers.ValidationError({"department": "Department is required for technicians."})
       if not contact:
           raise serializers.ValidationError({"contact": "Contact information is required for technicians."})
       if not speciality:
           raise serializers.ValidationError({"speciality": "Speciality is required for technicians."})
      
       return attrs
  
   def create(self, validated_data):
       password = validated_data.pop('password')
      
       # Set role to technician automatically
       validated_data['role'] = User.Role.TECHNICIAN
      
       user = User(**validated_data)
       user.set_password(password)
       user.save()
      
       return user

class TechnicianUpdateSerializer(serializers.ModelSerializer):
   """Serializer for updating technicians"""
  
   class Meta:
       model = User
       fields = ('id', 'email', 'first_name', 'last_name', 'department', 'contact', 'speciality')
       read_only_fields = ('id',)
  
   def validate_email(self, value):
       if self.instance and self.instance.email == value:
           return value
       if User.objects.filter(email=value).exists():
           raise serializers.ValidationError("A user with this email already exists.")
       return value
  
   def validate(self, attrs):
       department = attrs.get('department')
       contact = attrs.get('contact')
       speciality = attrs.get('speciality')
      
       # Ensure technician fields are maintained
       if department is not None and not department:
           raise serializers.ValidationError({"department": "Department is required for technicians."})
       if contact is not None and not contact:
           raise serializers.ValidationError({"contact": "Contact information is required for technicians."})
       if speciality is not None and not speciality:
           raise serializers.ValidationError({"speciality": "Speciality is required for technicians."})
      
       return attrs