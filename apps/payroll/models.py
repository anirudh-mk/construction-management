from django.db import models

from apps.utils.models.base import BaseModel


class PayrollPeriod(BaseModel):
    """
    Represents a payroll cycle.

    Typically monthly or weekly.
    Used to group payroll calculations and payments.
    """

    name = models.CharField(max_length=100)  # e.g. "Jan 2026"
    start_date = models.DateField()
    end_date = models.DateField()
    is_closed = models.BooleanField(default=False)

    def __str__(self):
        return self.name


class EmployeePayroll(BaseModel):
    """
    Stores calculated payroll for an employee
    for a specific site and payroll period.

    This is a calculated record, not a payment.
    """

    employee = models.ForeignKey(
        "employee.Employee",
        on_delete=models.CASCADE,
        related_name="payrolls"
    )

    site = models.ForeignKey(
        "site.Site",
        on_delete=models.CASCADE,
        related_name="payrolls"
    )

    payroll_period = models.ForeignKey(
        PayrollPeriod,
        on_delete=models.PROTECT,
        related_name="employee_payrolls"
    )

    total_days_worked = models.DecimalField(max_digits=5, decimal_places=2)
    daily_rate = models.DecimalField(max_digits=10, decimal_places=2)

    gross_amount = models.DecimalField(
        max_digits=12,
        decimal_places=2,
        help_text="days_worked × daily_rate"
    )

    deductions = models.DecimalField(
        max_digits=12,
        decimal_places=2,
        default=0
    )

    net_payable = models.DecimalField(
        max_digits=12,
        decimal_places=2
    )

    class Meta:
        unique_together = ("employee", "site", "payroll_period")

    def __str__(self):
        return f"{self.employee.name} - {self.site.name} ({self.payroll_period})"


class PayrollPayment(BaseModel):
    """
    Represents an actual payment made against an employee payroll.

    Supports partial payments, advances, and final settlements.
    """

    payroll = models.ForeignKey(
        EmployeePayroll,
        on_delete=models.CASCADE,
        related_name="payments"
    )

    amount = models.DecimalField(max_digits=12, decimal_places=2)
    payment_date = models.DateField()
    reference = models.CharField(max_length=100, blank=True)

    def __str__(self):
        return f"{self.payroll.employee.name} - {self.amount}"


class SitePayment(BaseModel):
    """
    Tracks payments received from clients for a site.

    Represents income, not profit.
    """

    site = models.ForeignKey(
        "site.Site",
        on_delete=models.CASCADE,
        related_name="payments"
    )

    amount = models.DecimalField(max_digits=14, decimal_places=2)
    payment_date = models.DateField()

    reference = models.CharField(max_length=100, blank=True)
    remarks = models.TextField(blank=True)

    def __str__(self):
        return f"{self.site.name} - {self.amount}"


class SiteExpense(BaseModel):
    """
    Represents any expense incurred at a site.

    Includes payroll, equipment rental, materials,
    transport, and miscellaneous costs.
    """

    EXPENSE_TYPE_CHOICES = [
        ("labor", "Labor"),
        ("equipment", "Equipment"),
        ("material", "Material"),
        ("transport", "Transport"),
        ("other", "Other"),
    ]

    site = models.ForeignKey(
        "site.Site",
        on_delete=models.CASCADE,
        related_name="expenses"
    )

    expense_type = models.CharField(
        max_length=20,
        choices=EXPENSE_TYPE_CHOICES
    )

    amount = models.DecimalField(max_digits=14, decimal_places=2)
    expense_date = models.DateField()

    reference = models.CharField(max_length=100, blank=True)
    remarks = models.TextField(blank=True)

    def __str__(self):
        return f"{self.site.name} - {self.expense_type}"
