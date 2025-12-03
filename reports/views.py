# views.py
from django.shortcuts import render
from rest_framework.views import APIView
from rest_framework import status
from rest_framework.response import Response
from .serializers import ReportSerializer, ReportCreateSerializer, ReportUpdateSerializer
from .models import Report
from users.models import User
from users.permissions import IsStudent, IsAdmin, IsSuperAdmin, IsDepartmentAdmin, IsTechnician, IsHOD, IsDean
from rest_framework.permissions import IsAuthenticated

class StudentReportViews(APIView):
    permission_classes = [IsAuthenticated, IsStudent]
    
    def post(self, request, format=None):
        print("Request Data:", request.data)
        serializer = ReportCreateSerializer(data=request.data, context={'request': request})
        if serializer.is_valid():
            report = serializer.save()
            return Response({
                "message": "Report submitted successfully",
                "report": ReportSerializer(report, context={'request': request}).data
            }, status=status.HTTP_201_CREATED)
        return Response({
            "message": "Error creating report",
            "errors": serializer.errors
        }, status=status.HTTP_400_BAD_REQUEST)

class AdminReportViews(APIView):
    permission_classes = [IsAuthenticated]
    
    def get_queryset(self):
        user = self.request.user
        
        if user.is_super_admin:
            return Report.objects.all()
        elif user.is_department_admin:
            # Department Admin can only see fully approved reports in their department
            return Report.objects.filter(
                department=user.department,
                hod_approval=Report.ApprovalStatus.APPROVED,
                dean_approval=Report.ApprovalStatus.APPROVED
            )
        elif user.is_technician:
            # Technician can see assigned reports
            return Report.objects.filter(technician=user)
        elif user.is_hod:
            # HOD can see reports with pending HOD approval in their department
            return Report.objects.filter(
                department=user.department,
                hod_approval=Report.ApprovalStatus.PENDING
            )
        elif user.is_dean:
            # Dean can see reports with pending Dean approval
            return Report.objects.filter(
                dean_approval=Report.ApprovalStatus.PENDING
            )
        return Report.objects.none()
    
    def patch(self, request, id=None, format=None):
        print("Request Data:", request.data)
        if not id:
            return Response({"message": "ID must be specified"}, status=status.HTTP_422_UNPROCESSABLE_ENTITY)
        
        queryset = self.get_queryset()
        
        try:
            report = queryset.get(id=id)
            
            # Additional permission checks based on role and approval status
            user = request.user
            validation_error = self._validate_role_permission(user, report)
            if validation_error:
                return Response(validation_error, status=status.HTTP_403_FORBIDDEN)
            
            serializer = ReportUpdateSerializer(report, data=request.data, partial=True, context={'request': request})
            
            if serializer.is_valid():
                serializer.save()
                return Response({
                    "message": "Report updated successfully",
                    "report": ReportSerializer(report, context={'request': request}).data
                }, status=status.HTTP_200_OK)
            
            return Response({
                "message": "Error updating report",
                "errors": serializer.errors
            }, status=status.HTTP_400_BAD_REQUEST)
            
        except Report.DoesNotExist:
            return Response({"message": "Report not found or you don't have permission to update it"}, status=status.HTTP_404_NOT_FOUND)
    
    def _validate_role_permission(self, user, report):
        """Validate if user has permission to update this specific report"""
        
        # Super Admin cannot update reports
        if user.is_super_admin:
            return {"message": "Super Admin cannot update reports"}
        
        # HOD can only update reports with pending HOD approval in their department
        if user.is_hod:
            if (report.department != user.department or 
                report.hod_approval != Report.ApprovalStatus.PENDING):
                return {"message": "HOD can only update reports with pending approval in their department"}
        
        # Dean can only update reports with pending Dean approval
        if user.is_dean:
            if report.dean_approval != Report.ApprovalStatus.PENDING:
                return {"message": "Dean can only update reports with pending approval"}
        
        # Department Admin can only update fully approved reports in their department
        if user.is_department_admin:
            if (report.department != user.department or 
                not report.is_fully_approved):
                return {"message": "Department Admin can only update fully approved reports in their department"}
        
        # Technician can only update assigned reports
        if user.is_technician:
            if report.technician != user:
                return {"message": "Technician can only update assigned reports"}
        
        return None
    
    def delete(self, request, id=None, format=None):
        if not id:
            return Response({"message": "ID must be specified"}, status=status.HTTP_422_UNPROCESSABLE_ENTITY)
        
        queryset = self.get_queryset()
        
        try:
            report = queryset.get(id=id)
            report_title = report.title
            report.delete()
            
            return Response({
                "message": f"Report '{report_title}' deleted successfully"
            }, status=status.HTTP_204_NO_CONTENT)
            
        except Report.DoesNotExist:
            return Response({"message": "Report not found"}, status=status.HTTP_404_NOT_FOUND)
        
        

class AllReportViews(APIView):
    permission_classes = [IsAuthenticated]
    
    def get_queryset(self):
        user = self.request.user
        
        if user.is_super_admin:
            return Report.objects.all()
        elif user.is_department_admin:
            # Department Admin can see fully approved reports in their department
            return Report.objects.filter(
                department=user.department,
                hod_approval=Report.ApprovalStatus.APPROVED,
                dean_approval=Report.ApprovalStatus.APPROVED
            )
        elif user.is_technician:
            return Report.objects.filter(technician=user)
        elif user.is_student:
            return Report.objects.filter(user=user)
        elif user.is_hod:
            # HOD can see reports with pending HOD approval in their department
            return Report.objects.filter(
                department=user.department,
                hod_approval=Report.ApprovalStatus.PENDING
            )
        elif user.is_dean:
            # Dean can see reports with pending Dean approval
            return Report.objects.filter(
                dean_approval=Report.ApprovalStatus.PENDING
            )
        return Report.objects.none()
    
    def get(self, request, id=None, format=None):
        queryset = self.get_queryset()
        
        if not id:
            # GET ALL REPORTS
            reports = queryset
            serializer = ReportSerializer(reports, many=True, context={'request': request})
            return Response({
                "count": reports.count(),
                "reports": serializer.data
            }, status=status.HTTP_200_OK)

        # GET SINGLE REPORT
        try:
            report = queryset.get(id=id)
            serializer = ReportSerializer(report, context={'request': request})
            return Response(serializer.data, status=status.HTTP_200_OK)
        except Report.DoesNotExist:
            return Response({"message": "Report not found or you don't have permission to view it"}, status=status.HTTP_404_NOT_FOUND)

class UnassignedReportsView(APIView):
    permission_classes = [IsAuthenticated, IsAdmin]
    
    def get_queryset(self):
        user = self.request.user
        
        if user.is_super_admin:
            return Report.objects.filter(department__isnull=True)
        elif user.is_department_admin:
            # Department Admin can see unassigned reports in their department
            return Report.objects.filter(
                department=user.department, 
                technician__isnull=True,
                hod_approval=Report.ApprovalStatus.APPROVED,
                dean_approval=Report.ApprovalStatus.APPROVED
            )
        return Report.objects.none()
    
    def get(self, request, id=None, format=None):
        queryset = self.get_queryset()
        
        if not id:
            reports = queryset
            serializer = ReportSerializer(reports, many=True, context={'request': request})
            return Response({
                "count": reports.count(),
                "reports": serializer.data
            }, status=status.HTTP_200_OK)
        
        try:
            report = queryset.get(id=id)
            serializer = ReportSerializer(report, context={'request': request})
            return Response(serializer.data, status=status.HTTP_200_OK)
        except Report.DoesNotExist:
            return Response({"message": "Report not found"}, status=status.HTTP_404_NOT_FOUND)
        
    

class HODReportsView(APIView):
    """View for HOD to see reports pending their approval"""
    permission_classes = [IsAuthenticated, IsHOD]
    
    def get_queryset(self):
        user = self.request.user
        return Report.objects.filter(
            department=user.department,
            hod_approval=Report.ApprovalStatus.PENDING
        )
    
    def _validate_role_permission(self, user, report):
        """Validate if user has permission to update this specific report"""
        
        # Super Admin cannot update reports
        if user.is_super_admin:
            return {"message": "Super Admin cannot update reports"}
        
        # HOD can only update reports with pending HOD approval in their department
        if user.is_hod:
            if (report.department != user.department or 
                report.hod_approval != Report.ApprovalStatus.PENDING):
                return {"message": "HOD can only update reports with pending approval in their department"}
        
        # Dean can only update reports with pending Dean approval
        if user.is_dean:
            if report.dean_approval != Report.ApprovalStatus.PENDING:
                return {"message": "Dean can only update reports with pending approval"}
        
        # Department Admin can only update fully approved reports in their department
        if user.is_department_admin:
            if (report.department != user.department or 
                not report.is_fully_approved):
                return {"message": "Department Admin can only update fully approved reports in their department"}
        
        # Technician can only update assigned reports
        if user.is_technician:
            if report.technician != user:
                return {"message": "Technician can only update assigned reports"}
        
        return None
    
    def get(self, request, id=None, format=None):
        queryset = self.get_queryset()
        
        if not id:
            reports = queryset
            serializer = ReportSerializer(reports, many=True, context={'request': request})
            return Response({
                "count": reports.count(),
                "reports": serializer.data
            }, status=status.HTTP_200_OK)
        
        try:
            report = queryset.get(id=id)
            serializer = ReportSerializer(report, context={'request': request})
            return Response(serializer.data, status=status.HTTP_200_OK)
        except Report.DoesNotExist:
            return Response({"message": "Report not found"}, status=status.HTTP_404_NOT_FOUND)
    
    def patch(self, request, id=None, format=None):
        if not id:
            return Response({"message": "ID must be specified"}, status=status.HTTP_422_UNPROCESSABLE_ENTITY)
        
        queryset = self.get_queryset()
        
        try:
            report = queryset.get(id=id)
            
            # Additional permission checks based on role and approval status
            user = request.user
            validation_error = self._validate_role_permission(user, report)
            if validation_error:
                return Response(validation_error, status=status.HTTP_403_FORBIDDEN)
            
            serializer = ReportUpdateSerializer(report, data=request.data, partial=True, context={'request': request})
            
            if serializer.is_valid():
                serializer.save()
                return Response({
                    "message": "Report updated successfully",
                    "report": ReportSerializer(report, context={'request': request}).data
                }, status=status.HTTP_200_OK)
            
            return Response({
                "message": "Error updating report",
                "errors": serializer.errors
            }, status=status.HTTP_400_BAD_REQUEST)
            
        except Report.DoesNotExist:
            return Response({"message": "Report not found or you don't have permission to update it"}, status=status.HTTP_404_NOT_FOUND)

class DeanReportsView(APIView):
    """View for Dean to see reports pending their approval"""
    permission_classes = [IsAuthenticated, IsDean]
    
    def get_queryset(self):
        return Report.objects.filter(
            hod_approval=Report.ApprovalStatus.APPROVED,
            dean_approval=Report.ApprovalStatus.PENDING
        )
    
    def _validate_role_permission(self, user, report):
        """Validate if user has permission to update this specific report"""
        
        # Super Admin cannot update reports
        if user.is_super_admin:
            return {"message": "Super Admin cannot update reports"}
        
        # HOD can only update reports with pending HOD approval in their department
        if user.is_hod:
            if (report.department != user.department or 
                report.hod_approval != Report.ApprovalStatus.PENDING):
                return {"message": "HOD can only update reports with pending approval in their department"}
        
        # Dean can only update reports with pending Dean approval
        if user.is_dean:
            if report.dean_approval != Report.ApprovalStatus.PENDING:
                return {"message": "Dean can only update reports with pending approval"}
        
        # Department Admin can only update fully approved reports in their department
        if user.is_department_admin:
            if (report.department != user.department or 
                not report.is_fully_approved):
                return {"message": "Department Admin can only update fully approved reports in their department"}
        
        # Technician can only update assigned reports
        if user.is_technician:
            if report.technician != user:
                return {"message": "Technician can only update assigned reports"}
        
        return None
    
    
    def get(self, request, id=None, format=None):
        queryset = self.get_queryset()
        
        if not id:
            reports = queryset
            serializer = ReportSerializer(reports, many=True, context={'request': request})
            return Response({
                "count": reports.count(),
                "reports": serializer.data
            }, status=status.HTTP_200_OK)
        
        try:
            report = queryset.get(id=id)
            serializer = ReportSerializer(report, context={'request': request})
            return Response(serializer.data, status=status.HTTP_200_OK)
        except Report.DoesNotExist:
            return Response({"message": "Report not found"}, status=status.HTTP_404_NOT_FOUND)
        
    def patch(self, request, id=None, format=None):
        if not id:
            return Response({"message": "ID must be specified"}, status=status.HTTP_422_UNPROCESSABLE_ENTITY)
        
        queryset = self.get_queryset()
        
        try:
            report = queryset.get(id=id)
            
            # Additional permission checks based on role and approval status
            user = request.user
            validation_error = self._validate_role_permission(user, report)
            if validation_error:
                return Response(validation_error, status=status.HTTP_403_FORBIDDEN)
            
            serializer = ReportUpdateSerializer(report, data=request.data, partial=True, context={'request': request})
            
            if serializer.is_valid():
                serializer.save()
                return Response({
                    "message": "Report updated successfully",
                    "report": ReportSerializer(report, context={'request': request}).data
                }, status=status.HTTP_200_OK)
            
            return Response({
                "message": "Error updating report",
                "errors": serializer.errors
            }, status=status.HTTP_400_BAD_REQUEST)
            
        except Report.DoesNotExist:
            return Response({"message": "Report not found or you don't have permission to update it"}, status=status.HTTP_404_NOT_FOUND)