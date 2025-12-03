from django.shortcuts import render

from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status
from rest_framework.permissions import IsAuthenticated
from .models import Department
from .serializers import DepartmentSerializer
from users.permissions import IsSuperAdmin  # Import from your users app

class DepartmentCreateView(APIView):

    # Create a new department - Super Admin only

    permission_classes = [IsAuthenticated, IsSuperAdmin]
    
    def post(self, request):
        serializer = DepartmentSerializer(data=request.data)
        
        if serializer.is_valid():
            department = serializer.save()
            return Response({
                "message": "Department created successfully",
                "department": DepartmentSerializer(department).data
            }, status=status.HTTP_201_CREATED)
        
        return Response({
            "error": "Department creation failed",
            "details": serializer.errors
        }, status=status.HTTP_400_BAD_REQUEST)

class DepartmentListView(APIView):
   
    # Get all departments - Super Admin only
    
    permission_classes = [IsAuthenticated, IsSuperAdmin]
    
    def get(self, request):
        departments = Department.objects.all().order_by('name')
        serializer = DepartmentSerializer(departments, many=True)
        
        return Response({
            "count": departments.count(),
            "departments": serializer.data
        })

class DepartmentDeleteView(APIView):
    
    # Delete a specific department - Super Admin only
    
    permission_classes = [IsAuthenticated, IsSuperAdmin]
    
    def delete(self, request, id):
        try:
            department = Department.objects.get(id=id)
            
            # Check if department has any admins assigned
            if department.user_set.exists():
                return Response({
                    "error": "Cannot delete department. There are admins assigned to this department. Please reassign or remove the admins first."
                }, status=status.HTTP_400_BAD_REQUEST)
            
            department_name = department.name
            department.delete()
            
            return Response({
                "message": f"Department '{department_name}' deleted successfully"
            }, status=status.HTTP_200_OK)
            
        except Department.DoesNotExist:
            return Response({
                "error": "Department not found"
            }, status=status.HTTP_404_NOT_FOUND)
