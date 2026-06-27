from django.shortcuts import render, redirect
from django.contrib import messages
from django.http import HttpResponse
from .models import Student, Attendance
import face_recognition
import os
import csv
import logging
import traceback
import uuid
import json
from django.utils import timezone
from django.conf import settings
from django.db.models import Count, Q, Exists, OuterRef
from django.core.paginator import Paginator, EmptyPage, PageNotAnInteger
from datetime import datetime, timedelta

logger = logging.getLogger(__name__)
def index(request):
    """Hub Page."""
    return render(request, 'index.html')

def identify_student(request):
    """Step 1 of Mark Attendance: Enter Roll Number."""
    try:
        if request.method == 'POST':
            student_id = request.POST.get('student_id', '').strip()
            logger.debug(f"Processing student ID: {student_id}")
            
            if not student_id:
                raise ValueError("Empty student ID")
            
            # Change: Removed .get() to use filter().first() to avoid crash if duplicate
            student = Student.objects.filter(student_id=student_id).first()
            
            if not student:
                 logger.error("Student ID not found in database")
                 messages.error(request, 'Student ID not found')
                 return render(request, 'mark_attendance.html')

            logger.info(f"Student found: {student.name}")
            form = AttendanceForm(initial={'student_id': student.student_id})
            # Step 2: Render Camera Page
            return render(request, 'attendance.html', {'student': student, 'form': form})
            
        return render(request, 'mark_attendance.html')
    
    except Exception as e:
        logger.error(f"Identify Error: {str(e)}\n{traceback.format_exc()}")
        messages.error(request, 'System error occurred')
    return render(request, 'mark_attendance.html')


from .forms import AttendanceForm

def mark_attendance(request):
    try:
        if request.method == 'POST':
            form = AttendanceForm(request.POST, request.FILES)
            if form.is_valid():
                logger.debug("Starting attendance marking process")
                student_id = form.cleaned_data['student_id']
                selfie = form.cleaned_data['selfie']
                
                # Geo-Fencing
                latitude = request.POST.get('latitude')
                longitude = request.POST.get('longitude')
                
                # Optional: Validate Location (Example: College Coordinates)
                # COLLEGE_LAT = 30.3753
                # COLLEGE_LON = 69.3451
                # Check distance...

                
                student = Student.objects.get(student_id=student_id)
                logger.debug(f"Processing student: {student.name}")

                # Check for duplicate attendance
                today = timezone.now().date()
                if Attendance.objects.filter(student=student, date__date=today).exists():
                    logger.warning(f"Duplicate attendance attempt for {student.name}")
                    messages.warning(request, f'Attendance already marked for {student.name} today.')
                    return redirect('index')
                
                # Temporary file handling
                temp_dir = os.path.join(settings.MEDIA_ROOT, 'temp')
                os.makedirs(temp_dir, exist_ok=True)
                temp_path = os.path.join(temp_dir, f'selfie_{uuid.uuid4()}.jpg')
                
                # Save uploaded file
                try:
                    with open(temp_path, 'wb+') as f:
                        for chunk in selfie.chunks():
                            f.write(chunk)
                    logger.debug(f"Selfie saved to: {temp_path}")
                except Exception as e:
                    logger.error(f"Failed to save selfie: {str(e)}")
                    messages.error(request, "Failed to process uploaded image")
                    return redirect('index')
                
                # Face recognition process
                try:
                    logger.debug("Loading registered face")
                    known_encoding = None
                    
                    # Optimization: Use cached encoding if available
                    if student.face_encoding:
                        try:
                            known_encoding = json.loads(student.face_encoding)
                            # Convert list back to numpy array if strict type needed, 
                            # but face_recognition methods generally accept lists of floats.
                        except Exception as e:
                            logger.error(f"Error loading cached encoding: {e}")
                    
                    # Fallback: Calculate if not cached
                    if not known_encoding:
                        known_image = face_recognition.load_image_file(student.face_image.path)
                        known_encodings_list = face_recognition.face_encodings(known_image)
                        
                        if not known_encodings_list:
                            logger.error("No face detected in registered image")
                            raise ValueError("No face detected in registered image")
                        known_encoding = known_encodings_list[0]
                        
                        # Cache it for future
                        try:
                            student.face_encoding = json.dumps(known_encoding.tolist())
                            student.save(update_fields=['face_encoding'])
                        except Exception as e:
                            logger.error(f"Failed to cache encoding: {e}")
                    
                    logger.debug("Processing selfie")
                    unknown_image = face_recognition.load_image_file(temp_path)
                    unknown_encodings = face_recognition.face_encodings(unknown_image)
                    
                    if not unknown_encodings:
                        logger.error("No face detected in selfie")
                        raise ValueError("No face detected in selfie")
                    unknown_encoding = unknown_encodings[0]
                    
                    # Compare faces with adjusted tolerance
                    match = face_recognition.compare_faces(
                        [known_encoding],
                        unknown_encoding,
                        tolerance=0.5
                    )[0]
                    
                    if match:
                        logger.info(f"Face match successful for {student.name}")
                        logger.info(f"Face match successful for {student.name}")
                        Attendance.objects.create(
                            student=student,
                            latitude=latitude if latitude else None,
                            longitude=longitude if longitude else None
                        )
                        messages.success(request, f'Attendance marked for {student.name}!')
                        logger.debug("Attendance record created in database")
                    else:
                        logger.warning("Face mismatch detected")
                        messages.error(request, 'Face verification failed')
                    
                except Exception as e:
                    logger.error(f"Face processing error: {str(e)}\n{traceback.format_exc()}")
                    messages.error(request, f'Error processing images: {str(e)}')
                
                # Cleanup temporary files
                if os.path.exists(temp_path):
                    try:
                        os.remove(temp_path)
                        logger.debug("Temporary file removed")
                    except Exception as e:
                        logger.error(f"Failed to remove temporary file: {str(e)}")
                
                return redirect('index')
            else:
                logger.error(f"Invalid form submission: {form.errors}")
                messages.error(request, f"Invalid form submission: {form.errors}")
                return redirect('index')
        
        # Handle non-POST requests
        logger.warning("Non-POST request to mark_attendance")
        messages.error(request, "Invalid request method")
        return redirect('index')
    
    except Student.DoesNotExist:
        logger.error(f"Student ID {student_id} not found")
        messages.error(request, 'Student not found')
        return redirect('index')
    except Exception as e:
        logger.critical(f"System failure: {str(e)}\n{traceback.format_exc()}")
        messages.error(request, f'Critical system error: {str(e)}')
        return redirect('index')

# Student Management Views (CRUD)

from django.shortcuts import get_object_or_404
from django.contrib.auth.decorators import login_required, user_passes_test
from .forms import StudentForm

# Security Check: User must be logged in AND be a superuser
def is_admin(user):
    return user.is_authenticated and user.is_superuser

@login_required
@user_passes_test(is_admin)
def student_list(request):
    """Dashboard view to list all students with stats, search, pagination, and status logic."""
    # --- 1. Date Range Handling ---
    start_date_str = request.GET.get('start_date')
    end_date_str = request.GET.get('end_date')
    today = timezone.now().date()
    
    # Defaults: Start of current month to Today
    default_start = today.replace(day=1)
    
    try:
        if start_date_str:
            start_date = timezone.datetime.strptime(start_date_str, "%Y-%m-%d").date()
        else:
            start_date = default_start
            
        if end_date_str:
            end_date = timezone.datetime.strptime(end_date_str, "%Y-%m-%d").date()
        else:
            end_date = today
    except ValueError:
        start_date = default_start
        end_date = today

    # Context variables for template
    context_start_date = start_date.strftime("%Y-%m-%d")
    context_end_date = end_date.strftime("%Y-%m-%d")

    # --- 2. Calculate Total Working Days (in Range) ---
    total_working_days = Attendance.objects.filter(
        date__date__gte=start_date, 
        date__date__lte=end_date
    ).dates('date', 'day').count()
    
    if total_working_days == 0:
        total_working_days = 1 # Avoid division by zero

    # --- 3. Query & Annotations ---
    # Annotate 'present_count' for the selected date range
    # Annotate 'is_present' for TODAY (for status toggle)
    
    attendance_today = Attendance.objects.filter(student=OuterRef('pk'), date__date=today)
    
    # Filter by Approved only
    students = Student.objects.filter(is_approved=True).annotate(
        present_count=Count('attendance', filter=Q(attendance__date__date__gte=start_date, attendance__date__date__lte=end_date)),
        is_present=Exists(attendance_today)
    ).order_by('student_id')

    # Pending Count for Badge
    pending_count = Student.objects.filter(is_approved=False).count()

    # Apply Search Filter (if any)
    search_query = request.GET.get('q')
    if search_query:
        students = students.filter(
            Q(name__icontains=search_query) | 
            Q(student_id__icontains=search_query)
        )

    # Apply Status Filter
    status_filter = request.GET.get('status', 'all')
    
    # Note: Status filter applies effectively to the paginated set in template logic or here?
    # Original logic annotated 'is_present'.
    if status_filter == 'present':
        students = students.filter(is_present=True)
    elif status_filter == 'absent':
        students = students.filter(is_present=False)

    # Defaulter Filter (< 75%)
    # We can do this in Python after pagination for current page, OR DB level.
    # DB Level is better for "Show ALL Defaulters".
    # Logic: present_count < (0.75 * total_working_days)
    
    show_defaulters = request.GET.get('defaulters') == 'true'
    if show_defaulters:
        # F expression for comparison
        from django.db.models import F, FloatField
        from django.db.models.functions import Cast
        
        # Determine threshold count
        threshold = total_working_days * 0.75
        students = students.filter(present_count__lt=threshold)

    final_student_list = students

    # --- 5. Pagination ---
    paginator = Paginator(final_student_list, 10) 
    page = request.GET.get('page')
    try:
        students = paginator.page(page)
    except PageNotAnInteger:
        students = paginator.page(1)
    except EmptyPage:
        students = paginator.page(paginator.num_pages)
        
    # --- 6. Post-Processing (Percentage Calculation) ---
    # Since we already have present_count from DB, we just calculate percentage
    for student in students:
        # student.present_count is already attached by annotation
        # student.is_present is already attached by annotation
        
        # Calculate Percentage
        student.monthly_present = student.present_count # Rename for compatibility or use new name
        student.attendance_percentage = round((student.present_count / total_working_days) * 100, 1)
        
        # Check Defaulter Status (Visual)
        student.is_defaulter = student.attendance_percentage < 75.0
    
    # --- 4. Dashboard Counters (Global) ---
    total_students = Student.objects.count()
    today_attendance_count = Attendance.objects.filter(date__date=today).count()
    absent_today_count = total_students - today_attendance_count
    
    # Chart Data (Last 7 Days)
    # Chart Data (Last 7 Days)
    chart_dates = []
    chart_counts = []
    for i in range(6, -1, -1):
        date = today - timedelta(days=i)
        count = Attendance.objects.filter(date__date=date).count()
        chart_dates.append(date.strftime('%Y-%m-%d'))
        chart_counts.append(count)
        
    return render(request, 'student_list.html', {
        'students': students, 
        'total_students': total_students,
        'today_attendance': today_attendance_count,
        'absent_today': absent_today_count,
        'search_query': search_query,
        'status_filter': status_filter,
        'start_date': context_start_date,
        'end_date': context_end_date,
        'show_defaulters': show_defaulters,
        'chart_dates': chart_dates,
        'chart_counts': chart_counts
    })

from django.contrib.auth import authenticate
from django.http import JsonResponse
import json

@login_required
def update_attendance_status(request):
    """Securely update attendance status via AJAX with credential check."""
    if request.method == 'POST':
        try:
            data = json.loads(request.body)
            student_id = data.get('student_id')
            new_status = data.get('status') # 'present' or 'absent'
            username = data.get('username')
            password = data.get('password')
            
            # 1. Authenticate (Verify Credentials)
            user = authenticate(username=username, password=password)
            if user is None:
                return JsonResponse({'success': False, 'error': 'Invalid credentials.'})
            
            if not user.is_superuser:
                return JsonResponse({'success': False, 'error': 'Permission denied. Superuser required.'})

            # 2. Perform Update
            student = get_object_or_404(Student, student_id=student_id)
            today = timezone.now().date()
            
            attendance_record = Attendance.objects.filter(student=student, date__date=today).first()
            
            if new_status == 'present':
                if not attendance_record:
                    Attendance.objects.create(student=student)
                    action = "Marked Present"
                else:
                    action = "Already Present"
            elif new_status == 'absent':
                if attendance_record:
                    attendance_record.delete()
                    action = "Marked Absent"
                else:
                    action = "Already Absent"
            
            return JsonResponse({'success': True, 'message': f"Success: {action}"})
            
        except Exception as e:
            return JsonResponse({'success': False, 'error': str(e)})
            
    return JsonResponse({'success': False, 'error': 'Invalid request method'})

@login_required
@user_passes_test(is_admin)
def export_attendance_csv(request):
    """Export attendance records to CSV."""
    response = HttpResponse(content_type='text/csv')
    response['Content-Disposition'] = 'attachment; filename="attendance_report.csv"'
    
    writer = csv.writer(response)
    writer.writerow(['Student Name', 'Student ID', 'Date', 'Time', 'Latitude', 'Longitude'])
    
    attendances = Attendance.objects.select_related('student').all().order_by('-date')
    for att in attendances:
        writer.writerow([
            att.student.name,
            att.student.student_id,
            att.date.strftime('%Y-%m-%d'),
            att.date.strftime('%H:%M:%S'),
            att.latitude,
            att.longitude
        ])
        
    return response

@login_required
@user_passes_test(is_admin)
def bulk_attendance(request):
    """Mark attendance from a group photo."""
    if request.method == 'POST' and request.FILES.get('group_photo'):
        group_photo = request.FILES['group_photo']
        
        # Save temp file
        temp_dir = os.path.join(settings.MEDIA_ROOT, 'temp')
        os.makedirs(temp_dir, exist_ok=True)
        temp_path = os.path.join(temp_dir, f'group_{uuid.uuid4()}.jpg')
        
        try:
            with open(temp_path, 'wb+') as f:
                for chunk in group_photo.chunks():
                    f.write(chunk)
            
            # Load group image
            group_image = face_recognition.load_image_file(temp_path)
            group_encodings = face_recognition.face_encodings(group_image)
            
            if not group_encodings:
                messages.error(request, "No faces detected in the group photo.")
                return redirect('student_list')
            
            # Helper to check if already present today
            today = timezone.now().date()
            marked_students = []
            already_marked = []
            
            # Optimization: Use stored encodings instead of re-processing images
            import json
            import numpy as np

            # Get all students with valid encodings
            all_students = Student.objects.exclude(face_encoding__isnull=True).exclude(face_encoding='')
            
            for student in all_students:
                try:
                    # Use stored encoding cache
                    known_encoding = np.array(json.loads(student.face_encoding))
                    
                    # Check if this student is in the group photo
                    # Increased tolerance slightly for group photos (0.5 -> 0.55)
                    matches = face_recognition.compare_faces(group_encodings, known_encoding, tolerance=0.55)
                    
                    if True in matches:
                        # Mark attendance if not already present
                        if not Attendance.objects.filter(student=student, date__date=today).exists():
                            Attendance.objects.create(student=student)
                            marked_students.append(f"{student.name} ({student.student_id})")
                        else:
                            already_marked.append(f"{student.name} ({student.student_id})")

                except Exception as e:
                    logger.error(f"Error checking student {student.student_id}: {e}")
                    continue
            
            # Construct detailed feedback message
            feedback_parts = []
            if marked_students:
                feedback_parts.append(f"Marked Present: {', '.join(marked_students)}")
            if already_marked:
                feedback_parts.append(f"Already Marked: {', '.join(already_marked)}")
            
            if feedback_parts:
                messages.success(request, " | ".join(feedback_parts))
            else:
                 messages.info(request, "No registered students identified in the photo.")

        except Exception as e:
            logger.error(f"Bulk attendance error: {e}")
            messages.error(request, f"Error processing group photo: {e}")
        finally:
            if os.path.exists(temp_path):
                os.remove(temp_path)
                
        return redirect('student_list')
        
    return render(request, 'bulk_attendance.html')

@login_required
@user_passes_test(is_admin)
def add_student(request):
    """View to add a new student."""
    if request.method == 'POST':
        form = StudentForm(request.POST, request.FILES)
        if form.is_valid():
            try:
                # --- Face Duplication Check (Start) ---
                face_image = request.FILES.get('face_image')
                if face_image:
                    import face_recognition
                    import numpy as np
                    import json
                    
                    # Load uploaded image validation
                    new_image = face_recognition.load_image_file(face_image)
                    new_encodings = face_recognition.face_encodings(new_image)
                    
                    if not new_encodings:
                        messages.error(request, "No face detected in the photo. Please upload a clear photo.")
                        return render(request, 'student_form.html', {'form': form, 'title': 'Register New Student'})
                    
                    new_encoding = new_encodings[0]
                    
                    # Check against ALL existing students
                    existing_students = Student.objects.exclude(face_encoding__isnull=True).exclude(face_encoding='')
                    
                    for student in existing_students:
                        if student.face_encoding:
                            try:
                                known_encoding = np.array(json.loads(student.face_encoding))
                                # Tolerance 0.6 is standard
                                results = face_recognition.compare_faces([known_encoding], new_encoding, tolerance=0.6)
                                
                                if results[0]:
                                    messages.error(request, f"Student already exists! Face matches with {student.name} ({student.student_id}).")
                                    return render(request, 'student_form.html', {'form': form, 'title': 'Register New Student'})
                            except Exception as e:
                                continue # Skip malformed
                # --- Face Duplication Check (End) ---

                form.save()
                messages.success(request, 'Student registered successfully!')
                return redirect('student_list')
            except Exception as e:
                logger.error(f"Error saving student: {e}")
                messages.error(request, f"Error saving student: {e}")
    else:
        form = StudentForm()
    
    return render(request, 'student_form.html', {'form': form, 'title': 'Register New Student'})

@login_required
@user_passes_test(is_admin)
def edit_student(request, student_id):
    """View to edit an existing student."""
    student = get_object_or_404(Student, student_id=student_id)
    
    if request.method == 'POST':
        form = StudentForm(request.POST, request.FILES, instance=student)
        if form.is_valid():
            try:
                form.save()
                messages.success(request, 'Student updated successfully!')
                return redirect('student_list')
            except Exception as e:
                logger.error(f"Error updating student: {e}")
                messages.error(request, f"Error updating student: {e}")
    else:
        form = StudentForm(instance=student)
    
    return render(request, 'student_form.html', {'form': form, 'title': 'Edit Student'})

@login_required
@user_passes_test(is_admin)
def delete_student(request, student_id):
    """View to delete a student."""
    if request.method == 'POST':
        student = get_object_or_404(Student, student_id=student_id)
        try:
            student.delete()
            messages.success(request, f'Student {student.name} deleted successfully.')
        except Exception as e:
            logger.error(f"Error deleting student: {e}")
            messages.error(request, f"Error deleting student: {e}")
    
    return redirect('student_list')

# --- Student Portal Views ---

def student_login(request):
    """Simple login for students using Roll Number."""
    if request.method == 'POST':
        student_id = request.POST.get('student_id')
        try:
            student = Student.objects.get(student_id=student_id)
            # Set session
            request.session['student_id'] = student.student_id
            messages.success(request, f"Welcome back, {student.name}!")
            return redirect('student_dashboard')
        except Student.DoesNotExist:
            messages.error(request, "Invalid Student ID (Roll Number).")
            
    return render(request, 'student_login.html')

def get_dashboard_context(student, year=None, month=None):
    """Helper to generate dashboard context for a specific month."""
    today = timezone.now().date()
    
    # Defaults to current month if not provided
    if not year or not month:
        target_date = today
    else:
        try:
            target_date = today.replace(year=int(year), month=int(month), day=1)
        except ValueError:
            target_date = today

    # Calculate Month Start and End
    import calendar
    _, num_days = calendar.monthrange(target_date.year, target_date.month)
    month_start = target_date.replace(day=1)
    month_end = target_date.replace(day=num_days)

    # Navigation Logic
    prev_month_date = month_start - timedelta(days=1)
    next_month_date = month_end + timedelta(days=1)
    
    prev_year, prev_month = prev_month_date.year, prev_month_date.month
    next_year, next_month = next_month_date.year, next_month_date.month

    # 1. Monthly Stats (for Target Month)
    # Note: working days should ideally exclude weekends, but keeping logic distinct
    # Using 'dates' count might vary based on attendance entries. 
    # For now, simplistic approach: Count distinct days in Attendance DB for ANY student? 
    # Or just working days in that range?
    # Original logic: Attendance.objects.filter(date__range...).dates('date', 'day').count()
    # This counts days where AT LEAST ONE student was present. Good for 'working days'.
    
    total_working_days = Attendance.objects.filter(
        date__date__gte=month_start, 
        date__date__lte=month_end
    ).dates('date', 'day').count()
    
    if total_working_days == 0: total_working_days = 1 # Avoid division by zero
    
    present_count = Attendance.objects.filter(
        student=student,
        date__date__gte=month_start,
        date__date__lte=month_end
    ).count()
    
    percentage = round((present_count / total_working_days) * 100, 1) if total_working_days > 0 else 0.0

    # 2. Recent History (Global - Last 30 records)
    recent_attendance = Attendance.objects.filter(student=student).order_by('-date')[:30]

    # 3. Calendar Data
    month_days = []
    
    # Get all presence dates for this student this month
    present_dates = Attendance.objects.filter(
        student=student, 
        date__date__year=target_date.year, 
        date__date__month=target_date.month
    ).values_list('date__date', flat=True)
    
    present_dates_set = set(present_dates)
    
    for day in range(1, num_days + 1):
        date_obj = target_date.replace(day=day)
        status = 'Present' if date_obj in present_dates_set else 'Absent'
        
        # Check if date is in future (relative to REAL today)
        is_future = date_obj > today
        
        month_days.append({
            'day': day,
            'date': date_obj,
            'status': status,
            'is_future': is_future
        })

    return {
        'student': student,
        'percentage': percentage,
        'present_count': present_count,
        'total_working_days': total_working_days,
        'recent_attendance': recent_attendance,
        'month_days': month_days,
        'month_name': target_date.strftime("%B %Y"),
        'current_year': target_date.year,
        'current_month': target_date.month,
        'prev_year': prev_year,
        'prev_month': prev_month,
        'next_year': next_year,
        'next_month': next_month,
    }

def student_dashboard(request):
    """Student's personal dashboard with stats and calendar."""
    student_id = request.session.get('student_id')
    if not student_id:
        return redirect('student_login')
        
    student = get_object_or_404(Student, student_id=student_id)
    
    # Get navigation params
    year = request.GET.get('year')
    month = request.GET.get('month')
    
    context = get_dashboard_context(student, year, month)
    context['is_admin_view'] = False
    
    return render(request, 'student_dashboard.html', context)

@login_required
@user_passes_test(is_admin)
def admin_student_detail(request, student_id):
    """Admin view of a student's dashboard."""
    student = get_object_or_404(Student, student_id=student_id)
    
    # Get navigation params
    year = request.GET.get('year')
    month = request.GET.get('month')
    
    context = get_dashboard_context(student, year, month)
    context['is_admin_view'] = True
    
    return render(request, 'student_dashboard.html', context)

@login_required
@user_passes_test(is_admin)
def toggle_attendance_date(request, student_id, date_str):
    """Secure toggle for Admin Calendar (Requires Admin Re-Authentication)."""
    if request.method != 'POST':
        return JsonResponse({'success': False, 'error': 'Method not allowed'})

    try:
        data = json.loads(request.body)
        username = data.get('username')
        password = data.get('password')

        # 1. Verify Credentials
        user = authenticate(username=username, password=password)
        if user is None:
            return JsonResponse({'success': False, 'error': 'Invalid Password/Credentials.'})
        
        if not user.is_superuser:
             return JsonResponse({'success': False, 'error': 'Permission denied. Superuser required.'})

        # 2. Logic
        student = get_object_or_404(Student, student_id=student_id)
        target_date = datetime.strptime(date_str, "%Y-%m-%d").date()
        
        # Prevent future attendance?
        if target_date > timezone.now().date():
             return JsonResponse({'success': False, 'error': 'Cannot mark future attendance'})

        record = Attendance.objects.filter(student=student, date__date=target_date).first()
        
        if record:
            record.delete()
            status = 'Absent'
        else:
            # Create then update for proper DateTime
            att = Attendance.objects.create(student=student)
            att.date = timezone.make_aware(datetime.combine(target_date, datetime.min.time()) + timedelta(hours=9)) 
            att.save()
            status = 'Present'
            
        return JsonResponse({'success': True, 'status': status})

    except Exception as e:
        return JsonResponse({'success': False, 'error': str(e)})

def student_login(request, *args, **kwargs): # Compatibility wrapper if needed
    pass # Will be replaced by new login logic below

def student_logout(request):
    """Logout student."""
    request.session.flush()
    messages.info(request, "Logged out successfully.")
    return redirect('student_login')

# --- Secure Registration & Auth ---

def student_register(request):
    """Handle new student registration requests."""
    if request.method == 'POST':
        name = request.POST.get('name')
        student_id = request.POST.get('student_id')
        username = request.POST.get('username')
        password = request.POST.get('password')
        confirm_password = request.POST.get('confirm_password')
        face_image = request.FILES.get('face_image')

        # 1. Basic Validation
        if password != confirm_password:
            messages.error(request, "Passwords do not match!")
            return redirect('student_register')
        
        if Student.objects.filter(student_id=student_id).exists():
            messages.error(request, f"Student with Roll No {student_id} already exists.")
            return redirect('student_register')

        if Student.objects.filter(username=username).exists():
            messages.error(request, f"Username '{username}' is already taken.")
            return redirect('student_register')

        # 2. Face Duplication Check
        try:
            # Load uploaded image
            new_image = face_recognition.load_image_file(face_image)
            new_encodings = face_recognition.face_encodings(new_image)
            
            if not new_encodings:
                messages.error(request, "No face detected in the photo. Please upload a clear photo.")
                return redirect('student_register')
            
            new_encoding = new_encodings[0]
            
            # Compare with ALL existing students
            existing_students = Student.objects.exclude(face_encoding__isnull=True).exclude(face_encoding='')
            
            import json
            import numpy as np

            print(f"DEBUG: Checking against {existing_students.count()} existing faces...")

            for student in existing_students:
                if student.face_encoding:
                    try:
                        # Fix: Use json.loads instead of eval
                        known_encoding = np.array(json.loads(student.face_encoding))
                        
                        # Fix: Increase tolerance to 0.6 (Standard) to catch more matches
                        # Lower tolerance (0.4) = Stricter (Less False Positives, More Misses)
                        # Higher tolerance (0.6) = Looser (More Matches, Potential False Positives)
                        results = face_recognition.compare_faces([known_encoding], new_encoding, tolerance=0.6)
                        
                        # Calculate distance for debugging
                        face_distance = face_recognition.face_distance([known_encoding], new_encoding)[0]
                        print(f"DEBUG: Comparing with {student.name}: Distance {face_distance} (Match: {results[0]})")

                        if results[0]:
                            messages.error(request, f"User already exists! Face matches with {student.name} ({student.student_id}).")
                            return redirect('student_register')
                    except Exception as e:
                        print(f"DEBUG: Skipping {student.name} due to error: {e}")
                        continue

            # 3. Save New Request
            new_student = Student(
                name=name,
                student_id=student_id,
                username=username,
                password=password, # In real app, hash this! e.g. make_password(password)
                face_image=face_image,
                is_approved=False
            )
            new_student.save() # This triggers save() method which caches encoding
            
            messages.success(request, "Your Request Has Been Submitted. Admin will review it.")
            # Redirect to status page (impl later) or back to home
            return redirect('registration_status', student_id=student_id)

        except Exception as e:
            logger.error(f"Registration Error: {e}")
            messages.error(request, "An error occurred during registration.")
            return redirect('student_register')

    return render(request, 'student_register.html')

def registration_status(request, student_id):
    """View to check registration status."""
    # Handle deleted/rejected students gracefully instead of 404
    student = Student.objects.filter(student_id=student_id).first()
    
    # If student not found, it implies they were rejected (deleted) or never existed
    # We pass 'student' as None to the template to show appropriate message
    return render(request, 'registration_status.html', {'student': student, 'checked_id': student_id})

def student_login_secure(request):
    """Secure login with password."""
    if request.method == 'POST':
        user_input = request.POST.get('username') # Can be username or roll no
        password = request.POST.get('password')
        
        try:
            # Try finding by username OR student_id
            student = Student.objects.filter(Q(username=user_input) | Q(student_id=user_input)).first()
            
            if student:
                # Check status
                if not student.is_approved:
                    messages.warning(request, "Your account is pending approval by Admin.")
                    return redirect('registration_status', student_id=student.student_id)
                
                # Check password (simple verification for FYP)
                if student.password == password:
                    request.session['student_id'] = student.student_id
                    messages.success(request, f"Welcome, {student.name}!")
                    return redirect('student_dashboard')
                else:
                    messages.error(request, "Incorrect Password.")
            else:
                messages.error(request, "User not found.")
                
        except Exception as e:
            logger.error(f"Login Error: {e}")
            messages.error(request, "Login failed.")
            
    return render(request, 'student_login.html')

def admin_approvals(request):
    """View to manage pending student registrations."""
    pending_students = Student.objects.filter(is_approved=False).order_by('-id')
    
    if request.method == 'POST':
        student_id = request.POST.get('student_id')
        action = request.POST.get('action')
        
        student = get_object_or_404(Student, student_id=student_id)
        
        if action == 'approve':
            student.is_approved = True
            student.save()
            messages.success(request, f"Approved {student.name} ({student.student_id})")
        elif action == 'reject':
            # Option: Delete or just mark rejected? Removing for cleanup.
            student.delete()
            messages.info(request, f"Rejected/Deleted request for {student.name}")
            
        return redirect('admin_approvals')
        
    return render(request, 'admin_approvals.html', {'pending_students': pending_students})