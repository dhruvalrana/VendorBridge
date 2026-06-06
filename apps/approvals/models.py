from django.db import models
from django.conf import settings

class ApprovalRequest(models.Model):
    class Status(models.TextChoices):
        PENDING = 'pending', 'Pending'
        APPROVED = 'approved', 'Approved'
        REJECTED = 'rejected', 'Rejected'
        ESCALATED = 'escalated', 'Escalated'

    quotation = models.OneToOneField('quotations.Quotation', on_delete=models.CASCADE, related_name='approval')
    requested_by = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='approval_requests')
    assigned_to = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True, blank=True, related_name='assigned_approvals')
    status = models.CharField(max_length=20, choices=Status.choices, default=Status.PENDING)
    remarks = models.TextField(blank=True)
    requested_at = models.DateTimeField(auto_now_add=True)
    decided_at = models.DateTimeField(null=True, blank=True)

    def __str__(self):
        return f"Approval for {self.quotation.rfq.rfq_number} - {self.status}"

class ApprovalStep(models.Model):
    approval = models.ForeignKey(ApprovalRequest, on_delete=models.CASCADE, related_name='steps')
    step_number = models.PositiveIntegerField()
    approver = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE)
    status = models.CharField(max_length=20, choices=ApprovalRequest.Status.choices, default='pending')
    remarks = models.TextField(blank=True)
    acted_at = models.DateTimeField(null=True, blank=True)

    class Meta:
        ordering = ['step_number']

    def __str__(self):
        return f"Step {self.step_number} by {self.approver.username} - {self.status}"
