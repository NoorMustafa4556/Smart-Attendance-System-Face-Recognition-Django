from django import forms
from .models import Student

class AttendanceForm(forms.Form):
    student_id = forms.CharField(max_length=10)
    selfie = forms.ImageField()

class StudentForm(forms.ModelForm):
    class Meta:
        model = Student
        fields = ['student_id', 'name', 'face_image']
        widgets = {
            'student_id': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'e.g., STD-001'}),
            'name': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Full Name'}),
            'face_image': forms.FileInput(attrs={'class': 'form-control'}),
        }