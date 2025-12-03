# permissions.py
from rest_framework import permissions

class IsSuperAdmin(permissions.BasePermission):
    """
    Check if user is Super Admin
    """
    def has_permission(self, request, view):
        return bool(
            request.user and 
            request.user.is_authenticated and 
            request.user.is_super_admin
        )

class IsHOD(permissions.BasePermission):
    """
    Check if user is Head of Department
    """
    def has_permission(self, request, view):
        return bool(
            request.user and 
            request.user.is_authenticated and 
            request.user.is_hod
        )

class IsDean(permissions.BasePermission):
    """
    Check if user is Dean
    """
    def has_permission(self, request, view):
        return bool(
            request.user and 
            request.user.is_authenticated and 
            request.user.is_dean
        )

class IsDepartmentAdmin(permissions.BasePermission):
    """
    Check if user is Department Admin
    """
    def has_permission(self, request, view):
        return bool(
            request.user and 
            request.user.is_authenticated and 
            request.user.is_department_admin
        )

class IsTechnician(permissions.BasePermission):
    """
    Check if user is Technician
    """
    def has_permission(self, request, view):
        return bool(
            request.user and 
            request.user.is_authenticated and 
            request.user.is_technician
        )

class IsStudent(permissions.BasePermission):
    """
    Check if user is Student
    """
    def has_permission(self, request, view):
        return bool(
            request.user and 
            request.user.is_authenticated and 
            request.user.is_student
        )

class IsAdmin(permissions.BasePermission):
    """
    Check if user is either Super Admin, HOD, Dean or Department Admin
    """
    def has_permission(self, request, view):
        return bool(
            request.user and 
            request.user.is_authenticated and 
            (request.user.is_super_admin or request.user.is_hod or 
             request.user.is_dean or request.user.is_department_admin)
        )

class CanManageTechnicians(permissions.BasePermission):
    """
    Check if user can manage technicians
    - Super Admin: full access
    - HOD: access to technicians in their department
    - Department Admin: access to technicians in their department
    """
    def has_permission(self, request, view):
        return bool(
            request.user and 
            request.user.is_authenticated and 
            (request.user.is_super_admin or request.user.is_hod or 
             request.user.is_department_admin)
        )

class CanCreateHODDean(permissions.BasePermission):
    """
    Check if user can create HOD and Dean users
    - Only Super Admin can create HOD and Dean
    """
    def has_permission(self, request, view):
        return bool(
            request.user and 
            request.user.is_authenticated and 
            request.user.is_super_admin
        )