from django import forms


class GradePredictionForm(forms.Form):
    g1 = forms.IntegerField(
        widget=forms.NumberInput(attrs={"class": "field w-full", "step": "1"}),
        label="First-period grade (G1)",
        min_value=0,
        max_value=20,
        help_text="Enter a whole-number Mathematics grade from 0 to 20.",
    )
    g2 = forms.IntegerField(
        widget=forms.NumberInput(attrs={"class": "field w-full", "step": "1"}),
        label="Second-period grade (G2)",
        min_value=0,
        max_value=20,
        help_text="Enter a whole-number Mathematics grade from 0 to 20.",
    )
