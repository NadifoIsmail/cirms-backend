# serializers.py
from rest_framework import serializers
from .models import Report
from users.models import User
from users.serializers import UserSerializer
from departments.models import Department
from departments.serializers import DepartmentSerializer

class ReportSerializer(serializers.ModelSerializer):
    user = UserSerializer(read_only=True)
    technician = UserSerializer(read_only=True)
    department_info = DepartmentSerializer(source='department', read_only=True)
    
    technician_id = serializers.PrimaryKeyRelatedField(
        queryset=User.objects.filter(role=User.Role.TECHNICIAN),
        source='technician', 
        write_only=True, 
        required=False,
        allow_null=True
    )
    
    department_id = serializers.PrimaryKeyRelatedField(
        queryset=Department.objects.all(),
        source='department',
        write_only=True,
        required=False,
        allow_null=True
    )
    
    image_url = serializers.SerializerMethodField()
    
    class Meta:
        model = Report
        fields = [
            'id', 'title', 'description', 'user', 'image_file', 'image_url', 'priority', 
            'location', 'progress', 'submitted_at', 'updated_at', 'technician', 
            'technician_id', 'is_assigned', 'internal_notes', 'schedule_date', 
            'department', 'department_info', 'department_id', 'is_resolved','category',
            # New approval fields
            'dean_approval', 'hod_approval', 'rejection_note', 'estimated_cost'
        ]
        read_only_fields = [
            'user', 'submitted_at', 'updated_at', 'is_assigned', 
            'dean_approval', 'hod_approval'  # These are managed by specific roles
        ]

    def get_image_url(self, obj):
        if obj.image_file:
            if obj.image_file.url:
                return self.context["request"].build_absolute_uri(obj.image_file.url)
            return None
        return None
    
    def validate(self, attrs):
        request = self.context.get('request')
        user = request.user if request else None
        
        # Students cannot assign department, technician, or approval fields
        if user and user.is_student:
            restricted_fields = ['department', 'technician', 'internal_notes', 
                               'dean_approval', 'hod_approval', 'rejection_note', 
                               'estimated_cost']
            for field in restricted_fields:
                if field in attrs:
                    raise serializers.ValidationError({
                        field: f"Students cannot update {field}."
                    })
        
        # Validate technician belongs to department if both are provided
        technician = attrs.get('technician')
        department = attrs.get('department')
        
        if technician and department:
            if technician.department != department:
                raise serializers.ValidationError({
                    "technician": "Selected technician does not belong to the assigned department."
                })
        
        # Role-based field validation
        if user:
            # HOD can only update HOD approval fields
            if user.is_hod:
                allowed_fields = ['hod_approval', 'rejection_note', 'estimated_cost']
                for field in attrs.keys():
                    if field not in allowed_fields:
                        raise serializers.ValidationError({
                            field: f"HOD cannot update {field}."
                        })
            
            # Dean can only update Dean approval fields
            elif user.is_dean:
                allowed_fields = ['dean_approval', 'rejection_note', 'estimated_cost']
                for field in attrs.keys():
                    if field not in allowed_fields:
                        raise serializers.ValidationError({
                            field: f"Dean cannot update {field}."
                        })
            
            # Department Admin can only update assignment fields
            elif user.is_department_admin:
                allowed_fields = ['technician', 'schedule_date', 'internal_notes', 'priority']
                for field in attrs.keys():
                    if field not in allowed_fields:
                        raise serializers.ValidationError({
                            field: f"Department Admin cannot update {field}."
                        })
            
            # Technician can only update progress and notes
            elif user.is_technician:
                allowed_fields = ['progress', 'internal_notes']
                for field in attrs.keys():
                    if field not in allowed_fields:
                        raise serializers.ValidationError({
                            field: f"Technician cannot update {field}."
                        })
        
        return attrs

class ReportCreateSerializer(serializers.ModelSerializer):
    """Simplified serializer for student report creation"""
    department_id = serializers.PrimaryKeyRelatedField(
        queryset=Department.objects.all(),
        source='department',
        write_only=True,
        required=False,
        allow_null=True
    )
    class Meta:
        model = Report
        fields = ['title', 'description', 'location', 'image_file','department_id','category']
    
    def create(self, validated_data):
        request = self.context.get('request')
        if request and request.user.is_student:
            validated_data['user'] = request.user
        return super().create(validated_data)
    

class ReportUpdateSerializer(serializers.ModelSerializer):
    """Serializer for report updates with role-based validation"""
    technician_id = serializers.PrimaryKeyRelatedField(
        queryset=User.objects.filter(role=User.Role.TECHNICIAN),
        source='technician', 
        write_only=True, 
        required=False,
        allow_null=True
    )
    
    department_id = serializers.PrimaryKeyRelatedField(
        queryset=Department.objects.all(),
        source='department',
        write_only=True,
        required=False,
        allow_null=True
    )
    
    class Meta:
        model = Report
        fields = [
            'title', 'description', 'location', 'priority', 'progress', 
            'internal_notes', 'schedule_date', 'technician_id', 'department_id',
            'is_resolved', 'dean_approval', 'hod_approval', 'rejection_note', 
            'estimated_cost','category'
        ]
    
    def validate(self, attrs):
        request = self.context.get('request')
        user = request.user if request else None
        
        # Validate technician belongs to department if both are provided
        technician = attrs.get('technician')
        department = attrs.get('department')
        
        if technician and department:
            if technician.department != department:
                raise serializers.ValidationError({
                    "technician": "Selected technician does not belong to the assigned department."
                })
        
        # Role-based validation
        if user:
            # HOD validation
            if user.is_hod:
                allowed_fields = ['hod_approval', 'rejection_note', 'estimated_cost','progress']
                for field in attrs.keys():
                    if field not in allowed_fields:
                        raise serializers.ValidationError({
                            field: f"HOD cannot update {field}."
                        })
                
                # If rejecting, rejection_note is required
                if (attrs.get('hod_approval') == Report.ApprovalStatus.REJECTED and 
                    not attrs.get('rejection_note')):
                    raise serializers.ValidationError({
                        "rejection_note": "Rejection note is required when rejecting a report"
                    })
            
            # Dean validation
            elif user.is_dean:
                allowed_fields = ['dean_approval', 'rejection_note', 'estimated_cost','progress']
                for field in attrs.keys():
                    if field not in allowed_fields:
                        raise serializers.ValidationError({
                            field: f"Dean cannot update {field}."
                        })
                
                # If rejecting, rejection_note is required
                if (attrs.get('dean_approval') == Report.ApprovalStatus.REJECTED and 
                    not attrs.get('rejection_note')):
                    raise serializers.ValidationError({
                        "rejection_note": "Rejection note is required when rejecting a report"
                    })
            
            # Department Admin validation
            elif user.is_department_admin:
                allowed_fields = ['technician', 'schedule_date', 'internal_notes', 'priority', 'progress','is_resolved']
                for field in attrs.keys():
                    if field not in allowed_fields:
                        raise serializers.ValidationError({
                            field: f"Department Admin cannot update {field}."
                        })
            
            # Technician validation
            elif user.is_technician:
                allowed_fields = ['progress', 'internal_notes']
                for field in attrs.keys():
                    if field not in allowed_fields:
                        raise serializers.ValidationError({
                            field: f"Technician cannot update {field}."
                        })
        
        return attrs