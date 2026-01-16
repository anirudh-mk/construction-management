from django.db import models

from apps.organization.utils.enum import AddressType
from apps.shared.models import District
from apps.utils.models.base import BaseModel


class OrganizationType(BaseModel):
    name = models.CharField(max_length=255)
    code = models.CharField(max_length=50, unique=True)

    class Meta:
        verbose_name = "Organization Type"
        verbose_name_plural = "Organization Types"
        ordering = ["name"]

    def __str__(self):
        return self.name


class Organization(BaseModel):
    name = models.CharField(max_length=255)
    logo = models.ImageField(
        upload_to="company_logos/",
        blank=True,
        null=True
    )
    type = models.ForeignKey(
        OrganizationType,
        on_delete=models.PROTECT,
        related_name="organizations"
    )
    is_active = models.BooleanField(default=True)

    class Meta:
        ordering = ["name"]
        indexes = [
            models.Index(fields=["is_active"]),
        ]

    def __str__(self):
        return self.name


class OrganizationAddress(BaseModel):
    organization = models.ForeignKey(
        Organization,
        on_delete=models.CASCADE,
        related_name="addresses"
    )

    address_type = models.CharField(
        max_length=20,
        choices=AddressType.choices,
        default=AddressType.REGISTERED
    )

    address_line_1 = models.CharField(max_length=255)
    address_line_2 = models.CharField(max_length=255, blank=True)

    district = models.ForeignKey(
        District,
        on_delete=models.PROTECT,
        related_name="organization_addresses"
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

    is_primary = models.BooleanField(default=False)

    class Meta:
        ordering = ["-is_primary", "city"]
        indexes = [
            models.Index(fields=["address_type"]),
            models.Index(fields=["postal_code"]),
            models.Index(fields=["latitude", "longitude"]),
        ]

    def __str__(self):
        return f"{self.organization.name} - {self.city}"
