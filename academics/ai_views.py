from django.contrib.auth.decorators import login_required
from django.shortcuts import get_object_or_404, redirect, render
from django.views.decorators.http import require_http_methods

from academics.ai_services import (
    AIServiceError,
    generate_practice_questions,
    generate_study_plan,
    generate_topic_explanation,
)
from academics.models import Subject


@login_required(login_url="accounts:login")
@require_http_methods(["GET", "POST"])
def ai_learning_view(request):
    if request.user.role != request.user.Role.STUDENT:
        return redirect("accounts:home")

    subjects = Subject.objects.filter(
        enrollments__student=request.user,
        is_active=True,
    ).distinct().order_by("name")

    context = {
        "subjects": subjects,
        "selected_subject_id": "",
        "selected_tool": "explanation",
        "difficulty": "beginner",
        "topic": "",
        "question_count": "5",
        "result": None,
        "error": None,
    }

    if request.method == "GET":
        return render(request, "academics/ai_learning.html", context)

    context["selected_subject_id"] = request.POST.get("subject", "")
    context["selected_tool"] = request.POST.get("tool", "explanation")
    context["difficulty"] = request.POST.get("difficulty", "beginner")
    context["topic"] = request.POST.get("topic", "").strip()
    context["question_count"] = request.POST.get("question_count", "5")

    try:
        try:
            subject_id = int(context["selected_subject_id"])
        except (TypeError, ValueError):
            raise AIServiceError("Choose an enrolled subject.") from None

        subject = get_object_or_404(subjects, pk=subject_id)
        tool = context["selected_tool"]

        if tool == "explanation":
            result = generate_topic_explanation(
                request.user,
                subject,
                context["topic"],
                context["difficulty"],
            )
        elif tool == "study_plan":
            result = generate_study_plan(request.user, subject)
        elif tool == "practice":
            try:
                question_count = int(context["question_count"])
            except (TypeError, ValueError):
                raise AIServiceError(
                    "Enter a valid number of practice questions."
                ) from None

            result = generate_practice_questions(
                request.user,
                subject,
                context["topic"],
                context["difficulty"],
                question_count,
            )
        else:
            raise AIServiceError("Select a valid AI learning tool.")

        context["result"] = result

    except AIServiceError as error:
        context["error"] = str(error)

    return render(request, "academics/ai_learning.html", context)
