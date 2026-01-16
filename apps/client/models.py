from django.db import models

from apps.organization.utils.enum import AddressType
from apps.shared.models import District
from apps.utils.models.base import BaseModel


class Client(BaseModel):
    """
    Represents a client for whom construction work is executed.

    A client may own multiple sites and is the source
    of incoming payments and contractual obligations.
    """

    name = models.CharField(max_length=255)
    code = models.CharField(
        max_length=50,
        unique=True,
        help_text="Unique client identifier"
    )

    email = models.EmailField(blank=True)
    phone = models.CharField(max_length=50, blank=True)

    is_active = models.BooleanField(default=True)

    def __str__(self):
        return self.name


class ClientAddress(BaseModel):
    """
    Stores address details for a client.

    Structured similarly to SiteAddress and OrganizationAddress
    to maintain consistency across the system.
    """

    client = models.ForeignKey(
        Client,
        on_delete=models.CASCADE,
        related_name="addresses"
    )

    address_type = models.CharField(
        max_length=20,
        choices=AddressType.choices,
        default=AddressType.BILLING
    )

    address_line_1 = models.CharField(max_length=255)
    address_line_2 = models.CharField(max_length=255, blank=True)

    district = models.ForeignKey(
        District,
        on_delete=models.PROTECT
    )

    city = models.CharField(max_length=100)
    postal_code = models.CharField(max_length=20)

    latitude = models.DecimalField(max_digits=9, decimal_places=6, null=True, blank=True)
    longitude = models.DecimalField(max_digits=9, decimal_places=6, null=True, blank=True)

    is_primary = models.BooleanField(default=True)

    def __str__(self):
        return f"{self.client.name} - {self.city}"


class ClientContact(BaseModel):
    """
    Stores individual contact persons for a client.

    Useful when clients have multiple stakeholders
    (owners, engineers, finance, site coordinators).
    """

    client = models.ForeignKey(
        Client,
        on_delete=models.CASCADE,
        related_name="contacts"
    )

    name = models.CharField(max_length=255)
    designation = models.CharField(max_length=100, blank=True)
    phone = models.CharField(max_length=50, blank=True)
    email = models.EmailField(blank=True)

    is_primary = models.BooleanField(default=False)

    def __str__(self):
        return f"{self.name} ({self.client.name})"
