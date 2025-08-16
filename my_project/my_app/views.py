from django.shortcuts import render,  redirect, get_object_or_404
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.decorators import login_required
from .models import Attendance
import cv2
import os
from django.utils.timezone import now
from django.conf import settings
from django.http import JsonResponse
from django.core.files.base import ContentFile
from django.contrib.auth.models import User
import numpy as np
import base64
from django.views.decorators.csrf import csrf_exempt
import base64
import json
from django.urls import reverse  # Import reverse function
from django.contrib.auth.hashers import make_password  # Hash passwords
import face_recognition
from django.core.files.storage import default_storage
from my_app.models import EmployeeFaceData
from django.contrib.auth import get_user_model
from .models import Employee, Department, Designation
from django.contrib.auth.models import User
from datetime import date



def home(request):
    return render(request, 'home.html')

def about(request):
    return render(request, 'about.html')

def user_logout(request):
    logout(request)
    return redirect('home')

# views.py
from django.contrib.auth.models import User

@csrf_exempt  # Remove this in production
def register_employee(request):
    if request.method == "POST":
        try:
            data = json.loads(request.body)

            required_fields = ["username", "email", "password", "image", "department", "designation", "date_of_joining"]
            if not all(field in data and data[field] for field in required_fields):
                return JsonResponse({"message": "All fields and face capture are required!"}, status=400)

            username = data["username"].strip()
            email = data["email"].strip()
            password = data["password"]
            image_data = data["image"].strip()
            department_id = data["department"]
            designation_id = data["designation"]
            date_of_joining = data["date_of_joining"]

            # Check if username or email exists in Employee
            if Employee.objects.filter(username=username).exists():
                return JsonResponse({"message": "Username already exists!"}, status=400)
            if Employee.objects.filter(email=email).exists():
                return JsonResponse({"message": "Email already exists!"}, status=400)

            # Check if username or email exists in User
            if User.objects.filter(username=username).exists():
                return JsonResponse({"message": "Username already exists in authentication system!"}, status=400)
            if User.objects.filter(email=email).exists():
                return JsonResponse({"message": "Email already exists in authentication system!"}, status=400)

            # Validate department and designation
            try:
                department = Department.objects.get(id=department_id)
                designation = Designation.objects.get(id=designation_id)
            except Department.DoesNotExist:
                return JsonResponse({"message": "Invalid Department selected!"}, status=400)
            except Designation.DoesNotExist:
                return JsonResponse({"message": "Invalid Designation selected!"}, status=400)

            # Process Base64 Image
            if "," in image_data:
                try:
                    format, imgstr = image_data.split(';base64,')
                    ext = format.split('/')[-1]
                    image_file = ContentFile(base64.b64decode(imgstr), name=f"faces/{username}_face.{ext}")
                except (ValueError, IndexError, base64.binascii.Error):
                    return JsonResponse({"message": "Invalid image format!"}, status=400)
            else:
                return JsonResponse({"message": "Image capture is required!"}, status=400)

            # Create User instance for authentication
            user = User.objects.create_user(
                username=username,
                email=email,
                password=password,
                is_staff=False
            )

            # Create Employee instance
            employee = Employee(
                username=username,
                email=email,
                department=department,
                designation=designation,
                face_image=image_file,
                date_of_joining=date_of_joining
            )
            employee.save()

            # Generate and save face encoding
            image = face_recognition.load_image_file(image_file)
            encodings = face_recognition.face_encodings(image)
            if encodings:
                face_data = EmployeeFaceData(employee=employee)
                face_data.decoded_face_encoding = encodings[0]
                face_data.save()

            # Check if request is AJAX
            if request.headers.get('X-Requested-With') == 'XMLHttpRequest':
                return JsonResponse({"message": "Employee registered successfully!", "redirect_url": "/admin-dashboard/"}, status=201)

            return redirect("/admin_dashboard/")

        except json.JSONDecodeError:
            return JsonResponse({"message": "Invalid JSON format!"}, status=400)
        except Exception as e:
            print(f"Error: {e}")
            return JsonResponse({"message": f"Something went wrong! Error: {str(e)}"}, status=500)

    departments = Department.objects.all()
    designations = Designation.objects.all()
    return render(request, "register_employee.html", {"departments": departments, "designations": designations})


def employee_login(request):
    if request.method == "POST":
        username = request.POST.get("username")
        password = request.POST.get("password")
        user = authenticate(request, username=username, password=password)

        if user is not None:
            if not user.is_staff:  # Ensure only employees (not staff) can log in
                login(request, user)
                return redirect("employee_dashboard")
            else:
                messages.error(request, "You do not have employee privileges.")
                return redirect("employee_login")
        else:
            messages.error(request, "Invalid username or password.")
            return redirect("employee_login")

    return render(request, "employee_login.html")


def employee_dashboard(request):
    wallet, created = Wallet.objects.get_or_create(user=request.user)
    return render(request, "employee_dashboard.html", {"wallet": wallet})


@login_required
def employee_logout(request):
    logout(request)
    messages.success(request, "Successfully logged out.")
    return redirect("employee_login")


from django.shortcuts import render, redirect
from django.contrib import messages
from django.contrib.auth import authenticate, login

def admin_login(request):
    if request.method == "POST":
        username = request.POST.get("username")
        password = request.POST.get("password")
        user = authenticate(request, username=username, password=password)

        if user is not None:
            if user.is_staff:  # Ensure only staff (admin) can log in
                login(request, user)
                return redirect("admin_dashboard")
            else:
                messages.error(request, "You do not have admin privileges.")
                return redirect("admin_login")
        else:
            messages.error(request, "Invalid username or password.")
            return redirect("admin_login")

    return render(request, "admin_login.html")


from django.contrib.auth.decorators import login_required
from django.http import JsonResponse
from django.utils import timezone
from .models import Department, Designation, Employee, Attendance

@login_required
def get_admin_dashboard_data(request):
    try:
        # Calculate counts for departments, designations, and employees
        total_departments = Department.objects.count()
        total_designations = Designation.objects.count()
        total_employees = Employee.objects.count()

        # Use timezone-aware date for filtering attendance
        today = timezone.now().date()
        today_present = Attendance.objects.filter(date=today, status="Present").count()
        today_absent = Attendance.objects.filter(date=today, status="Absent").count()

        # Optional: Add more data if needed
        total_attendance_today = today_present + today_absent  # Total attendance records for today

        # Prepare the response data
        data = {
            "total_departments": total_departments,
            "total_designations": total_designations,
            "total_employees": total_employees,
            "today_present": today_present,
            "today_absent": today_absent,
            "total_attendance_today": total_attendance_today,  # Optional additional field
            "status": "success",
        }
    except Exception as e:
        # Handle any errors (e.g., database issues)
        data = {
            "status": "error",
            "message": f"Error fetching dashboard data: {str(e)}",
            "total_departments": 0,
            "total_designations": 0,
            "total_employees": 0,
            "today_present": 0,
            "today_absent": 0,
            "total_attendance_today": 0,
        }

    return JsonResponse(data)

@login_required
def admin_dashboard(request):
    return render(request, 'admin_dashboard.html')


@login_required
def admin_logout(request):
    logout(request)
    messages.success(request, "Successfully logged out.")
    return redirect("admin_login")

from django.shortcuts import render
from django.contrib.auth.decorators import login_required
from django.http import JsonResponse
import base64
import cv2
import numpy as np
from io import BytesIO
from PIL import Image
from django.utils.timezone import now
import json
from .models import Attendance
from .face_recognition import recognize_face_from_frame
from django.contrib.auth import get_user_model
import base64

User = get_user_model()

@login_required
def mark_attendance(request):
    if request.method == 'GET':
        return render(request, 'mark_attendance.html')

    elif request.method == 'POST':
        try:
            # ✅ Handle invalid JSON
            try:
                data = json.loads(request.body)
            except json.JSONDecodeError:
                return JsonResponse({'success': False, 'error': 'Invalid JSON format'}, status=400)

            image_data = data.get('image', '')
            if not image_data.startswith("data:image"):
                return JsonResponse({'success': False, 'error': 'Invalid image data'}, status=400)

            image_data = image_data.split(',')[1]  # Remove "data:image/jpeg;base64,"
            image_bytes = base64.b64decode(image_data)
            image = Image.open(BytesIO(image_bytes))
            frame = cv2.cvtColor(np.array(image), cv2.COLOR_RGB2BGR)

            # Recognize face
            recognized_username, status = recognize_face_from_frame(frame)

            if recognized_username and recognized_username not in ["Unknown", "Error"]:
                user = User.objects.filter(username=recognized_username).first()
                if not user:
                    return JsonResponse({'success': False, 'error': 'User not found'}, status=400)

                # Prevent admin from marking attendance
                if request.user.is_superuser and user != request.user:
                    return JsonResponse({
                        'success': False,
                        'error': "Admin cannot mark attendance for employees",
                        'redirect_url': '/failure/?status=Admin%20Cannot%20Mark%20Attendance'
                    })

                # ✅ Ensure only one attendance record per day
                attendance, created = Attendance.objects.get_or_create(
                    employee=user, 
                    date=now().date(),
                    defaults={'check_in_time': now().time()}  # Set default check-in
                )

                current_time = now().time()
                message = "No action taken"

                # ✅ Check-in if no record exists
                if created:
                    message = "Check-in successful"
                elif not attendance.check_in_time:
                    attendance.check_in_time = current_time
                    message = "Check-in successful"
                elif not attendance.check_out_time:
                    attendance.check_out_time = current_time
                    message = "Check-out successful"
                else:
                    message = "Attendance already recorded"

                attendance.save()

                return JsonResponse({
                    'success': True,
                    'message': message,
                    'date': attendance.date.strftime('%Y-%m-%d'),
                    'time': current_time.strftime('%H:%M:%S'),
                    'status': status,
                    'redirect_url': f'/success/?date={attendance.date}&time={current_time.strftime("%H:%M:%S")}&status={status}'
                })
            
            return JsonResponse({
                'success': False,
                'error': "Face not recognized",
                'redirect_url': '/failure/?status=Face%20Not%20Recognized'
            })
        
        except Exception as e:
            return JsonResponse({'success': False, 'error': str(e)}, status=400)

    return JsonResponse({'success': False, 'error': 'Method Not Allowed'}, status=405)




def success_view(request):
    user = request.GET.get('user')
    status = request.GET.get('status')
    return render(request, 'success.html', {'user': user, 'status': status})

def failure_view(request):
    status = request.GET.get('status')
    return render(request, 'failure.html', {'status': status})
    
@login_required
def view_attendance(request):
    
    attendance_records = Attendance.objects.all()  # Fetch all attendance records
    print(attendance_records)  # Debugging: Check if records are fetched
    return render(request, 'view_attendance.html', {'attendance_records': attendance_records})

@login_required
def check_out(request):
    current_user = request.user
    today_attendance = Attendance.objects.filter(employee=current_user, date=now().date()).first()

    if today_attendance and not today_attendance.check_out_time:
        today_attendance.check_out_time = now().time()
        today_attendance.save()

    return redirect('view_attendance')

from django.shortcuts import render, get_object_or_404, redirect
from django.shortcuts import render, redirect
from .models import Department, Designation, Employee
from .forms import DepartmentForm, DesignationForm,EmployeeForm
from django.http import JsonResponse
from .forms import EmployeeEditForm
#from .models import CustomUser

#Department Views

def department(request):
    if request.method == "POST":
        form = DepartmentForm(request.POST)
        if form.is_valid():
            form.save()
            departments = list(Department.objects.values())  # Get all departments
            return JsonResponse({"status": "success", "departments": departments})
        else:
            return JsonResponse({"status": "error", "message": "Invalid form submission"}, status=400)
    
    departments = Department.objects.all()
    return render(request, 'department.html', {'departments': departments, 'form': DepartmentForm()})

def add_department(request):
    if request.method == 'POST':
        form = DepartmentForm(request.POST)
        print("Received POST request with data:", request.POST)  # Debugging log

        if form.is_valid():
            form.save()
            print("Department saved successfully!")  # Debugging log
            return JsonResponse({"status": "success", "message": "Department added!"})
        else:
            print("Form errors:", form.errors)  # Debugging log
            return JsonResponse({"status": "error", "message": "Invalid form submission"}, status=400)

    return render(request, 'add_department.html', {'form': DepartmentForm()})

def edit_department(request, pk):
    department = get_object_or_404(Department, pk=pk)
    form = DepartmentForm(request.POST or None, instance=department)
    if form.is_valid():
            form.save()
            return redirect('department')
    return render(request, 'edit_department.html', {'form': form})

def delete_department(request, pk):
    department = get_object_or_404(Department, pk=pk)

    if request.method == "POST":
        department.delete()
        return redirect("department")  # Redirect back to department list after deleting

    return render(request, "delete_department.html", {"department": department})

#Designation
def designation(request):
    departments = Department.objects.all()
    if request.method == "POST":
        print("Form Submitted!")
        print("POST Data:", request.POST)  # Debugging: Check what data is sent
        form = DesignationForm(request.POST)
        if form.is_valid():
            print("Form is valid. Saving...")  # Debugging
            form.save()
            print("Data Saved Successfully!") 
            return redirect('designation')
        else:
            print(form.errors)
    else:
        form = DesignationForm()

    designations = Designation.objects.all()
    return render(request, 'designation.html', {
        'form': form,
        'designations': designations,
        'departments': departments,
    })

def edit_designation(request, pk):
    designation = get_object_or_404(Designation, pk=pk)
    form = DesignationForm(request.POST or None, instance=designation)
    if form.is_valid():
            form.save()
            return redirect('designation')
    return render(request, 'edit_designation.html', {'form': form})

def delete_designation(request, pk):
    designation = get_object_or_404(Designation, pk=pk)
    designation.delete()
    return redirect('designation')


# Employee 

def employee(request, id=None):  # Optional 'id' for editing
    employees = Employee.objects.all()
    departments = Department.objects.all()
    designations = Designation.objects.all()

    if id:  # If 'id' is provided, fetch the existing employee
        employee_instance = get_object_or_404(Employee, id=id)
    else:
        employee_instance = None  # Creating a new employee

    form = EmployeeEditForm(request.POST or None, request.FILES or None, instance=employee_instance)

    if request.method == "POST" and form.is_valid():
        form.save()
        return redirect('employee')

    return render(request, 'employee.html', {
        'employees': employees,
        'departments': departments,
        'designations': designations,
        'form': form
    })

def employee_list(request):
    employees = Employee.objects.all()
    return render(request, 'employee_list.html', {'employees': employees})

def edit_employee(request, id):
    # Fetch employee object or return 404
    employee = get_object_or_404(Employee, id=id)

    if request.method == "POST":
        form = EmployeeEditForm(request.POST, instance=employee)
        if form.is_valid():
            form.save()
            messages.success(request, "Employee updated successfully!")
            return redirect('employee_list')  # Redirect after successful update
    else:
        form = EmployeeEditForm(instance=employee)  # Initialize form for GET request

    return render(request, 'edit_employee.html', {'form': form, 'employee': employee})

def delete_employee(request, pk):
    employee = get_object_or_404(Employee, pk=pk)
    employee.delete()
    messages.success(request, "Employee deleted successfully!")
    return redirect('employee_list')




from django.shortcuts import render, redirect, get_object_or_404
from .models import  Expense
from my_app.models import Wallet
from django.contrib import messages
from .forms import  ExpenseForm
#from .forms import WalletForm
from django.contrib.auth.decorators import login_required
from django.contrib.auth import get_user_model
from django.contrib.auth.models import User
from decimal import Decimal



User = get_user_model()  # Get the Employee model dynamically


@login_required
def wallet(request):
    if request.user.is_staff:  # Prevent admins from accessing this page
        messages.error(request, "Unauthorized access.")
        return redirect("admin_dashboard")

    # Fetch only the logged-in employee's wallet
    wallet, created = Wallet.objects.get_or_create(user=request.user)
    
    return render(request, "wallet.html", {
        "wallet": wallet,
        "total_balance": wallet.balance
    })

@login_required
def add_wallet(request):
    if not request.user.is_superuser:  # Only superusers can add funds
        messages.error(request, "Unauthorized access.")
        return redirect("admin_dashboard")

    if request.method == "POST":
        employee_id = request.POST.get("employee_id")
        amount = request.POST.get("amount")

        if not employee_id or not amount:
            messages.error(request, "Employee and amount are required!")
            return redirect("add_wallet")

        try:
            amount = Decimal(amount)  # Ensure amount is a valid number
            employee = get_object_or_404(User, id=employee_id, is_staff=False)  # Ensure user is an employee

            # Ensure wallet is only for employees
            wallet, created = Wallet.objects.get_or_create(user=employee, defaults={"balance": 0})
            wallet.balance += amount
            wallet.save()

            messages.success(request, f"Added ${amount} to {employee.username}'s wallet.")
            return redirect("admin_wallet_list")
        except ValueError:
            messages.error(request, "Invalid amount entered. Please enter a valid number.")
            return redirect("add_wallet")

    employees = User.objects.filter(is_staff=False)  # Fetch only employees
    return render(request, "add_wallet.html", {"employees": employees})


@login_required
def admin_wallet_list(request):
    if not request.user.is_staff:  # Ensure only admins can view
        messages.error(request, "Unauthorized access.")
        return redirect("admin_dashboard")

    wallets = Wallet.objects.select_related("user")  # Fetch all wallets with user details
    return render(request, "admin_wallet_list.html", {"wallets": wallets})


def employee_wallet_view(request):
    return render(request, 'employee_wallet.html')


from django.shortcuts import render, redirect
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from .models import Wallet

@login_required
def admin_expenses_list(request):
    if not request.user.is_staff:  # Ensure only admin users can view this
        messages.error(request, "Unauthorized access.")
        return redirect("admin_expenses")

    expenses = Expense.objects.select_related("user").all()  # Fetch all expenses for admin
    return render(request, "admin_expenses.html", {"expenses": expenses})

@login_required
def expenses_list(request):
    expenses = Expense.objects.filter(user=request.user).order_by('-created_at')
    return render(request, "expenses_list.html", {"expenses": expenses})


def edit_expense(request, expense_id):
    expense = get_object_or_404(Expense, id=expense_id)
    
    if request.method == 'POST':
        form = ExpenseForm(request.POST, instance=expense)
        if form.is_valid():
            form.save()
            return redirect('expenses_list')
    else:
        form = ExpenseForm(instance=expense)

    return render(request, 'edit_expense.html', {'form': form})

def delete_expense(request, expense_id):
    expense = get_object_or_404(Expense, id=expense_id)
    
    if request.method == 'POST':
        expense.delete()
        return redirect('expenses_list')

    return render(request, 'delete_expense.html', {'expense': expense})


def add_expense(request):
    wallet = Wallet.objects.filter(user=request.user).first()
    
    if not wallet:
        messages.error(request, "No wallet found for this user.")
        return redirect("wallet_page")
    
    if request.method == "POST":
        form = ExpenseForm(request.POST, request.FILES)
        if form.is_valid():
            expense = form.save(commit=False)
            expense.user = request.user
           # expense.time = timezone.now()  # Manually set the time field

            # Debugging prints
            print(f"User: {request.user}")
            print(f"Current Wallet Balance: {wallet.balance}")
            print(f"Expense Amount: {expense.amount}")
            
            if wallet.balance >= expense.amount:
                wallet.balance -= expense.amount
                wallet.save()
                expense.save()
                messages.success(request, f"Expense of {expense.amount} added successfully.")
                return redirect("expenses_list")
            else:
                messages.error(request, "Insufficient balance to add this expense.")
    else:
        form = ExpenseForm()
    
    return render(request, "add_expense.html", {"form": form, "wallet_balance": wallet.balance})

def update_expense_status(request, expense_id):
    expense = get_object_or_404(Expense, id=expense_id)
    wallet = Wallet.objects.get(user=expense.user)  # Fix: Use expense.user instead of expense.employee

    if request.method == "POST":
        new_status = request.POST.get("status")

        if new_status == "Approved" and expense.status != "Approved":
            if wallet.balance >= expense.amount:
                wallet.balance -= expense.amount
                wallet.save()
                expense.status = "Approved"
                messages.success(request, "Expense approved and wallet updated.")
            else:
                messages.error(request, "Insufficient balance.")
                return redirect("admin_expenses")

        elif new_status == "Rejected":
            expense.status = "Rejected"
            messages.info(request, "Expense rejected.")

        expense.save()
    
    return redirect("admin_expenses")

