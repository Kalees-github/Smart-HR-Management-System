from django import forms
from .models import Department, Designation, Employee, Wallet, Expense
from django.contrib.auth.forms import AuthenticationForm


# Login Form
class LoginForm(AuthenticationForm):
    username = forms.CharField(widget=forms.TextInput(attrs={'class': 'form-control'}))
    password = forms.CharField(widget=forms.PasswordInput(attrs={'class': 'form-control'}))


# Employee Registration Form
class EmployeeRegistrationForm(forms.ModelForm):
    department = forms.ModelChoiceField(queryset=Department.objects.all(), label="Department", required=False)
    designation = forms.ModelChoiceField(queryset=Designation.objects.all(), label="Designation", required=False)
    date_of_joining = forms.DateField(widget=forms.DateInput(attrs={'type': 'date'}))
    face_image = forms.ImageField(required=False)  # Changed from required=True

    class Meta:
        model = Employee
        fields = ['username', 'email', 'password', 'department', 'designation', 'face_image']
        widgets = {
            'password': forms.PasswordInput(),  # Hide password input
        }

    def save(self, commit=True):
        user = super().save(commit=False)
        user.set_password(self.cleaned_data['password'])  # Proper password hashing
        if commit:
            user.save()
        return user


# Department Form
class DepartmentForm(forms.ModelForm):
    class Meta:
        model = Department
        fields = ['name']


# Designation Form
class DesignationForm(forms.ModelForm):
    class Meta:
        model = Designation
        fields = ['name', 'department']


# Employee Form (General)
class EmployeeForm(forms.ModelForm):
    class Meta:
        model = Employee
        fields = '__all__'
        widgets = {
            'password': forms.PasswordInput(),  # Secure password input
            'date_of_joining': forms.DateInput(attrs={'type': 'date'}),
        }


# Wallet Update Form
class WalletUpdateForm(forms.ModelForm):
    class Meta:
        model = Wallet
        fields = ['user', 'balance']


# Expense Form
class ExpenseForm(forms.ModelForm):
    class Meta:
        model = Expense
        fields = ['amount', 'description']


# Employee Edit Form
class EmployeeEditForm(forms.ModelForm):
    class Meta:
        model = Employee
        fields = ['username', 'email', 'department', 'designation']
        widgets = {
            'department': forms.Select(attrs={'class': 'form-control'}),
            'designation': forms.Select(attrs={'class': 'form-control'}),
        }

    def clean(self):
        cleaned_data = super().clean()
        if self.instance.is_staff or self.instance.is_superuser:
            cleaned_data['department'] = None
            cleaned_data['designation'] = None
        return cleaned_data