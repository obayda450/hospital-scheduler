from django.urls import path
from . import views

urlpatterns = [
    path("", views.schedule_view, name="schedule"),
    path("unavailability/", views.unavailability_view, name="unavailability"),
    path("login/", views.login_view, name="login"),
    path("logout/", views.logout_view, name="logout"),
    path("api/unavailability/", views.api_log_unavailability, name="api_unavailability"),
    path("scheduler-dashboard/", views.scheduler_dashboard, name="scheduler_dashboard"),
    path("scheduler-dashboard/edit/<int:cycle_id>/", views.edit_schedule_view, name="edit_schedule"),
    path("api/save_edits/", views.api_save_edits, name="api_save_edits"),
    path("trade-board/", views.trade_board_view, name="trade_board"),
    path("api/trade_action/", views.api_trade_action, name="api_trade_action"),
    path('profile/', views.profile_view, name='profile'),
]
