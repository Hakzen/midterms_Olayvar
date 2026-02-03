from django.db import models
from .models_extended import AlertThreshold, AlertLog, SystemSettings

# Create your models here.
class EventLog(models.Model):
    STATUS_CHOICES = [
        ('info', 'Info'),
        ('warning', 'Warning'),
        ('error', 'Error'),
    ]
    EVENT_CHOICES = [
        ('training_step', 'Training Step'),
        ('inference', 'Inference'),
        ('data_load', 'Data Load'),
        ('model_save', 'Model Save'),
        ('system_check', 'System Check'),
        ('other', 'Other'),
    ]

    id = models.AutoField(primary_key=True)
    timestamp = models.DateTimeField()
    run_id = models.CharField(max_length=100, blank=True, null=True)
    event = models.CharField(max_length=50, choices=EVENT_CHOICES, default='other')
    status = models.CharField(max_length=10, choices=STATUS_CHOICES, default='info')
    message = models.TextField(blank=True)
    cpu = models.FloatField(blank=True, null=True)  # CPU usage %
    ram = models.FloatField(blank=True, null=True)  # RAM usage GB
    gpu = models.FloatField(blank=True, null=True)  # GPU usage %
    vram = models.FloatField(blank=True, null=True)  # VRAM usage GB
    disk = models.FloatField(blank=True, null=True)  # Disk usage GB
    model_name = models.CharField(max_length=100, blank=True, null=True)
    dataset = models.CharField(max_length=100, blank=True, null=True)
    source_file = models.CharField(max_length=255, blank=True, null=True)

    class Meta:
        indexes = [
            models.Index(fields=['timestamp']),
            models.Index(fields=['run_id']),
            models.Index(fields=['status']),
            models.Index(fields=['event']),
            models.Index(fields=['model_name']),
        ]
        unique_together = [['timestamp', 'run_id', 'event', 'message']]  # Basic duplicate detection

    def __str__(self):
        return f"{self.timestamp} - {self.run_id} - {self.event} - {self.status}"

