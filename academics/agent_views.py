from django.contrib.auth.decorators import login_required
from django.shortcuts import get_object_or_404, redirect, render
from django.views.decorators.http import require_http_methods

from academics.agent_services import run_learning_agent
from academics.ai_services import AIServiceError
from academics.models import Subject


@login_required(login_url="accounts:login")
@require_http_methods(["GET", "POST"])
def agent_learning_view(request):
    if request.user.role != request.user.Role.STUDENT:
        return redirect("accounts:home")

    subjects = (
        Subject.objects.filter(
            enrollments__student=request.user,
            is_active=True,
        )
        .distinct()
        .order_by("name")
    )

    context = {
        "subjects": subjects,
        "selected_subject_id": "",
        "goal": "",
        "difficulty": "beginner",
        "academic_data_consent": False,
        "result": None,
        "error": None,
    }

    if request.method == "GET":
        return render(
            request,
            "academics/agent_learning.html",
            context,
        )

    context["selected_subject_id"] = request.POST.get("subject", "")
    context["goal"] = request.POST.get("goal", "").strip()
    context["difficulty"] = request.POST.get("difficulty", "beginner")
    context["academic_data_consent"] = (
        request.POST.get("academic_data_consent") == "yes"
    )

    try:
        try:
            subject_id = int(context["selected_subject_id"])
        except (TypeError, ValueError):
            raise AIServiceError("Choose an enrolled subject.") from None

        subject = get_object_or_404(subjects, pk=subject_id)

        context["result"] = run_learning_agent(
            request.user,
            subject,
            context["goal"],
            context["difficulty"],
            consent_to_share_academic_data=context["academic_data_consent"],
        )

    except AIServiceError as error:
        context["error"] = str(error)

    return render(
        request,
        "academics/agent_learning.html",
        context,
    )
