from django.conf import settings

from apps.utils.models.base import BaseModel


class Employee(BaseModel):
    ROLE_CHOICES = [
        ("welder", "Welder"),
        ("mason", "Mason"),
        ("supervisor", "Supervisor"),
        ("electrician", "Electrician"),
        ("helper", "Helper"),
    ]

    STATUS_CHOICES = [
        ("active", "Active"),
        ("inactive", "Inactive"),
    ]

    company = models.ForeignKey(Company, on_delete=models.CASCADE)
    user = models.OneToOneField(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True
    )
    name = models.CharField(max_length=255)
    photo = models.ImageField(upload_to="employees/", blank=True, null=True)
    role = models.CharField(max_length=50, choices=ROLE_CHOICES)
    status = models.CharField(max_length=20, choices=STATUS_CHOICES)
    daily_wage = models.DecimalField(max_digits=10, decimal_places=2)
    current_site = models.ForeignKey(
        Site,
        on_delete=models.SET_NULL,
        null=True,
        blank=True
    )

    def __str__(self):
        return self.name
