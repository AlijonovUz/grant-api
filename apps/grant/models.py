from django.db import models
from django.db.models import Q

from apps.accounts.models import Education, User


class Grant(models.Model):
    STATUS_CHOICES = (
        ('draft', 'Draft'),
        ('active', 'Active'),
        ('closed', 'Closed'),
    )
    FUNDING_TYPE_CHOICES = (
        ('full', 'Full'),
        ('partial', 'Partial'),
        ('scholarship', 'Scholarship'),
    )

    title = models.CharField(max_length=255)
    description = models.TextField()
    organization = models.CharField(max_length=255)
    country = models.CharField(max_length=100)

    funding_type = models.CharField(max_length=20, choices=FUNDING_TYPE_CHOICES)
    amount = models.DecimalField(max_digits=12, decimal_places=2, null=True, blank=True)
    duration = models.CharField(max_length=50)

    study_level = models.ForeignKey(
        Education, on_delete=models.PROTECT, related_name='grants'
    )

    language_requirements = models.JSONField(default=list, blank=True)
    document_requirements = models.JSONField(default=list, blank=True)
    eligibility = models.TextField(blank=True)

    deadline = models.DateField()
    start_date = models.DateField(null=True, blank=True)

    status = models.CharField(
        max_length=20, choices=STATUS_CHOICES, default='draft'
    )

    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return self.title


class GrantSubmission(models.Model):
    STATUS_CHOICES = (
        ('pending', 'Pending'),
        ('approved', 'Approved'),
        ('rejected', 'Rejected'),
    )

    user = models.ForeignKey(
        User, on_delete=models.CASCADE,
        related_name='grant_submissions'
    )
    grant = models.ForeignKey(
        Grant, on_delete=models.CASCADE,
        related_name='submissions'
    )
    status = models.CharField(
        max_length=20, choices=STATUS_CHOICES, default='pending'
    )
    comment = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        constraints = [
            models.UniqueConstraint(fields=['user', 'grant'], name='one_submission_per_grant')
        ]
        ordering = ('-created_at',)

    def __str__(self):
        return f'{self.user_id}->{self.grant_id}'


class GrantDocument(models.Model):
    submission = models.ForeignKey(
        GrantSubmission, on_delete=models.CASCADE, related_name='documents'
    )
    document_type = models.CharField(max_length=50)
    file = models.FileField(upload_to='grant_documents/')
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f'{self.document_type} ({self.submission_id})'