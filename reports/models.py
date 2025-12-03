# models.py
from django.db import models
from users.models import User
from departments.models import Department

class Report(models.Model):
    class ApprovalStatus(models.TextChoices):
        PENDING = 'PENDING', 'Pending'
        APPROVED = 'APPROVED', 'Approved'
        REJECTED = 'REJECTED', 'Rejected'
    
    title = models.CharField(max_length=50)
    description = models.TextField(null=False)
    location = models.CharField(max_length=50)
    priority = models.CharField(max_length=25,null=True)
    image_file = models.ImageField(upload_to="reports/",null=True)
    progress = models.CharField(max_length=25,default="Under review",null=True)
    schedule_date = models.DateField(null=True)
    internal_notes = models.TextField(null=True)
    category = models.CharField(max_length=50, null=True)
    
    # New approval fields
    dean_approval = models.CharField(
        max_length=10,
        choices=ApprovalStatus.choices,
        default=ApprovalStatus.PENDING
    )
    hod_approval = models.CharField(
        max_length=10,
        choices=ApprovalStatus.choices,
        default=ApprovalStatus.PENDING
    )
    rejection_note = models.TextField(null=True, blank=True)
    estimated_cost = models.DecimalField(max_digits=10, decimal_places=2, null=True, blank=True)
    
    submitted_at = models.DateField(auto_now_add=True)
    updated_at = models.DateField(auto_now=True)
    is_assigned = models.BooleanField(default=False)
    is_resolved = models.BooleanField(default=False)
    user = models.ForeignKey(User,on_delete=models.CASCADE)
    technician = models.ForeignKey(
        User, 
        on_delete=models.SET_NULL, 
        null=True, 
        blank=True, 
        related_name='assigned_reports',
        limit_choices_to={'role': User.Role.TECHNICIAN}  # Only technicians can be assigned
    )
    department = models.ForeignKey(Department, on_delete=models.SET_NULL, null=True, blank=True, related_name='reports')
    

    class Meta:
        ordering = ['-submitted_at']
    
    def __str__(self):
        return f"{self.title} - {self.user.email}"
    
    @property
    def has_department(self):
        return self.department is not None
    
    @property
    def is_assigned_to_technician(self):
        return self.technician is not None
    
    @property
    def is_fully_approved(self):
        """Check if report is approved by both HOD and Dean"""
        return (self.hod_approval == self.ApprovalStatus.APPROVED and 
                self.dean_approval == self.ApprovalStatus.APPROVED)
    
    @property
    def is_pending_hod_approval(self):
        """Check if report is pending HOD approval"""
        return self.hod_approval == self.ApprovalStatus.PENDING
    
    @property
    def is_pending_dean_approval(self):
        """Check if report is pending Dean approval"""
        return self.dean_approval == self.ApprovalStatus.PENDING
    
    @property
    def is_rejected(self):
        """Check if report is rejected by either HOD or Dean"""
        return (self.hod_approval == self.ApprovalStatus.REJECTED or 
                self.dean_approval == self.ApprovalStatus.REJECTED)
    
    def save(self, *args, **kwargs):
        # Auto-set is_assigned based on technician assignment
        if self.technician:
            self.is_assigned = True
        else:
            self.is_assigned = False
        
       
            
        super().save(*args, **kwargs)