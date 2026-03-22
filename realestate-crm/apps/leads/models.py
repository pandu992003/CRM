from django.db import models
from django.conf import settings
from django.db.models.signals import post_save, pre_save
from django.dispatch import receiver


class ActiveLeadManager(models.Manager):
    """Manager that returns only non-deleted leads"""
    def get_queryset(self):
        return super().get_queryset().filter(is_deleted=False)


class Lead(models.Model):
    STATUS_NEW = "NEW"
    STATUS_CONTACTED = "CONTACTED"
    STATUS_QUALIFIED = "QUALIFIED"
    STATUS_CLOSED = "CLOSED"

    STATUS_CHOICES = [
        (STATUS_NEW, "New"),
        (STATUS_CONTACTED, "Contacted"),
        (STATUS_QUALIFIED, "Qualified"),
        (STATUS_CLOSED, "Closed"),
    ]

    name = models.CharField(max_length=100)
    phone = models.CharField(max_length=20)
    email = models.EmailField(blank=True, null=True)

    status = models.CharField(
        max_length=20,
        choices=STATUS_CHOICES,
        default=STATUS_NEW,
    )

    assigned_to = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="leads",
    )
   

    created_at = models.DateTimeField(auto_now_add=True)
    
    # Soft delete fields
    is_deleted = models.BooleanField(default=False, db_index=True)
    deleted_at = models.DateTimeField(null=True, blank=True)
    deleted_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='deleted_leads'
    )

    # Custom managers
    objects = models.Manager()  # Default manager (includes deleted)
    active_objects = ActiveLeadManager()

    class Meta:
        indexes = [
            models.Index(fields=['status'], name='lead_status_idx'),
            models.Index(fields=['assigned_to'], name='lead_assigned_to_idx'),
            models.Index(fields=['created_at'], name='lead_created_at_idx'),
            models.Index(fields=['status', 'assigned_to'], name='lead_status_assigned_idx'),
        ]
        ordering = ['-created_at']

    def __str__(self):
        return f"{self.name} - {self.status}"
    
    def soft_delete(self, user=None):
        """Soft delete the lead"""
        from django.utils import timezone
        self.is_deleted = True
        self.deleted_at = timezone.now()
        if user:
            self.deleted_by = user
        self.save()
    
    def restore(self):
        """Restore a soft-deleted lead"""
        self.is_deleted = False
        self.deleted_at = None
        self.deleted_by = None
        self.save()

ALLOWED_TRANSITIONS = {
    "NEW": ["CONTACTED"],
    "CONTACTED": ["QUALIFIED"],
    "QUALIFIED": ["CLOSED"],
    "CLOSED": [],
}

class ActivityLog(models.Model):
    ACTION_CREATED = 'CREATED'
    ACTION_UPDATED = 'UPDATED'
    ACTION_REASSIGNED = 'REASSIGNED'
    ACTION_STATUS_CHANGED = 'STATUS_CHANGED'
    ACTION_DELETED = 'DELETED'
    ACTION_RESTORED = 'RESTORED'
    
    ACTION_CHOICES = [
        (ACTION_CREATED, 'Created'),
        (ACTION_UPDATED, 'Updated'),
        (ACTION_REASSIGNED, 'Reassigned'),
        (ACTION_STATUS_CHANGED, 'Status Changed'),
        (ACTION_DELETED, 'Deleted'),
        (ACTION_RESTORED, 'Restored'),
    ]
    
    lead = models.ForeignKey(
        Lead,
        on_delete=models.CASCADE,
        related_name="activities",
    )
    action_type = models.CharField(
        max_length=20,
        choices=ACTION_CHOICES,
        default=ACTION_UPDATED
    )
    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True
    )
    note = models.TextField()
    metadata = models.TextField(default='{}', blank=True)  # Store JSON  as text
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-created_at']
        indexes = [
            models.Index(fields=['lead', 'created_at']),
            models.Index(fields=['action_type']),
        ]

    def __str__(self):
        return f"{self.lead.name} - {self.action_type} - {self.created_at}"


@receiver(pre_save, sender=Lead)
def track_lead_changes(sender, instance, **kwargs):
    if not instance.pk:
        return

    previous = Lead.objects.filter(pk=instance.pk).only("status", "assigned_to_id", "is_deleted").first()
    if not previous:
        return

    instance._old_status = previous.status
    instance._old_assigned_to_id = previous.assigned_to_id
    instance._old_is_deleted = previous.is_deleted


@receiver(post_save, sender=Lead)
def create_activity(sender, instance, created, **kwargs):
    import json
    
    if created:
        metadata = json.dumps({
            'status': instance.status,
            'assigned_to': instance.assigned_to.username if instance.assigned_to else None
        })
        ActivityLog.objects.create(
            lead=instance,
            action_type=ActivityLog.ACTION_CREATED,
            note="Lead created",
            metadata=metadata
        )
    else:
        old_status = getattr(instance, "_old_status", None)
        old_assigned_to_id = getattr(instance, "_old_assigned_to_id", None)
        old_is_deleted = getattr(instance, "_old_is_deleted", None)

        if old_is_deleted is False and instance.is_deleted is True:
            action_type = ActivityLog.ACTION_DELETED
            note = "Lead marked as deleted"
        elif old_is_deleted is True and instance.is_deleted is False:
            action_type = ActivityLog.ACTION_RESTORED
            note = "Lead restored"
        elif old_status is not None and old_status != instance.status:
            action_type = ActivityLog.ACTION_STATUS_CHANGED
            note = f"Status changed from {old_status} to {instance.status}"
        elif old_assigned_to_id is not None and old_assigned_to_id != instance.assigned_to_id:
            action_type = ActivityLog.ACTION_REASSIGNED
            note = "Lead reassigned"
        else:
            action_type = ActivityLog.ACTION_UPDATED
            note = f"Lead updated. Status: {instance.status}"
        
        metadata = json.dumps({
            'status': instance.status,
            'assigned_to': instance.assigned_to.username if instance.assigned_to else None,
            'old_status': old_status,
            'old_assigned_to_id': old_assigned_to_id,
        })
        ActivityLog.objects.create(
            lead=instance,
            action_type=action_type,
            note=note,
            metadata=metadata
        )
