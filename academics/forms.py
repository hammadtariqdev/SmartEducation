from django import forms

from accounts.models import User

from .models import Enrollment, Subject


class SubjectForm(forms.ModelForm):
    class Meta:
        model = Subject
        fields = ("name", "code", "description")
        widgets = {
            "name": forms.TextInput(
                attrs={
                    "class": "field",
                    "placeholder": "e.g. Introduction to Programming",
                }
            ),
            "code": forms.TextInput(
                attrs={
                    "class": "field",
                    "placeholder": "e.g. CS101",
                }
            ),
            "description": forms.Textarea(
                attrs={
                    "class": "field",
                    "rows": 3,
                    "placeholder": "Brief description of this subject",
                }
            ),
        }

    def clean_code(self):
        code = self.cleaned_data["code"].strip().upper()
        duplicate = Subject.objects.filter(code__iexact=code)

        if self.instance.pk:
            duplicate = duplicate.exclude(pk=self.instance.pk)

        if duplicate.exists():
            raise forms.ValidationError("A subject with this code already exists.")

        return code


class EnrollmentForm(forms.Form):
    student_platform_id = forms.CharField(
        max_length=20,
        label="Student platform ID",
        widget=forms.TextInput(
            attrs={
                "class": "field",
                "placeholder": "e.g. STD-A1B2C3D4E5",
                "autocomplete": "off",
            }
        ),
    )

    def __init__(self, *args, subject, **kwargs):
        self.subject = subject
        self.student = None
        super().__init__(*args, **kwargs)

    def clean_student_platform_id(self):
        platform_id = self.cleaned_data["student_platform_id"].strip().upper()

        try:
            student = User.objects.get(
                username=platform_id,
                role=User.Role.STUDENT,
                is_active=True,
            )
        except User.DoesNotExist:
            raise forms.ValidationError(
                "No active student account was found with this platform ID."
            )

        if Enrollment.objects.filter(
            student=student,
            subject=self.subject,
        ).exists():
            raise forms.ValidationError(
                "This student is already enrolled in this subject."
            )

        self.student = student
        return platform_id
