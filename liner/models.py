from django.db import models
import os
from django.contrib.auth.models import User
# Create your models here.
class CourtDocument(models.Model):
    original_file = models.FileField(upload_to='originals/')
    processed_file = models.FileField(upload_to='processed/', null=True, blank=True)
    upload_date = models.DateTimeField(auto_now_add=True)
    is_paid = models.BooleanField(default=False)
    page_count = models.IntegerField(default=0)
    total_cost = models.DecimalField(max_digits=10, decimal_places=2, default=0.00)
    checkout_id = models.CharField(max_length=100, null=True, blank=True)
    phone_number = models.CharField(max_length=15, null=True, blank=True)

    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='documents', null=True, blank=True)
    original_file = models.FileField(upload_to='uploads/')
    processed_file = models.FileField(upload_to='processed/', null=True, blank=True)
    preview_image = models.ImageField(upload_to='previews/', null=True, blank=True)

    status_choices = [
        ('pending', 'Pending'), 
        ('processing', 'Processing'), 
        ('completed', 'Completed'), 
        ('failed', 'Failed')
    ]
    status = models.CharField(max_length=10, choices=status_choices, default='pending')


    def __str__(self):
        return f"Doc {self.id} - {self.status}"