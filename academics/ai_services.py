import json

from django.conf import settings
from groq import APIConnectionError, APIError, Groq

from academics.models import AcademicRecord, Assessment, Enrollment


class AIServiceError(Exception):
    """Raised when an AI feature cannot complete its request."""


def _check_student_enrollment(student, subject):
    if not student.is_authenticated or student.role != student.Role.STUDENT:
        raise AIServiceError("Only students can use these learning tools.")

    if not subject.is_active:
        raise AIServiceError("This subject is not currently active.")

    enrolled = Enrollment.objects.filter(
        student=student,
        subject=subject,
    ).exists()

    if not enrolled:
        raise AIServiceError("You are not enrolled in this subject.")


def _generate_response(system_prompt, user_prompt, max_tokens=700):
    if not settings.GROQ_API_KEY:
        raise AIServiceError(
            "The AI service is not configured. Please contact the administrator."
        )

    try:
        client = Groq(api_key=settings.GROQ_API_KEY)

        response = client.chat.completions.create(
            model=settings.GROQ_MODEL,
            messages=[
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": user_prompt},
            ],
            temperature=0.6,
            max_completion_tokens=max_tokens,
        )

        content = response.choices[0].message.content

        if not content:
            raise AIServiceError("The AI service returned an empty response.")

        return content.strip()

    except AIServiceError:
        raise
    except (APIError, APIConnectionError) as error:
        raise AIServiceError(
            "The AI service is temporarily unavailable. Please try again later."
        ) from error


def generate_topic_explanation(student, subject, topic, difficulty="beginner"):
    _check_student_enrollment(student, subject)

    topic = topic.strip()

    if not topic or len(topic) > 120:
        raise AIServiceError("Enter a topic of 1 to 120 characters.")

    if difficulty not in {"beginner", "intermediate", "advanced"}:
        raise AIServiceError("Select a valid difficulty level.")

    system_prompt = (
        "You are an educational tutor. Explain concepts accurately and clearly. "
        "Use simple language appropriate to the requested difficulty. "
        "Include a short example and a few key points. "
        "Do not claim that your explanation is official course material."
    )

    user_prompt = (
        f"Subject: {subject.name}\n"
        f"Topic: {topic}\n"
        f"Difficulty: {difficulty}\n\n"
        "Explain this topic to a student. Include an example and a short recap."
    )

    return _generate_response(system_prompt, user_prompt)


def _get_student_subject_context(student, subject):
    records = AcademicRecord.objects.filter(
        student=student,
        assessment__subject=subject,
    ).select_related("assessment").order_by("-graded_at")[:5]

    recent_results = []

    for record in records:
        total = record.assessment.total_marks
        percentage = (
            round(float(record.marks_obtained / total * 100), 1)
            if total else 0
        )

        recent_results.append({
            "assessment": record.assessment.title,
            "marks": f"{record.marks_obtained}/{total}",
            "percentage": percentage,
            "feedback": record.feedback[:500],
        })

    pending = Assessment.objects.filter(
        subject=subject,
        subject__enrollments__student=student,
    ).exclude(
        records__student=student,
    ).order_by("due_date")[:5]

    pending_assessments = [
        {
            "title": assessment.title,
            "type": assessment.get_assessment_type_display(),
            "due_date": (
                assessment.due_date.isoformat()
                if assessment.due_date else "Not specified"
            ),
        }
        for assessment in pending
    ]

    return {
        "subject": subject.name,
        "recent_results": recent_results,
        "pending_assessments": pending_assessments,
    }


def generate_study_plan(student, subject):
    _check_student_enrollment(student, subject)

    context = _get_student_subject_context(student, subject)

    system_prompt = (
        "You are an educational study planner. Create realistic and practical "
        "study plans based only on the supplied academic information. "
        "Do not invent grades, deadlines, or course requirements. "
        "If there is insufficient information, clearly say so."
    )

    user_prompt = (
        "Create a personalized study plan for this student.\n\n"
        f"{json.dumps(context, indent=2)}\n\n"
        "Include:\n"
        "1. Areas that appear to need attention.\n"
        "2. A simple seven-day study plan.\n"
        "3. Suggested revision activities.\n"
        "4. Pending assessments to prepare for.\n"
        "Do not assume that missing results mean poor performance."
    )

    return _generate_response(system_prompt, user_prompt, max_tokens=900)


def generate_practice_questions(
    student,
    subject,
    topic,
    difficulty="beginner",
    question_count=5,
):
    _check_student_enrollment(student, subject)

    topic = topic.strip()

    if not topic or len(topic) > 120:
        raise AIServiceError("Enter a topic of 1 to 120 characters.")

    if difficulty not in {"beginner", "intermediate", "advanced"}:
        raise AIServiceError("Select a valid difficulty level.")

    if question_count not in range(3, 11):
        raise AIServiceError("Choose between 3 and 10 questions.")

    system_prompt = (
        "You are an educational assessment assistant. "
        "Create original multiple-choice practice questions. "
        "Each question must have exactly four options, one correct answer, "
        "and a short explanation. Make the questions relevant to the topic."
    )

    user_prompt = (
        f"Subject: {subject.name}\n"
        f"Topic: {topic}\n"
        f"Difficulty: {difficulty}\n"
        f"Number of questions: {question_count}\n\n"
        "Generate practice MCQs. Number each question and label options A, B, C, D. "
        "After each question, provide the correct answer and a short explanation. "
        "Clearly label this material as practice, not an official assessment."
    )

    return _generate_response(
        system_prompt,
        user_prompt,
        max_tokens=1200,
    )
