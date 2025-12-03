# views.py
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status
from rest_framework.permissions import AllowAny, IsAuthenticated
from rest_framework_simplejwt.tokens import RefreshToken
from rest_framework_simplejwt.token_blacklist.models import BlacklistedToken, OutstandingToken
from django.contrib.auth.hashers import check_password
from .models import User
from .serializers import UserSerializer, AdminCreationSerializer, TechnicianCreateSerializer, TechnicianUpdateSerializer, HODDeanCreationSerializer
from rest_framework_simplejwt.exceptions import TokenError
from .permissions import IsSuperAdmin, CanManageTechnicians, CanCreateHODDean

class RegisterView(APIView):
    permission_classes = [AllowAny]
    
    def post(self, request):
        serializer = UserSerializer(data=request.data)
        
        if serializer.is_valid():
            user = serializer.save()
            
            # Manually create JWT tokens
            refresh = RefreshToken.for_user(user)
            
            return Response({
                "message": "User created successfully",
                "user": {
                    "id": str(user.id),
                    "first_name": user.first_name,
                    "email": user.email
                },
                "tokens": {
                    "refresh": str(refresh),
                    "access": str(refresh.access_token),
                }
            }, status=status.HTTP_201_CREATED)
        
        return Response({
            "error": "Validation failed",
            "details": serializer.errors
        }, status=status.HTTP_400_BAD_REQUEST)

class LoginView(APIView):
    permission_classes = [AllowAny]
    
    def post(self, request):
        email = request.data.get('email')  # Using email instead of username
        password = request.data.get('password')
        
        if not email or not password:
            return Response({
                "error": "Both email and password are required"
            }, status=status.HTTP_400_BAD_REQUEST)
        
        try:
            # Get user by email
            user = User.objects.get(email=email)
            
            # Check password
            if user.check_password(password):
                # Create tokens
                refresh = RefreshToken.for_user(user)
                
                serializer = UserSerializer(user)
                
                return Response({
                    "message": "Login successful",
                    "user": serializer.data,
                    "tokens": {
                        "refresh": str(refresh),
                        "access": str(refresh.access_token),
                    }
                })
            else:
                return Response({
                    "error": "Invalid credentials"
                }, status=status.HTTP_401_UNAUTHORIZED)
                
        except User.DoesNotExist:
            return Response({
                "error": "Don't have an account. You need to register"
            }, status=status.HTTP_401_UNAUTHORIZED)

class UserProfileView(APIView):
    permission_classes = [IsAuthenticated]
    
    def get(self, request):
        serializer = UserSerializer(request.user)
        return Response(serializer.data)
    
    def patch(self, request):
        user = request.user
        serializer = UserSerializer(user, data=request.data, partial=True)
        
        if serializer.is_valid():
            serializer.save()
            return Response({
                "message": "Profile updated successfully",
                "user": serializer.data
            })
        
        return Response({
            "error": "Update failed",
            "details": serializer.errors
        }, status=status.HTTP_400_BAD_REQUEST)

class ChangePasswordView(APIView):
    permission_classes = [IsAuthenticated]
    
    def patch(self, request):
        user = request.user
        current_password = request.data.get('current_password')
        new_password = request.data.get('new_password')
        confirm_password = request.data.get('confirm_password')
        
        if not all([current_password, new_password, confirm_password]):
            return Response({
                "error": "All password fields are required"
            }, status=status.HTTP_400_BAD_REQUEST)
        
        # Verify current password
        if not user.check_password(current_password):
            return Response({
                "error": "Current password is incorrect"
            }, status=status.HTTP_400_BAD_REQUEST)
        
        # Check if new passwords match
        if new_password != confirm_password:
            return Response({
                "error": "New passwords do not match"
            }, status=status.HTTP_400_BAD_REQUEST)
        
        # Check if new password is different from current
        if user.check_password(new_password):
            return Response({
                "error": "New password must be different from current password"
            }, status=status.HTTP_400_BAD_REQUEST)
        
        # Update password
        user.set_password(new_password)
        user.save()
        
        return Response({
            "message": "Password changed successfully"
        })

# Logout View with Token Blacklisting
class LogoutView(APIView):
    permission_classes = [IsAuthenticated]

    def post(self, request):
        refresh_token = request.data

        if not refresh_token:
            return Response({"error": "Refresh token is required"}, status=status.HTTP_400_BAD_REQUEST)

        try:
            token = RefreshToken(refresh_token)
            token.blacklist()
            return Response({"success":True,"message": "Successfully logged out"}, status=status.HTTP_200_OK)
        except TokenError as e:
            return Response({"error": f"Invalid or expired refresh token: {str(e)}"}, status=status.HTTP_400_BAD_REQUEST)

# Delete Account View
class DeleteAccountView(APIView):
    permission_classes = [IsAuthenticated]
    
    def post(self, request):
        user = request.user
        password = request.data.get('password')
        
        if not password:
            return Response({
                "error": "Password is required to confirm account deletion"
            }, status=status.HTTP_400_BAD_REQUEST)
        
        # Verify password
        if not user.check_password(password):
            return Response({
                "error": "Incorrect password"
            }, status=status.HTTP_400_BAD_REQUEST)
        
        # Store user info for response before deletion
        user_email = user.email
        user_name = user.first_name
        
        # Delete the user
        user.delete()
        
        return Response({
            "message": f"Account for {user_name} ({user_email}) has been permanently deleted"
        }, status=status.HTTP_200_OK)
    
class CreateAdminView(APIView):
    permission_classes = [IsSuperAdmin]  # Super Admin permission
    
    def post(self, request):
        serializer = AdminCreationSerializer(data=request.data)
        
        if serializer.is_valid():
            user = serializer.save()
            return Response({
                "message": "Admin user created successfully",
                "admin": {
                    "id": str(user.id),
                    "first_name": user.first_name,
                    "last_name": user.last_name,
                    "email": user.email,
                    "role": user.role,
                    "department": user.department.name if user.department else None
                }
            }, status=status.HTTP_201_CREATED)
        
        return Response({
            "error": "Validation failed",
            "details": serializer.errors
        }, status=status.HTTP_400_BAD_REQUEST)


class CreateHODDeanView(APIView):
    permission_classes = [CanCreateHODDean]  # Only Super Admin can create HOD and Dean
    
    def post(self, request):
        serializer = HODDeanCreationSerializer(data=request.data)
        
        if serializer.is_valid():
            user = serializer.save()
            return Response({
                "message": f"{user.get_role_display()} created successfully",
                "user": {
                    "id": str(user.id),
                    "first_name": user.first_name,
                    "last_name": user.last_name,
                    "email": user.email,
                    "role": user.role,
                    "role_display": user.get_role_display(),
                    "department": user.department.name if user.department else None
                }
            }, status=status.HTTP_201_CREATED)
        
        return Response({
            "error": "Validation failed",
            "details": serializer.errors
        }, status=status.HTTP_400_BAD_REQUEST)


class AdminListView(APIView):
    permission_classes = [IsSuperAdmin]  # Super Admin permission
    
    def get(self, request):
        # Get all admin users (excluding students and technicians)
        admins = User.objects.exclude(role__in=[User.Role.STUDENT, User.Role.TECHNICIAN])
        serializer = UserSerializer(admins, many=True)
        return Response(serializer.data)
    

class TechnicianViews(APIView):
    permission_classes = [CanManageTechnicians]
    
    def get_queryset(self):
        user = self.request.user
        
        if user.is_super_admin:
            # Super Admin can see all technicians
            return User.objects.filter(role=User.Role.TECHNICIAN)
        elif user.is_hod or user.is_department_admin:
            # HOD and Department Admin can only see technicians in their department
            return User.objects.filter(role=User.Role.TECHNICIAN, department=user.department)
        return User.objects.none()
    
    def post(self, request, format=None):
        print("request data",request.data)
        # Super Admin can create technicians
        if not request.user.is_super_admin:
            return Response({
                "message": "Only Super Admin can create technicians"
            }, status=status.HTTP_403_FORBIDDEN)
        
        serializer = TechnicianCreateSerializer(data=request.data)
        if serializer.is_valid():
            technician = serializer.save()
            return Response({
                "message": "Technician created successfully",
                "technician": UserSerializer(technician).data
            }, status=status.HTTP_201_CREATED)
        # If validation fails, print the specific errors to your console/logs
        print("Serializer Errors:", serializer.errors)
        return Response({
            "message": "Error creating technician",
            "errors": serializer.errors
        }, status=status.HTTP_400_BAD_REQUEST)
    
    
    def get(self, request, id=None, format=None):
        queryset = self.get_queryset()
        
        if not id:
            # GET ALL TECHNICIANS
            technicians = queryset
            if technicians.exists():
                serializer = UserSerializer(technicians, many=True)
                return Response({
                    "count": technicians.count(),
                    "technicians": serializer.data
                }, status=status.HTTP_200_OK)
            else:
                return Response({
                    "message": "No technicians found",
                    "technicians": []
                }, status=status.HTTP_200_OK)

        # GET SINGLE TECHNICIAN
        try:
            technician = queryset.get(id=id)
            serializer = UserSerializer(technician)
            return Response(serializer.data, status=status.HTTP_200_OK)
        except User.DoesNotExist:
            return Response({
                "message": "Technician not found"
            }, status=status.HTTP_404_NOT_FOUND)
    
    def patch(self, request, id=None, format=None):
        if not id:
            return Response({
                "message": "ID must be specified"
            }, status=status.HTTP_422_UNPROCESSABLE_ENTITY)
        
        queryset = self.get_queryset()
        
        try:
            technician = queryset.get(id=id)
            
            # Super Admin can only update technicians in their department
            if not request.user.is_super_admin:
             return Response({
                "message": "Only Super Admin can update technicians"
            }, status=status.HTTP_403_FORBIDDEN)
            
            serializer = TechnicianUpdateSerializer(technician, data=request.data, partial=True)
            
            if serializer.is_valid():
                serializer.save()
                return Response({
                    "message": "Technician updated successfully",
                    "technician": UserSerializer(technician).data
                }, status=status.HTTP_200_OK)
            
            return Response({
                "message": "Error updating technician",
                "errors": serializer.errors
            }, status=status.HTTP_400_BAD_REQUEST)
            
        except User.DoesNotExist:
            return Response({
                "message": "Technician not found or you don't have permission to update it"
            }, status=status.HTTP_404_NOT_FOUND)
    
    def delete(self, request, id=None, format=None):
        if not id:
            return Response({
                "message": "ID must be specified"
            }, status=status.HTTP_422_UNPROCESSABLE_ENTITY)
        
        technician = User.objects.get(id=id, role=User.Role.TECHNICIAN)

        # Super Admin can only delete technicians
        if not request.user.is_super_admin:
            return Response({
                "message": "Only Super Admin can delete technicians"
            }, status=status.HTTP_403_FORBIDDEN)
        
        try:
            technician_name = technician.full_name
            technician.delete()
            
            return Response({
                "message": f"Technician {technician_name} deleted successfully"
            }, status=status.HTTP_204_NO_CONTENT)
            
        except User.DoesNotExist:
            return Response({
                "message": "Technician not found"
            }, status=status.HTTP_404_NOT_FOUND)