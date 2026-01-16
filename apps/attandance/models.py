from django.db import models

from apps.attandance.utils.enum import AttendanceStatus
from apps.utils.models.base import BaseModel


class EmployeeAttendance(BaseModel):
    """
    Records daily attendance of an employee at a specific site.

    This model is the authoritative source for:
    - payroll calculations
    - workforce tracking
    - site productivity analysis
    """

    employee = models.ForeignKey(
        "employee.Employee",
        on_delete=models.CASCADE,
        related_name="attendances"
    )

    site = models.ForeignKey(
        "site.Site",
        on_delete=models.CASCADE,
        related_name="attendances"
    )

    date = models.DateField()

    status = models.CharField(
        max_length=20,
        choices=AttendanceStatus.choices,
        default=AttendanceStatus.PRESENT
    )

    check_in_time = models.TimeField(null=True, blank=True)
    check_out_time = models.TimeField(null=True, blank=True)

    working_hours = models.DecimalField(
        max_digits=4,
        decimal_places=2,
        default=0,
        help_text="Total hours worked for the day"
    )

    overtime_hours = models.DecimalField(
        max_digits=4,
        decimal_places=2,
        default=0
    )

    remarks = models.TextField(blank=True)

    marked_by = models.ForeignKey(
        "employee.Employee",
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="attendance_marked"
    )

    class Meta:
        unique_together = ("employee", "site", "date")
        ordering = ["-date"]
        indexes = [
            models.Index(fields=["date"]),
            models.Index(fields=["status"]),
        ]

    def __str__(self):
        return f"{self.employee.name} - {self.date} ({self.status})"
