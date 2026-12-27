from django.contrib.auth.decorators import login_required
from django.shortcuts import redirect, render
from django.views.decorators.http import require_http_methods

from academics.prediction_forms import GradePredictionForm
from academics.prediction_services import (
    PredictionServiceError,
    predict_final_grade,
)


@login_required(login_url="accounts:login")
@require_http_methods(["GET", "POST"])
def research_prediction_view(request):
    allowed = request.user.role == request.user.Role.STUDENT or (
        request.user.can_access_teacher_workspace
    )
    if not allowed:
        return redirect("accounts:home")

    form = GradePredictionForm(request.POST or None)
    result = None
    error = None

    if request.method == "POST" and form.is_valid():
        try:
            result = predict_final_grade(
                form.cleaned_data["g1"],
                form.cleaned_data["g2"],
            )
        except PredictionServiceError as service_error:
            error = str(service_error)

    return render(
        request,
        "academics/research_prediction.html",
        {
            "form": form,
            "result": result,
            "error": error,
        },
    )
