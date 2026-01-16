from django.db import models

from apps.client.models import Client
from apps.organization.utils.enum import AddressType
from apps.shared.models import District
from apps.utils.models.base import BaseModel


class Site(BaseModel):
    """
    Represents a physical construction site.

    A Site is the central entity for operational tracking.
    It links organizations, employees, equipment, addresses,
    progress updates, and notes under a single construction unit.
    """
    name = models.CharField(max_length=255)
    code = models.CharField(max_length=50, unique=True)
    is_active = models.BooleanField(default=True)

    def __str__(self):
        return self.name


class SiteOrganizationLink(BaseModel):
    """
    Associates organizations with a site.

    Used to represent multiple organizations participating
    in the same site (e.g. owner, contractor, subcontractor).
    """
    site = models.ForeignKey(Site, on_delete=models.CASCADE)
    organization = models.ForeignKey("organization.Organization", on_delete=models.CASCADE)

    class Meta:
        unique_together = ("site", "organization")


class SiteEmployeeLink(BaseModel):
    """
    Links employees to a site.

    Defines workforce allocation and is used by attendance,
    payroll, and supervision workflows.
    """
    site = models.ForeignKey(Site, on_delete=models.CASCADE)
    employee = models.ForeignKey("employee.Employee", on_delete=models.CASCADE)

    class Meta:
        unique_together = ("site", "employee")


class SiteEquipmentLink(BaseModel):
    """
    Tracks equipment assignment to a site.

    Records which equipment is present at a site,
    who it is assigned to, and assignment duration.
    Serves as the basis for utilization and availability tracking.
    """
    site = models.ForeignKey(Site, on_delete=models.CASCADE)
    equipment = models.ForeignKey("equipment.Equipment", on_delete=models.CASCADE)

    assigned_to = models.ForeignKey(
        "employee.Employee",
        on_delete=models.SET_NULL,
        null=True,
        blank=True
    )

    assigned_at = models.DateTimeField(null=True, blank=True)
    returned_at = models.DateTimeField(null=True, blank=True)

    def __str__(self):
        return f"{self.site} - {self.equipment}"


class SiteClientLink(BaseModel):
    """
    Associates a site with its client.

    Represents the contractual relationship between
    a site and a client, including contract value.
    """

    site = models.OneToOneField(
        Site,
        on_delete=models.CASCADE,
        related_name="client_link"
    )

    client = models.ForeignKey(
        Client,
        on_delete=models.PROTECT,
        related_name="site_links"
    )

    contract_value = models.DecimalField(
        max_digits=14,
        decimal_places=2,
        help_text="Total agreed contract value"
    )

    contract_start_date = models.DateField()
    contract_end_date = models.DateField(null=True, blank=True)

    remarks = models.TextField(blank=True)

    def __str__(self):
        return f"{self.site.name} - {self.client.name}"


class SiteAddress(BaseModel):
    """
    Stores physical address details for a construction site.

    Uses District as the normalized geographic reference.
    Includes latitude and longitude to support mapping,
    nearby-site search, and geo-based logic.
    """
    site = models.ForeignKey(
        "site.Site",
        on_delete=models.CASCADE,
        related_name="addresses"
    )

    address_type = models.CharField(
        max_length=20,
        choices=AddressType.choices,
        default=AddressType.SITE
    )

    address_line_1 = models.CharField(max_length=255)
    address_line_2 = models.CharField(max_length=255, blank=True)

    district = models.ForeignKey(
        District,
        on_delete=models.PROTECT,
        related_name="site_addresses"
    )

    city = models.CharField(max_length=100)
    postal_code = models.CharField(max_length=20)

    latitude = models.DecimalField(
        max_digits=9,
        decimal_places=6,
        null=True,
        blank=True
    )
    longitude = models.DecimalField(
        max_digits=9,
        decimal_places=6,
        null=True,
        blank=True
    )

    is_primary = models.BooleanField(default=True)

    class Meta:
        verbose_name = "Site Address"
        verbose_name_plural = "Site Addresses"
        ordering = ["-is_primary", "city"]
        indexes = [
            models.Index(fields=["latitude", "longitude"]),
            models.Index(fields=["postal_code"]),
        ]

    def __str__(self):
        return f"{self.site.name} - {self.city}"


class SiteProgressTemplate(BaseModel):
    """
    Defines a reusable checklist template for site progress tracking.

    Templates represent construction phases or work categories
    and are reused across multiple sites.
    """

    name = models.CharField(max_length=255)
    description = models.TextField(blank=True)
    is_active = models.BooleanField(default=True)

    def __str__(self):
        return self.name


class SiteProgressChecklistItem(BaseModel):
    """
    Represents an individual work item within a progress template.

    Each item corresponds to a specific construction activity
    that can be tracked for completion and progress.
    """

    template = models.ForeignKey(
        SiteProgressTemplate,
        on_delete=models.CASCADE,
        related_name="items"
    )

    title = models.CharField(max_length=255)
    order = models.PositiveIntegerField(default=0)
    is_mandatory = models.BooleanField(default=True)

    def __str__(self):
        return self.title

    class Meta:
        ordering = ["order"]


class SiteProgressEntry(BaseModel):
    """
    Captures a progress snapshot for a site on a specific date.

    Combines checklist status, completion percentage,
    and remarks to represent site progress at a point in time.
    """

    site = models.ForeignKey(
        "site.Site",
        on_delete=models.CASCADE,
        related_name="progress_entries"
    )

    template = models.ForeignKey(
        SiteProgressTemplate,
        on_delete=models.PROTECT
    )

    date = models.DateField()
    overall_completion_percentage = models.DecimalField(
        max_digits=5,
        decimal_places=2,
        help_text="Overall completion percentage for this phase"
    )

    remarks = models.TextField(blank=True)

    class Meta:
        unique_together = ("site", "template", "date")
        ordering = ["-date"]

    def __str__(self):
        return f"{self.site.name} - {self.template.name} ({self.date})"


class SiteProgressItemStatus(BaseModel):
    """
    Tracks the completion state of a checklist item
    for a specific site progress entry.

    Supports partial completion, per-item notes,
    and detailed progress analysis.
    """

    progress_entry = models.ForeignKey(
        SiteProgressEntry,
        on_delete=models.CASCADE,
        related_name="item_statuses"
    )

    checklist_item = models.ForeignKey(
        SiteProgressChecklistItem,
        on_delete=models.PROTECT
    )

    is_completed = models.BooleanField(default=False)
    completion_percentage = models.DecimalField(
        max_digits=5,
        decimal_places=2,
        default=0
    )

    notes = models.TextField(blank=True)

    class Meta:
        unique_together = ("progress_entry", "checklist_item")

    def __str__(self):
        return f"{self.checklist_item.title} - {self.progress_entry.site.name}"


class SiteNote(BaseModel):
    """
    Stores unstructured notes related to a site.

    Used for observations, issues, safety notes,
    supervisor remarks, and client-related comments.
    """

    site = models.ForeignKey(
        "site.Site",
        on_delete=models.CASCADE,
        related_name="notes"
    )

    title = models.CharField(max_length=255)
    note = models.TextField()

    is_important = models.BooleanField(default=False)

    def __str__(self):
        return self.title
