import datetime
from .models import User, Assignment, Unavailability


def generate_schedule(cycle):
    active_doctors = list(User.objects.filter(is_on_vacation=False).order_by('?'))

    if not active_doctors:
        return False, "No active doctors available."

    Assignment.objects.filter(cycle=cycle).delete()

    shift_counts = {}
    for doc in active_doctors:

        historical_shifts = Assignment.objects.filter(doctor=doc, work_type='Shift').count()

        shift_counts[doc.id] = {
            'Admin': 0,
            'Op': 0,
            'Shift': historical_shifts,
            'total': historical_shifts
        }


    cycle_length = (cycle.end_date - cycle.start_date).days + 1

    for day_offset in range(cycle_length):
        current_date = cycle.start_date + datetime.timedelta(days=day_offset)
        is_workday = current_date.weekday() in [6, 0, 1, 2, 3]


        required_slots = []

        for _ in range(cycle.shifts_per_day):
            required_slots.append('Shift')

        if is_workday:
            for _ in range(cycle.ops_per_workday):
                required_slots.append('Op')
            for _ in range(cycle.admins_per_workday):
                required_slots.append('Admin')


        day_shift_doctors = set()
        night_shift_doctors = set()

        for work_type in required_slots:
            is_day_pos = work_type in ['Admin', 'Op']

            eligible_candidates = []
            for d in active_doctors:
                if is_day_pos and d.id in day_shift_doctors:
                    continue
                if not is_day_pos and d.id in night_shift_doctors:
                    continue
                eligible_candidates.append(d)

            eligible_candidates.sort(key=lambda d: (
                shift_counts[d.id][work_type],
                shift_counts[d.id]['total']
            ))

            assigned_doctor = None

            for doctor in eligible_candidates:
                unavail = Unavailability.objects.filter(doctor=doctor, date=current_date, cycle=cycle).first()

                is_blocked = False
                if unavail:
                    u_type = unavail.availability_type
                    if u_type == 'All':
                        is_blocked = True
                    elif u_type == 'Day' and is_day_pos:
                        is_blocked = True
                    elif u_type == 'Night' and not is_day_pos:
                        is_blocked = True

                if not is_blocked:
                    assigned_doctor = doctor
                    break


            if assigned_doctor:
                Assignment.objects.create(
                    doctor=assigned_doctor, 
                    date=current_date,
                    work_type=work_type, 
                    cycle=cycle
                )
                if is_day_pos:
                    day_shift_doctors.add(assigned_doctor.id)
                else:
                    night_shift_doctors.add(assigned_doctor.id)

                shift_counts[assigned_doctor.id][work_type] += 1
                shift_counts[assigned_doctor.id]['total'] += 1

    cycle.is_generated = True
    cycle.save()

    return True, "Schedule successfully generated!"