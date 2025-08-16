from django.urls import path
from django.contrib.auth.views import LogoutView
from . import views
from .views import (
    home, about, employee_login, admin_login,get_admin_dashboard_data,check_out,
    employee_dashboard, admin_dashboard, mark_attendance, 
    view_attendance, department, add_department, edit_department, 
    delete_department, designation, edit_designation, delete_designation,
    employee, employee_list, edit_employee, delete_employee, 
    wallet, admin_wallet_list, add_wallet, admin_expenses_list, 
    expenses_list, add_expense, update_expense_status, register_employee,employee_logout,admin_logout

)

#from my_app.views import capture_face_encoding

urlpatterns = [
    path('', home, name='home'),
    path('about/', about, name='about'),
    
    # Authentication URLs
    path('register-employee/', register_employee, name='register_employee'),
    path('employee-login/', employee_login, name='employee_login'),
    path('admin-login/', admin_login, name='admin_login'),
    path('employee/logout/', views.employee_logout, name='employee_logout'),

    # Dashboards
    path('employee-dashboard/', employee_dashboard, name='employee_dashboard'),
    path("admin-dashboard/", admin_dashboard, name='admin_dashboard'),
    path('api/admin-dashboard-data/', get_admin_dashboard_data, name='admin_dashboard_data'),
    path('admin/logout/', views.admin_logout, name='admin_logout'),

    # Attendance
    path('mark-attendance/', mark_attendance, name='mark_attendance'),
    path('view-attendance/', view_attendance, name='view_attendance'),
    path('check-out/<int:record_id>/', check_out, name='check_out'),
    path('success/', views.success_view, name='success'),
    path('failure/', views.failure_view, name='failure'),

    # Department
    path('department/', department, name='department'),
    path('department/add/', add_department, name='add_department'),
    path('department/edit/<int:pk>/', edit_department, name='edit_department'),
    path('department/delete/<int:pk>/', delete_department, name='delete_department'),

    # Designation
    path('designations/', designation, name='designation'),
    path('designations/edit/<int:pk>/', edit_designation, name='edit_designation'),
    path('designations/delete/<int:pk>/', delete_designation, name='delete_designation'),

    # Employee
    path('employee/', employee, name='employee'),
    path('employees/', employee_list, name='employee_list'),
    path('employee/edit/<int:id>/', edit_employee, name='edit_employee'),
    path('employee/delete/<int:pk>/', delete_employee, name='delete_employee'),

    # Admin Wallet URLs
    path("wallets/", views.admin_wallet_list, name="admin_wallet_list"),  # Admin wallet list
    path("wallet/add/", views.add_wallet, name="add_wallet"),  # Add funds to wallet

    # Employee Wallet URLs
    path("wallet/", views.wallet, name="wallet"),  # Employee's personal wallet
    path("my-wallet/", views.employee_wallet_view, name="employee_wallet"),  # Employee wallet view

    # Expenses
    path('expenses/', expenses_list, name='expenses_list'),
    path('expenses/add/', add_expense, name='add_expense'),
    path("admin-dashboard/expenses/", admin_expenses_list, name="admin_expenses"),
    path('expenses/edit/<int:expense_id>/', views.edit_expense, name='edit_expense'),
    path('expenses/delete/<int:expense_id>/', views.delete_expense, name='delete_expense'),
    path("expenses/update-status/<int:expense_id>/", update_expense_status, name="update_expense_status"),
]
