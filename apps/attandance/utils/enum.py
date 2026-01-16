# apps/employee/utils/enums.py
from django.db import models


class AttendanceStatus(models.TextChoices):
    PRESENT = "present", "Present"
    ABSENT = "absent", "Absent"
    HALF_DAY = "half_day", "Half Day"
    OVERTIME = "overtime", "Overtime"
