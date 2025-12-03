from django.urls import path
from . import views

urlpatterns = [
    # Department management endpoints (Super Admin only)
    path('', views.DepartmentListView.as_view(), name='department-list'),
    path('create/', views.DepartmentCreateView.as_view(), name='department-create'),
    path('<int:id>/', views.DepartmentDeleteView.as_view(), name='department-detail')
]