from decimal import Decimal

from django.db.models import Count

from academics.models import AcademicRecord, Assessment, Enrollment


def get_student_performance(student):
    enrollments = (
        Enrollment.objects.filter(
            student=student,
            subject__is_active=True,
        )
        .select_related("subject", "subject__teacher")
    )

    records = list(
        AcademicRecord.objects.filter(student=student)
        .select_related("assessment", "assessment__subject")
        .order_by("-graded_at")
    )

    subject_totals = {}

    for record in records:
        subject_id = record.assessment.subject_id

        if subject_id not in subject_totals:
            subject_totals[subject_id] = {
                "obtained": Decimal("0"),
                "possible": Decimal("0"),
                "count": 0,
            }

        totals = subject_totals[subject_id]
        totals["obtained"] += record.marks_obtained
        totals["possible"] += record.assessment.total_marks
        totals["count"] += 1

    subjects = []

    for enrollment in enrollments:
        subject = enrollment.subject
        totals = subject_totals.get(subject.id)

        percentage = None

        if totals and totals["possible"] > 0:
            percentage = round(
                float(totals["obtained"] / totals["possible"] * 100),
                1,
            )

        subjects.append({
            "subject": subject,
            "percentage": percentage,
            "assessment_count": totals["count"] if totals else 0,
        })

    total_obtained = sum(
        (record.marks_obtained for record in records),
        Decimal("0"),
    )
    total_possible = sum(
        (record.assessment.total_marks for record in records),
        Decimal("0"),
    )

    overall_percentage = None

    if total_possible > 0:
        overall_percentage = round(
            float(total_obtained / total_possible * 100),
            1,
        )

    pending_assessments = (
        Assessment.objects.filter(
            subject__enrollments__student=student,
            subject__is_active=True,
        )
        .exclude(records__student=student)
        .distinct()
        .count()
    )

    return {
        "subjects": subjects,
        "overall_percentage": overall_percentage,
        "completed_assessments": len(records),
        "pending_assessments": pending_assessments,
        "recent_records": records[:8],
    }


def get_teacher_performance(teacher):
    subjects = list(
        teacher.teaching_subjects.filter(is_active=True)
        .annotate(
            student_count=Count(
                "enrollments",
                distinct=True,
            ),
            assessment_count=Count(
                "assessments",
                distinct=True,
            ),
        )
        .prefetch_related("enrollments__student")
    )

    records = list(
        AcademicRecord.objects.filter(
            assessment__subject__teacher=teacher,
            assessment__subject__is_active=True,
        ).select_related("assessment", "assessment__subject", "student")
    )

    subject_totals = {}
    students_with_results = set()

    total_obtained = Decimal("0")
    total_possible = Decimal("0")

    for record in records:
        subject_id = record.assessment.subject_id

        if subject_id not in subject_totals:
            subject_totals[subject_id] = {
                "obtained": Decimal("0"),
                "possible": Decimal("0"),
                "count": 0,
                "students": set(),
            }

        totals = subject_totals[subject_id]
        totals["obtained"] += record.marks_obtained
        totals["possible"] += record.assessment.total_marks
        totals["count"] += 1
        totals["students"].add(record.student_id)

        students_with_results.add(record.student_id)
        total_obtained += record.marks_obtained
        total_possible += record.assessment.total_marks

    subject_analytics = []
    all_enrolled_students = set()
    students_without_results = set()

    for subject in subjects:
        totals = subject_totals.get(subject.id, {
            "obtained": Decimal("0"),
            "possible": Decimal("0"),
            "count": 0,
            "students": set(),
        })

        enrolled_students = {
            enrollment.student_id
            for enrollment in subject.enrollments.all()
        }
        all_enrolled_students.update(enrolled_students)

        without_results = enrolled_students - totals["students"]
        students_without_results.update(without_results)

        percentage = None

        if totals["possible"] > 0:
            percentage = round(
                float(totals["obtained"] / totals["possible"] * 100),
                1,
            )

        subject_analytics.append({
            "subject": subject,
            "percentage": percentage,
            "graded_record_count": totals["count"],
            "students_without_results": len(without_results),
        })

    overall_percentage = None

    if total_possible > 0:
        overall_percentage = round(
            float(total_obtained / total_possible * 100),
            1,
        )

    return {
        "subjects": subjects,
        "subject_analytics": subject_analytics,
        "subject_count": len(subjects),
        "student_count": len(all_enrolled_students),
        "assessment_count": sum(
            subject.assessment_count for subject in subjects
        ),
        "graded_record_count": len(records),
        "overall_percentage": overall_percentage,
        "students_without_results": len(
            all_enrolled_students - students_with_results
        ),
    }


