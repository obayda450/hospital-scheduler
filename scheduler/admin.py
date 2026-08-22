from django.contrib import admin
from django.contrib.auth.admin import UserAdmin
from .models import User, Cycle, Assignment, Unavailability, ShiftBalance, TradeRequest


class CustomUserAdmin(UserAdmin):
    fieldsets = UserAdmin.fieldsets + (
        ('Scheduling Info', {'fields': ('is_on_vacation', 'is_scheduler', 'allowed_trades', 'allowed_unavailability')}),
    )

    list_display = UserAdmin.list_display + ('is_on_vacation', 'is_scheduler', 'allowed_trades')


admin.site.register(User, CustomUserAdmin)
admin.site.register(Unavailability)
admin.site.register(ShiftBalance)


@admin.register(Assignment)
class AssignmentAdmin(admin.ModelAdmin):

    list_display = ('doctor', 'date', 'work_type', 'cycle')

    list_filter = ('doctor', 'work_type', 'cycle')

    search_fields = ('doctor__username', 'doctor__first_name', 'doctor__last_name', 'work_type')


@admin.register(TradeRequest)
class TradeRequestAdmin(admin.ModelAdmin):
    list_display = ('requester', 'receiver', 'cycle', 'status', 'created_at')
    list_filter = ('status', 'cycle')


@admin.register(Cycle)
class CycleAdmin(admin.ModelAdmin):
    list_display = ('start_date', 'end_date', 'is_published', 'shifts_per_day', 'ops_per_workday', 'admins_per_workday')
    # This allows you to easily edit them from the main admin list view if needed!
    list_editable = ('shifts_per_day', 'ops_per_workday', 'admins_per_workday')
