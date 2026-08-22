from django.contrib.auth.decorators import login_required
from django.contrib.auth import authenticate, login, logout
from django.http import HttpResponseRedirect
from .models import User, Cycle, Assignment, Unavailability, TradeRequest, TradeBid
from django.db.models import Count, Q
from django.http import JsonResponse
from .utils import generate_schedule
from django.contrib import messages
from django.shortcuts import render
from django.urls import reverse
import datetime
import json


@login_required
def schedule_view(request):
    if request.user.is_scheduler or request.user.is_superuser:
        all_cycles = Cycle.objects.filter(is_generated=True).order_by('-start_date')
    else:
        all_cycles = Cycle.objects.filter(is_published=True).order_by('-start_date')

    # 2. Get the requested cycle
    requested_cycle_id = request.GET.get('cycle_id')
    if requested_cycle_id:
        current_cycle = all_cycles.filter(id=requested_cycle_id).first()
    else:
        current_cycle = all_cycles.first() if all_cycles.exists() else None

    # 3. Fetch all assignments for this cycle
    assignments_data = []
    if current_cycle:
        # .select_related('doctor') makes the database query lightning fast
        assignments = current_cycle.assignments.all().select_related('doctor')
        for a in assignments:
            day_num = (a.date - current_cycle.start_date).days + 1
            assignments_data.append({
                'day': day_num,
                'type': a.work_type,
                'doctor_name': a.doctor.username  # We grab the name to display on the calendar!
            })

    # 4. Pass the data to the HTML
    return render(request, "scheduler/schedule.html", {
        "cycle": current_cycle,
        "all_cycles": all_cycles,
        "assignments_data": assignments_data,
        "current_username": request.user.username  # Crucial for the "Show My Schedule" button!
    })


@login_required
def unavailability_view(request):
    current_cycle = Cycle.objects.last()

    if not current_cycle:
        return render(request, "scheduler/unavailability.html", {
            "error_message": "No active cycle found. Please contact the scheduler."
        })

    user_unavailabilities = Unavailability.objects.filter(
        doctor=request.user,
        cycle=current_cycle
    )

    unavailability_dict = {}
    for u in user_unavailabilities:
        day_number = (u.date - current_cycle.start_date).days + 1
        unavailability_dict[day_number] = u.availability_type

    return render(request, "scheduler/unavailability.html", {
        "cycle": current_cycle,
        "unavailability_data": unavailability_dict
    })


def login_view(request):
    if request.method == "POST":

        username = request.POST["username"]
        password = request.POST["password"]
        user = authenticate(request, username=username, password=password)

        # Check if authentication successful
        if user is not None:
            login(request, user)
            return HttpResponseRedirect(reverse("schedule"))
        else:
            return render(request, "scheduler/login.html", {
                "message": "Invalid username and/or password."
            })
    else:
        return render(request, "scheduler/login.html")


def logout_view(request):
    logout(request)
    return HttpResponseRedirect(reverse("login"))


@login_required
def api_log_unavailability(request):
    if request.method == "POST":
        data = json.loads(request.body)
        day_number = int(data.get("day"))
        unavailability_type = data.get("type")

        current_cycle = Cycle.objects.last()
        if not current_cycle:
            return JsonResponse({"error": "No cycle exists yet."}, status=400)

        exact_date = current_cycle.start_date + datetime.timedelta(days=day_number - 1)
        existing_record = Unavailability.objects.filter(doctor=request.user, date=exact_date, cycle=current_cycle).first()

        if unavailability_type == "Available":
            if existing_record:
                existing_record.delete()
            return JsonResponse({"message": "Day set back to Available!"}, status=200)

        total_used = Unavailability.objects.filter(doctor=request.user, cycle=current_cycle).count()

        # FIXED TYPO: request.user.allowed_unavailabilities (plural to match models.py)
        if not existing_record and total_used >= request.user.allowed_unavailability:
            return JsonResponse({
                "error": f"Limit reached! You can only request {request.user.allowed_unavailability} unavailabilities per cycle."
            }, status=400)


        Unavailability.objects.update_or_create(
            doctor=request.user,
            date=exact_date,
            cycle=current_cycle,
            defaults={'availability_type': unavailability_type}
        )

        return JsonResponse({"message": "Saved successfully!"}, status=200)

    return JsonResponse({"error": "POST request required."}, status=400)


@login_required
def scheduler_dashboard(request):
    if not request.user.is_scheduler and not request.user.is_superuser:
        return HttpResponseRedirect(reverse("schedule"))

    if request.method == "POST":
        action = request.POST.get("action")

        # 2. ACTION: Create a new Cycle
        if action == "create_cycle":
            start_date_str = request.POST.get("start_date")

            # Catch the dynamic shift numbers from the form
            shifts = int(request.POST.get("shifts_per_day", 2))
            ops = int(request.POST.get("ops_per_workday", 1))
            admins = int(request.POST.get("admins_per_workday", 2))

            if start_date_str:
                start_date = datetime.datetime.strptime(start_date_str, "%Y-%m-%d").date()

                # Calculate what the end date WILL be (start + 27 days)
                projected_end_date = start_date + datetime.timedelta(days=27)

                # Check for any existing cycles that overlap with these dates
                overlaps = Cycle.objects.filter(
                    start_date__lte=projected_end_date,
                    end_date__gte=start_date
                )

                if overlaps.exists():
                    messages.error(request, "Error: This cycle overlaps with an already existing cycle!")
                else:
                    # --- FIXED: Added scheduler=request.user back in! ---
                    Cycle.objects.create(
                        start_date=start_date,
                        end_date=projected_end_date,
                        shifts_per_day=shifts,
                        ops_per_workday=ops,
                        admins_per_workday=admins,
                        scheduler=request.user 
                    )
                    messages.success(request, "New Cycle successfully created!")

        # 3. ACTION: Trigger the generation algorithm
        elif action == "generate":
            cycle_id = request.POST.get("cycle_id")
            cycle = Cycle.objects.get(id=cycle_id)

            # Run the algorithm from utils.py
            success, msg = generate_schedule(cycle)

            if success:
                messages.success(request, msg)
            else:
                messages.error(request, msg)

        # 4. ACTION: Publish the Schedule
        elif action == "publish":
            cycle_id = request.POST.get("cycle_id")
            cycle = Cycle.objects.get(id=cycle_id)

            cycle.is_published = True
            cycle.save()
            messages.success(request, f"The schedule for {cycle.start_date.strftime('%b %d')} is now LIVE for all doctors!")

        return HttpResponseRedirect(reverse("scheduler_dashboard"))

    # GET request: Render the dashboard
    cycles = Cycle.objects.all().order_by('-start_date')
    return render(request, "scheduler/scheduler_dashboard.html", {
        "cycles": cycles
    })


@login_required
def edit_schedule_view(request, cycle_id):
    # Security Check
    if not request.user.is_scheduler and not request.user.is_superuser:
        return HttpResponseRedirect(reverse("schedule"))

    cycle = Cycle.objects.get(id=cycle_id)

    doctors_stats = User.objects.filter(is_on_vacation=False, is_superuser=False).annotate(
        admin_count=Count('assignments', filter=Q(assignments__cycle=cycle, assignments__work_type='Admin')),
        op_count=Count('assignments', filter=Q(assignments__cycle=cycle, assignments__work_type='Op')),
        shift_count=Count('assignments', filter=Q(assignments__cycle=cycle, assignments__work_type='Shift')),
        total_count=Count('assignments', filter=Q(assignments__cycle=cycle))
    ).order_by('username')

    doctors_list = list(User.objects.filter(is_on_vacation=False, is_superuser=False).values('id', 'username'))

    assignments = cycle.assignments.all()
    assignments_data = []

    for a in assignments:
        day_num = (a.date - cycle.start_date).days + 1
        assignments_data.append({
            'id': a.id,
            'day': day_num,
            'type': a.work_type,
            'doctor_id': a.doctor.id
        })

    # 4. Pass EVERYTHING to the template
    return render(request, "scheduler/edit_schedule.html", {
        "cycle": cycle,
        "doctors_stats": doctors_stats,
        "doctors_list": doctors_list,
        "assignments_data": assignments_data
    })


@login_required
def api_save_edits(request):
    if request.method == "POST" and (request.user.is_scheduler or request.user.is_superuser):
        data = json.loads(request.body)
        updates = data.get("updates", [])

        for update in updates:
            assignment_id = update.get("assignment_id")
            new_doctor_id = update.get("new_doctor_id")

            assignment = Assignment.objects.get(id=assignment_id)
            if str(assignment.doctor.id) != str(new_doctor_id):
                assignment.doctor_id = new_doctor_id
                assignment.save()

        return JsonResponse({"success": True})
    return JsonResponse({"success": False}, status=400)


@login_required
def trade_board_view(request):
    # Get the current active cycle
    cycle = Cycle.objects.filter(is_published=True).order_by('-start_date').first()

    if not cycle:
        return render(request, "scheduler/trade_board.html", {"error": "No active schedule available for trading."})

    open_trades = TradeRequest.objects.filter(cycle=cycle, trade_type='Open', status='Pending').exclude(requester=request.user)
    direct_trades = TradeRequest.objects.filter(cycle=cycle, trade_type='Direct', receiver=request.user, status='Pending')
    my_requests = TradeRequest.objects.filter(cycle=cycle, requester=request.user).prefetch_related('bids')
    my_assignments = Assignment.objects.filter(cycle=cycle, doctor=request.user).order_by('date')
    other_assignments = Assignment.objects.filter(cycle=cycle).exclude(doctor=request.user).select_related('doctor').order_by('date')
    
    return render(request, "scheduler/trade_board.html", {
        "cycle": cycle,
        "open_trades": open_trades,
        "direct_trades": direct_trades,
        "my_requests": my_requests,
        "my_assignments": my_assignments,
        "other_assignments": other_assignments
    })


@login_required
def api_trade_action(request):
    if request.method == "POST":
        data = json.loads(request.body)
        action = data.get("action")
        cycle_id = data.get("cycle_id")
        trades_used = TradeRequest.objects.filter(requester=request.user, cycle_id=cycle_id).count()

        if action in ["create_direct", "create_open"] and trades_used >= request.user.allowed_trades:
            return JsonResponse({"error": f"Limit reached! You can only initiate {request.user.allowed_trades} trades per cycle."}, status=400)

        if action == "create_direct":
            offered = Assignment.objects.get(id=data.get("offered_id"))
            target = Assignment.objects.get(id=data.get("target_id"))

            if offered.work_type != target.work_type:
                return JsonResponse({"error": f"You can only trade a {offered.work_type} shift for another {offered.work_type} shift."}, status=400)

            TradeRequest.objects.create(
                trade_type='Direct',
                cycle_id=cycle_id,
                requester=request.user,
                offered_assignment_id=offered.id,
                target_assignment_id=target.id,
                receiver_id=data.get("receiver_id")
            )
            return JsonResponse({"success": "Direct trade requested!"})

        elif action == "create_open":
            TradeRequest.objects.create(
                trade_type='Open',
                cycle_id=cycle_id,
                requester=request.user,
                offered_assignment_id=data.get("offered_id")
            )
            return JsonResponse({"success": "Open trade broadcasted to all doctors!"})

        elif action == "submit_bid":
            trade = TradeRequest.objects.get(id=data.get("trade_id"))
            bid_assignment = Assignment.objects.get(id=data.get("bid_assignment_id"))

            if trade.offered_assignment.work_type != bid_assignment.work_type:
                return JsonResponse({"error": f"You must bid with a {trade.offered_assignment.work_type} shift."}, status=400)

            TradeBid.objects.create(
                trade_request_id=trade.id,
                bidder=request.user,
                bid_assignment_id=bid_assignment.id
            )
            return JsonResponse({"success": "Bid submitted successfully!"})

        elif action == "accept_trade":
            trade = TradeRequest.objects.get(id=data.get("trade_id"))
            if trade.trade_type == 'Direct':
                offered = trade.offered_assignment
                target = trade.target_assignment
            else: # It's an Open Trade, so we must accept a specific bid
                bid = TradeBid.objects.get(id=data.get("bid_id"))
                offered = trade.offered_assignment
                target = bid.bid_assignment
                bid.status = 'Accepted'
                bid.save()
                trade.bids.exclude(id=bid.id).update(status='Rejected')

            doc1 = offered.doctor
            doc2 = target.doctor

            offered.doctor = doc2
            target.doctor = doc1

            offered.save()
            target.save()

            trade.status = 'Completed'
            trade.save()
            return JsonResponse({"success": "Trade completed! Schedule has been updated."})

    return JsonResponse({"error": "Invalid request"}, status=400)


@login_required
def profile_view(request):
    # Handle the Vacation Toggle button
    if request.method == "POST":
        action = request.POST.get("action")
        if action == "toggle_vacation":
            request.user.is_on_vacation = not request.user.is_on_vacation
            request.user.save()
            
            status = "ON (You will be excluded from future schedules)" if request.user.is_on_vacation else "OFF (You are available for scheduling)"
            messages.success(request, f"Vacation mode is now {status}.")
            return HttpResponseRedirect(reverse("profile"))

    # Fetch the current active cycle to calculate their limits
    current_cycle = Cycle.objects.filter(is_published=True).order_by('-start_date').first()
    
    used_unavailabilities = 0
    used_trades = 0
    unavailability_pct = 0
    trades_pct = 0
    
    if current_cycle:
        # Count what they have used
        used_unavailabilities = Unavailability.objects.filter(doctor=request.user, cycle=current_cycle).count()
        used_trades = TradeRequest.objects.filter(requester=request.user, cycle=current_cycle).count()

        # FIXED: Removed the "s" from allowed_unavailability
        if getattr(request.user, 'allowed_unavailability', 3) > 0:
            unavailability_pct = int((used_unavailabilities / request.user.allowed_unavailability) * 100)
            
        if getattr(request.user, 'allowed_trades', 3) > 0:
            trades_pct = int((used_trades / request.user.allowed_trades) * 100)

    return render(request, "scheduler/profile.html", {
        "cycle": current_cycle,
        "used_unavailabilities": used_unavailabilities,
        "used_trades": used_trades,
        "unavailability_pct": unavailability_pct,
        "trades_pct": trades_pct,
    })
