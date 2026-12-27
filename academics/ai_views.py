from django.contrib.auth.decorators import login_required
from django.shortcuts import get_object_or_404, redirect, render
from django.views.decorators.http import require_http_methods

from academics.ai_services import (
    MAX_SUMMARY_SOURCE_LENGTH,
    AIServiceError,
    answer_educational_question,
    generate_practice_questions,
    generate_study_notes,
    generate_study_plan,
    generate_teacher_assessment_draft,
    generate_topic_explanation,
    summarize_educational_content,
)
from academics.forms import TeacherAssessmentDraftForm
from academics.models import Subject

AI_TOOLS = {
    "explanation",
    "notes",
    "study_plan",
    "practice",
    "summary",
    "question",
}


@login_required(login_url="accounts:login")
@require_http_methods(["GET", "POST"])
def ai_learning_view(request):
    if request.user.role == request.user.Role.TEACHER:
        if not request.user.can_access_teacher_workspace:
            return redirect("accounts:home")
        return _teacher_ai_learning_view(request)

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

    requested_tool = request.GET.get("tool", "explanation")
    if requested_tool not in AI_TOOLS:
        requested_tool = "explanation"

    context = {
        "subjects": subjects,
        "selected_subject_id": "",
        "selected_tool": requested_tool,
        "difficulty": "beginner",
        "topic": "",
        "question_count": "5",
        "educational_text": "",
        "question": "",
        "summary_source_limit": MAX_SUMMARY_SOURCE_LENGTH,
        "academic_data_consent": False,
        "result": None,
        "error": None,
    }

    if request.method == "GET":
        return render(request, "academics/ai_learning.html", context)

    context["selected_subject_id"] = request.POST.get("subject", "")
    submitted_tool = request.POST.get("tool", "explanation")
    context["selected_tool"] = (
        submitted_tool if submitted_tool in AI_TOOLS else "explanation"
    )
    context["difficulty"] = request.POST.get("difficulty", "beginner")
    context["topic"] = request.POST.get("topic", "").strip()
    context["question_count"] = request.POST.get("question_count", "5")
    context["educational_text"] = request.POST.get("educational_text", "").strip()
    context["question"] = request.POST.get("question", "").strip()
    context["academic_data_consent"] = (
        request.POST.get("academic_data_consent") == "yes"
    )

    try:
        if submitted_tool not in AI_TOOLS:
            raise AIServiceError("Select a valid AI learning tool.")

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
            result = generate_study_plan(
                request.user,
                subject,
                consent_to_share_academic_data=context["academic_data_consent"],
            )
        elif tool == "notes":
            result = generate_study_notes(
                request.user,
                subject,
                context["topic"],
                context["difficulty"],
            )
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
        elif tool == "summary":
            result = summarize_educational_content(
                request.user,
                subject,
                context["educational_text"],
            )
        elif tool == "question":
            result = answer_educational_question(
                request.user,
                subject,
                context["question"],
                context["difficulty"],
            )
        else:
            raise AIServiceError("Select a valid AI learning tool.")

        context["result"] = result

    except AIServiceError as error:
        context["error"] = str(error)

    return render(request, "academics/ai_learning.html", context)


def _teacher_ai_learning_view(request):
    form_data = request.POST if request.method == "POST" else None
    form = TeacherAssessmentDraftForm(
        form_data,
        teacher=request.user,
    )
    result = None
    error = None
    selected_subject = None

    if request.method == "GET":
        requested_subject = request.GET.get("subject")
        if (
            requested_subject
            and form.fields["subject"].queryset.filter(pk=requested_subject).exists()
        ):
            form.initial["subject"] = requested_subject

    elif form.is_valid():
        selected_subject = form.cleaned_data["subject"]
        try:
            result = generate_teacher_assessment_draft(
                request.user,
                selected_subject,
                form.cleaned_data["topic"],
                form.cleaned_data["difficulty"],
                int(form.cleaned_data["question_count"]),
            )
        except AIServiceError as service_error:
            error = str(service_error)

    return render(
        request,
        "academics/ai_learning.html",
        {
            "is_teacher": True,
            "subjects": form.fields["subject"].queryset,
            "form": form,
            "result": result,
            "error": error,
            "selected_subject": selected_subject,
        },
    )
