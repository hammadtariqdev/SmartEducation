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


class AssessmentForm(forms.ModelForm):
    class Meta:
        from .models import Assessment

        model = Assessment
        fields = ("title", "assessment_type", "total_marks", "due_date")
        widgets = {
            "title": forms.TextInput(
                attrs={
                    "class": "field",
                    "placeholder": "e.g. Introduction to Python Quiz",
                }
            ),
            "assessment_type": forms.Select(attrs={"class": "field"}),
            "total_marks": forms.NumberInput(
                attrs={"class": "field", "min": "0.01", "step": "0.01"}
            ),
            "due_date": forms.DateInput(attrs={"class": "field", "type": "date"}),
        }


class GradeForm(forms.Form):
    marks_obtained = forms.DecimalField(
        min_value=0,
        max_digits=7,
        decimal_places=2,
        widget=forms.NumberInput(attrs={"class": "field", "min": "0", "step": "0.01"}),
    )
    feedback = forms.CharField(
        required=False,
        widget=forms.Textarea(
            attrs={
                "class": "field",
                "rows": 2,
                "placeholder": "Optional feedback for the student",
            }
        ),
    )

    def __init__(self, *args, assessment, **kwargs):
        self.assessment = assessment
        super().__init__(*args, **kwargs)

        for field_name, field in self.fields.items():
            bound_field = self[field_name]
            if bound_field.errors:
                field.widget.attrs["aria-invalid"] = "true"
                field.widget.attrs["aria-describedby"] = (
                    f"{bound_field.id_for_label}-error"
                )

    def clean_marks_obtained(self):
        marks = self.cleaned_data["marks_obtained"]

        if marks > self.assessment.total_marks:
            raise forms.ValidationError(
                f"Marks cannot exceed {self.assessment.total_marks}."
            )

        return marks


class TeacherAssessmentDraftForm(forms.Form):
    DIFFICULTY_CHOICES = (
        ("beginner", "Beginner"),
        ("intermediate", "Intermediate"),
        ("advanced", "Advanced"),
    )
    QUESTION_COUNT_CHOICES = tuple((str(count), str(count)) for count in range(3, 11))

    subject = forms.ModelChoiceField(
        queryset=Subject.objects.none(),
        widget=forms.Select(attrs={"class": "field w-full"}),
    )
    topic = forms.CharField(
        max_length=120,
        widget=forms.TextInput(attrs={"class": "field w-full", "autocomplete": "off"}),
    )
    difficulty = forms.ChoiceField(
        choices=DIFFICULTY_CHOICES,
        widget=forms.Select(attrs={"class": "field w-full"}),
    )
    question_count = forms.ChoiceField(
        choices=QUESTION_COUNT_CHOICES,
        initial="5",
        label="Number of draft questions",
        widget=forms.Select(attrs={"class": "field w-full"}),
    )

    def __init__(self, *args, teacher, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields["subject"].queryset = Subject.objects.filter(
            teacher=teacher,
            is_active=True,
        ).order_by("name")
