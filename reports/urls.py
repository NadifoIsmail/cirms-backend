# urls.py
from django.urls import path
from . import views

urlpatterns = [
    # Student endpoints
    path('student/', views.StudentReportViews.as_view()),
    
    # Admin endpoints (delete and update)
    path('admin/<int:id>/', views.AdminReportViews.as_view()),
    
    # General endpoints (view only - different data based on role)
    path('', views.AllReportViews.as_view()),
    path('<int:id>/', views.AllReportViews.as_view()),
    
    # Special endpoints
    path('admin/unassigned-reports/', views.UnassignedReportsView.as_view()),
    path('admin/unassigned-reports/<int:id>/', views.UnassignedReportsView.as_view()),
    
    # Approval workflow endpoints
    path('hod/', views.HODReportsView.as_view()),
    path('hod/<int:id>/', views.HODReportsView.as_view()),
    path('dean/', views.DeanReportsView.as_view()),
    path('dean/<int:id>/', views.DeanReportsView.as_view()),
]