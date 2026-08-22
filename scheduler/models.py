from django.db import models
import datetime
from django.contrib.auth.models import AbstractUser
# Create your models here.


class User(AbstractUser):
    is_on_vacation = models.BooleanField(default=False)
    is_scheduler = models.BooleanField(default=False)
    allowed_trades = models.IntegerField(default=3)
    allowed_unavailability = models.IntegerField(default=3)


class Cycle(models.Model):
    start_date = models.DateField()
    end_date = models.DateField(blank=True, null=True)
    scheduler = models.ForeignKey(User, on_delete=models.CASCADE, related_name="scheduler")
    is_published = models.BooleanField(default=False)
    is_generated = models.BooleanField(default=False)
    shifts_per_day = models.IntegerField(default=2, help_text="Number of 'Shift' roles needed every day (incl. weekends).")
    ops_per_workday = models.IntegerField(default=1, help_text="Number of 'Op' roles needed on workdays (Sun-Thu).")
    admins_per_workday = models.IntegerField(default=2, help_text="Number of 'Admin' roles needed on workdays (Sun-Thu).")

    def __str__(self):
        return f"Cycle: {self.start_date} to {self.end_date}"

    def save(self, *args, **kwargs):
        if self.start_date and not self.end_date:
            self.end_date = self.start_date + datetime.timedelta(days=27)
        super().save(*args, **kwargs)


class Assignment(models.Model):
    WORK_CHOICES = [
        ('Admin', 'Administrative'),
        ('Op', 'Operations'),
        ('Shift', 'Shift')
    ]
    doctor = models.ForeignKey(User, on_delete=models.CASCADE, related_name="assignments")
    date = models.DateField()
    work_type = models.CharField(max_length=10, choices=WORK_CHOICES)
    cycle = models.ForeignKey(Cycle, on_delete=models.CASCADE, related_name="assignments")


class Unavailability(models.Model):
    AVAILABILITY_CHOICES = [
        ('All', 'Unavailable for all work'),
        ('Day', 'Unavailable for Admin and Operations'),
        ('Night', 'Unavailable for Shifts'),
    ]
    doctor = models.ForeignKey(User, on_delete=models.CASCADE, related_name="unavailability")
    date = models.DateField()
    availability_type = models.CharField(max_length=10, choices=AVAILABILITY_CHOICES)
    cycle = models.ForeignKey(Cycle, on_delete=models.CASCADE, related_name="unavailability")


class ShiftBalance(models.Model):
    doctor = models.OneToOneField(User, on_delete=models.CASCADE, related_name="shiftBalance")
    owes = models.IntegerField(default=0)


class TradeRequest(models.Model):
    TRADE_TYPES = (
        ('Direct', 'Direct Trade'),
        ('Open', 'Open Trade')
    )
    STATUS_CHOICES = (
        ('Pending', 'Pending'),
        ('Completed', 'Completed'),
        ('Rejected', 'Rejected')
    )

    trade_type = models.CharField(max_length=10, choices=TRADE_TYPES, default='Direct')
    cycle = models.ForeignKey(Cycle, on_delete=models.CASCADE, related_name="trades")
    requester = models.ForeignKey(User, on_delete=models.CASCADE, related_name="trades_requested")
    offered_assignment = models.ForeignKey(Assignment, on_delete=models.CASCADE, related_name="offered_in_trades")
    receiver = models.ForeignKey(User, on_delete=models.CASCADE, related_name="trades_received", null=True, blank=True)
    target_assignment = models.ForeignKey(Assignment, on_delete=models.CASCADE, related_name="targeted_in_trades", null=True, blank=True)
    status = models.CharField(max_length=10, choices=STATUS_CHOICES, default='Pending')
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.trade_type} Trade by {self.requester.username} ({self.status})"


class TradeBid(models.Model):
    trade_request = models.ForeignKey(TradeRequest, on_delete=models.CASCADE, related_name="bids")
    bidder = models.ForeignKey(User, on_delete=models.CASCADE, related_name="trade_bids")
    bid_assignment = models.ForeignKey(Assignment, on_delete=models.CASCADE, related_name="bids_offered")
    status = models.CharField(max_length=10, choices=[('Pending','Pending'), ('Accepted','Accepted'), ('Rejected','Rejected')], default='Pending')
    created_at = models.DateTimeField(auto_now_add=True)
