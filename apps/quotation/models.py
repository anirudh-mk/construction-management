# apps/quotation/models.py
from django.db import models

from apps.utils.models.base import BaseModel


class Quotation(BaseModel):
    """
    Represents a construction quotation issued to a client.

    A quotation is always linked to a client and may optionally
    be linked to a site once the project is finalized.
    """

    STATUS_CHOICES = [
        ("draft", "Draft"),
        ("sent", "Sent"),
        ("accepted", "Accepted"),
        ("rejected", "Rejected"),
        ("expired", "Expired"),
    ]

    client = models.ForeignKey(
        "client.Client",
        on_delete=models.PROTECT,
        related_name="quotations"
    )

    site = models.ForeignKey(
        "site.Site",
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="quotations",
        help_text="Optional: site may not exist at quotation stage"
    )

    quotation_number = models.CharField(
        max_length=50,
        unique=True
    )

    title = models.CharField(max_length=255)
    description = models.TextField(blank=True)

    issue_date = models.DateField()
    valid_until = models.DateField()

    status = models.CharField(
        max_length=20,
        choices=STATUS_CHOICES,
        default="draft"
    )

    subtotal_amount = models.DecimalField(
        max_digits=14,
        decimal_places=2
    )
    tax_amount = models.DecimalField(
        max_digits=14,
        decimal_places=2,
        default=0
    )
    total_amount = models.DecimalField(
        max_digits=14,
        decimal_places=2
    )

    revision_number = models.PositiveIntegerField(default=1)

    class Meta:
        ordering = ["-issue_date"]

    def __str__(self):
        return self.quotation_number


class QuotationItem(BaseModel):
    """
    Represents an individual line item in a quotation.

    Typically corresponds to BOQ entries such as
    labor, material, or service components.
    """

    quotation = models.ForeignKey(
        Quotation,
        on_delete=models.CASCADE,
        related_name="items"
    )

    description = models.CharField(max_length=255)

    quantity = models.DecimalField(
        max_digits=10,
        decimal_places=2
    )

    unit = models.CharField(
        max_length=50,
        help_text="e.g. sqm, cum, nos, days"
    )

    rate = models.DecimalField(
        max_digits=12,
        decimal_places=2
    )

    amount = models.DecimalField(
        max_digits=14,
        decimal_places=2,
        help_text="quantity × rate"
    )

    order = models.PositiveIntegerField(default=0)

    class Meta:
        ordering = ["order"]

    def __str__(self):
        return self.description


class QuotationTerm(BaseModel):
    """
    Stores commercial or legal terms for a quotation.

    Examples:
    - Payment schedule
    - Material escalation clause
    - Validity conditions
    """

    quotation = models.ForeignKey(
        Quotation,
        on_delete=models.CASCADE,
        related_name="terms"
    )

    title = models.CharField(max_length=255)
    description = models.TextField()

    order = models.PositiveIntegerField(default=0)

    class Meta:
        ordering = ["order"]

    def __str__(self):
        return self.title


class QuotationRevision(BaseModel):
    """
    Tracks revision history of a quotation.

    Each revision captures a snapshot of totals
    and revision reason for auditability.
    """

    quotation = models.ForeignKey(
        Quotation,
        on_delete=models.CASCADE,
        related_name="revisions"
    )

    revision_number = models.PositiveIntegerField()
    revision_reason = models.TextField(blank=True)

    subtotal_amount = models.DecimalField(max_digits=14, decimal_places=2)
    tax_amount = models.DecimalField(max_digits=14, decimal_places=2)
    total_amount = models.DecimalField(max_digits=14, decimal_places=2)

    revised_on = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.quotation.quotation_number} - Rev {self.revision_number}"
