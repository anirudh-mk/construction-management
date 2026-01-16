from django.db import models

from apps.utils.models.base import BaseModel


class EquipmentCategory(BaseModel):
    name = models.CharField(max_length=100)
    code = models.CharField(max_length=50, unique=True)
    is_active = models.BooleanField(default=True)

    def __str__(self):
        return self.name


class EquipmentStatus(BaseModel):
    name = models.CharField(max_length=100)
    code = models.CharField(max_length=50, unique=True)
    is_active = models.BooleanField(default=True)

    def __str__(self):
        return self.name


class EquipmentOwnershipType(BaseModel):
    name = models.CharField(max_length=100)
    code = models.CharField(max_length=50, unique=True)  # owned / rented
    is_active = models.BooleanField(default=True)

    def __str__(self):
        return self.name


class Equipment(BaseModel):
    name = models.CharField(max_length=255)
    code = models.CharField(max_length=50, unique=True)

    category = models.ForeignKey(EquipmentCategory, on_delete=models.PROTECT)
    status = models.ForeignKey(EquipmentStatus, on_delete=models.PROTECT)
    ownership_type = models.ForeignKey(EquipmentOwnershipType, on_delete=models.PROTECT)

    purchase_date = models.DateField(null=True, blank=True)
    purchase_cost = models.DecimalField(max_digits=12, decimal_places=2, null=True, blank=True)

    is_active = models.BooleanField(default=True)

    def __str__(self):
        return self.name


class RentalVendor(BaseModel):
    name = models.CharField(max_length=255)
    phone = models.CharField(max_length=50, blank=True)
    email = models.EmailField(blank=True)
    is_active = models.BooleanField(default=True)

    def __str__(self):
        return self.name


class RentalVendorAddress(BaseModel):
    vendor = models.ForeignKey(RentalVendor, on_delete=models.CASCADE, related_name="addresses")

    address_type = models.CharField(
        max_length=20,
        choices=AddressType.choices,
        default=AddressType.REGISTERED
    )

    address_line_1 = models.CharField(max_length=255)
    address_line_2 = models.CharField(max_length=255, blank=True)

    district = models.ForeignKey(District, on_delete=models.PROTECT)

    city = models.CharField(max_length=100)
    postal_code = models.CharField(max_length=20)

    latitude = models.DecimalField(max_digits=9, decimal_places=6, null=True, blank=True)
    longitude = models.DecimalField(max_digits=9, decimal_places=6, null=True, blank=True)

    is_primary = models.BooleanField(default=False)

    def __str__(self):
        return f"{self.vendor.name} - {self.city}"


class EquipmentRental(BaseModel):
    equipment = models.OneToOneField(
        Equipment,
        on_delete=models.CASCADE,
        related_name="rental_details"
    )

    vendor = models.ForeignKey(RentalVendor, on_delete=models.PROTECT)
    rental_start_date = models.DateField()
    rental_end_date = models.DateField(null=True, blank=True)

    rental_rate_per_day = models.DecimalField(max_digits=10, decimal_places=2)
    security_deposit = models.DecimalField(max_digits=12, decimal_places=2, null=True, blank=True)

    def __str__(self):
        return self.equipment.name
