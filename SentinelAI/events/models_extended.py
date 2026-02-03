from django.db import models
from django.utils import timezone

class AlertThreshold(models.Model):
    """Custom alert thresholds for monitoring"""
    
    THRESHOLD_TYPES = [
        ('cpu', 'CPU Usage'),
        ('ram', 'RAM Usage'),
        ('gpu', 'GPU Usage'),
        ('vram', 'VRAM Usage'),
        ('error_rate', 'Error Rate'),
        ('disk', 'Disk Usage'),
    ]
    
    SEVERITY_LEVELS = [
        ('info', 'Info'),
        ('warning', 'Warning'),
        ('critical', 'Critical'),
    ]
    
    name = models.CharField(max_length=100, help_text="Name for this threshold rule")
    threshold_type = models.CharField(max_length=20, choices=THRESHOLD_TYPES)
    value = models.FloatField(help_text="Threshold value")
    operator = models.CharField(max_length=10, choices=[
        ('>', 'Greater Than'),
        ('>=', 'Greater Than or Equal'),
        ('<', 'Less Than'),
        ('<=', 'Less Than or Equal'),
        ('==', 'Equal To'),
    ])
    severity = models.CharField(max_length=10, choices=SEVERITY_LEVELS)
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        verbose_name = "Alert Threshold"
        verbose_name_plural = "Alert Thresholds"
        ordering = ['-created_at']
    
    def __str__(self):
        return f"{self.name} - {self.get_threshold_type_display()} {self.operator} {self.value}"

class AlertLog(models.Model):
    """Log of triggered alerts"""
    
    threshold = models.ForeignKey(AlertThreshold, on_delete=models.CASCADE)
    triggered_at = models.DateTimeField(auto_now_add=True)
    current_value = models.FloatField()
    message = models.TextField()
    resolved_at = models.DateTimeField(null=True, blank=True)
    is_resolved = models.BooleanField(default=False)
    
    class Meta:
        verbose_name = "Alert Log"
        verbose_name_plural = "Alert Logs"
        ordering = ['-triggered_at']
    
    def __str__(self):
        return f"Alert: {self.threshold.name} at {self.triggered_at}"

class SystemSettings(models.Model):
    """Global system settings"""
    
    auto_refresh_interval = models.IntegerField(
        default=30, 
        help_text="Auto refresh interval in seconds"
    )
    enable_email_alerts = models.BooleanField(default=False)
    email_recipients = models.TextField(
        blank=True, 
        help_text="Comma-separated email addresses"
    )
    data_retention_days = models.IntegerField(
        default=30,
        help_text="Number of days to retain data"
    )
    max_events_per_export = models.IntegerField(
        default=10000,
        help_text="Maximum events per export"
    )
    
    class Meta:
        verbose_name = "System Settings"
        verbose_name_plural = "System Settings"
    
    def __str__(self):
        return "System Settings"

# Create default system settings if they don't exist
def create_default_settings():
    SystemSettings.objects.get_or_create(
        id=1,
        defaults={
            'auto_refresh_interval': 30,
            'enable_email_alerts': False,
            'email_recipients': '',
            'data_retention_days': 30,
            'max_events_per_export': 10000,
        }
    )
