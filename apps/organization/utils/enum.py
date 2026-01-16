from django.db import models


class AddressType(models.TextChoices):
    REGISTERED = "registered", "Registered Office"
    CORPORATE = "corporate", "Corporate Office"
    SITE = "site", "Site Address"
    BILLING = "billing", "Billing Address"
