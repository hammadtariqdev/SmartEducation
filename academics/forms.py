from django import forms

from .models import Subject


class SubjectForm(forms.ModelForm):
    class Meta:
        model = Subject
        fields = ("name", "code", "description")
        widgets = {
            "name": forms.TextInput(attrs={
                "class": "field",
                "placeholder": "e.g. Introduction to Programming",
            }),
            "code": forms.TextInput(attrs={
                "class": "field",
                "placeholder": "e.g. CS101",
            }),
            "description": forms.Textarea(attrs={
                "class": "field",
                "rows": 3,
                "placeholder": "Brief description of this subject",
            }),
        }

    def clean_code(self):
        code = self.cleaned_data["code"].strip().upper()

        duplicate = Subject.objects.filter(code__iexact=code)

        if self.instance.pk:
            duplicate = duplicate.exclude(pk=self.instance.pk)

        if duplicate.exists():
            raise forms.ValidationError(
                "A subject with this code already exists."
            )

        return code
