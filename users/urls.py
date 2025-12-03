# urls.py
from django.urls import path
from rest_framework_simplejwt.views import TokenRefreshView
from .views import (
    RegisterView, 
    LoginView, 
    UserProfileView, 
    ChangePasswordView,
    LogoutView,
    DeleteAccountView,
    CreateAdminView,
    CreateHODDeanView,
    AdminListView,
    TechnicianViews
)

urlpatterns = [
    # Authentication
    path('api/auth/register/', RegisterView.as_view(), name='register'),
    path('api/auth/login/', LoginView.as_view(), name='login'),
    path('api/auth/token/refresh/', TokenRefreshView.as_view(), name='token_refresh'),
    
    # Profile & Settings
    path('api/user/profile/', UserProfileView.as_view(), name='user_profile'),
    path('api/user/change-password/', ChangePasswordView.as_view(), name='change_password'),
    
    # Logout endpoints
    path('api/auth/logout/', LogoutView.as_view(), name='logout'),
    
    # Account management
    path('api/user/delete-account/', DeleteAccountView.as_view(), name='delete_account'),

    # Admin management endpoints (Super Admin only)
    path('api/admin/create/', CreateAdminView.as_view(), name='create-admin'),
    path('api/admin/hod-dean/create/', CreateHODDeanView.as_view(), name='create-hod-dean'),
    path('api/admin/list/', AdminListView.as_view(), name='admin-list'),

    # Technician management endpoints
    path('api/technician/', TechnicianViews.as_view(), name='technicians'),
    path('api/technician/<int:id>/', TechnicianViews.as_view(), name='technician-detail'),
]