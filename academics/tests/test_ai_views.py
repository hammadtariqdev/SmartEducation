from unittest.mock import patch

from django.test import TestCase
from django.urls import reverse

from academics.ai_services import AIServiceError
from academics.models import Enrollment, Subject
from accounts.models import User


class AILearningViewTests(TestCase):
    def setUp(self):
        self.teacher = User.objects.create_user(
            username="ai_teacher",
            email="teacher@example.com",
            password="TestPassword123!",
            role=User.Role.TEACHER,
        )
        self.student = User.objects.create_user(
            username="ai_student",
            email="student@example.com",
            password="TestPassword123!",
            role=User.Role.STUDENT,
        )
        self.other_student = User.objects.create_user(
            username="other_student",
            email="other@example.com",
            password="TestPassword123!",
            role=User.Role.STUDENT,
        )

        self.subject = Subject.objects.create(
            name="Data Science",
            code="DS101",
            teacher=self.teacher,
            is_active=True,
        )
        Enrollment.objects.create(
            student=self.student,
            subject=self.subject,
        )

        self.url = reverse("academics:ai_learning")

    def test_anonymous_user_is_redirected_to_login(self):
        response = self.client.get(self.url)

        self.assertEqual(response.status_code, 302)
        self.assertIn(reverse("accounts:login"), response.url)

    def test_student_ai_form_exposes_submission_feedback_state(self):
        self.client.force_login(self.student)

        response = self.client.get(self.url)

        self.assertContains(response, "data-disable-on-submit")
        self.assertContains(
            response,
            'data-loading-label="Generating learning material…"',
        )

    def test_pending_teacher_is_redirected_from_ai_page(self):
        self.client.force_login(self.teacher)

        response = self.client.get(self.url)

        self.assertRedirects(
            response,
            reverse("accounts:home"),
            fetch_redirect_response=False,
        )

    @patch("academics.ai_views.generate_teacher_assessment_draft")
    def test_approved_teacher_can_generate_draft_for_owned_subject(
        self,
        mock_generate,
    ):
        self.teacher.teacher_status = User.TeacherStatus.APPROVED
        self.teacher.save(update_fields=["teacher_status"])
        mock_generate.return_value = "Draft questions for review."
        self.client.force_login(self.teacher)

        response = self.client.post(
            self.url,
            {
                "subject": self.subject.pk,
                "topic": "Data visualisation",
                "difficulty": "intermediate",
                "question_count": "4",
            },
        )

        self.assertEqual(response.status_code, 200)
        self.assertTrue(response.context["is_teacher"])
        self.assertContains(response, "AI Assessment Draft Assistant")
        self.assertContains(response, "Draft questions for review.")
        self.assertContains(response, "data-loading-label=")
        self.assertContains(
            response,
            reverse("academics:subject_assessments", args=[self.subject.pk]),
        )
        mock_generate.assert_called_once_with(
            self.teacher,
            self.subject,
            "Data visualisation",
            "intermediate",
            4,
        )

    @patch("academics.ai_views.generate_teacher_assessment_draft")
    def test_teacher_cannot_submit_foreign_subject_to_draft_form(
        self,
        mock_generate,
    ):
        self.teacher.teacher_status = User.TeacherStatus.APPROVED
        self.teacher.save(update_fields=["teacher_status"])
        other_teacher = User.objects.create_user(
            username="ai_other_teacher",
            password="TestPassword123!",
            role=User.Role.TEACHER,
            teacher_status=User.TeacherStatus.APPROVED,
        )
        foreign_subject = Subject.objects.create(
            name="Foreign subject",
            code="FS102",
            teacher=other_teacher,
        )
        self.client.force_login(self.teacher)

        response = self.client.post(
            self.url,
            {
                "subject": foreign_subject.pk,
                "topic": "Data visualisation",
                "difficulty": "beginner",
                "question_count": "5",
            },
        )

        self.assertEqual(response.status_code, 200)
        self.assertTrue(response.context["form"].errors)
        mock_generate.assert_not_called()

    def test_teacher_dashboard_links_to_subject_specific_ai_draft(self):
        self.teacher.teacher_status = User.TeacherStatus.APPROVED
        self.teacher.save(update_fields=["teacher_status"])
        self.client.force_login(self.teacher)

        response = self.client.get(reverse("accounts:teacher_workspace"))

        self.assertContains(
            response,
            f"{self.url}?subject={self.subject.pk}",
        )

    @patch(
        "academics.ai_views.generate_teacher_assessment_draft",
        side_effect=AIServiceError("The AI service is temporarily unavailable."),
    )
    def test_teacher_sees_provider_failure_on_draft_page(self, mock_generate):
        self.teacher.teacher_status = User.TeacherStatus.APPROVED
        self.teacher.save(update_fields=["teacher_status"])
        self.client.force_login(self.teacher)

        response = self.client.post(
            self.url,
            {
                "subject": self.subject.pk,
                "topic": "Data visualisation",
                "difficulty": "beginner",
                "question_count": "5",
            },
        )

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "temporarily unavailable")
        mock_generate.assert_called_once()

    def test_student_can_open_ai_learning_page(self):
        self.client.force_login(self.student)

        response = self.client.get(self.url)

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "AI Learning Assistant")
        self.assertContains(response, "Data Science")

    def test_ai_tutor_link_preselects_explanation_tool(self):
        self.client.force_login(self.student)

        response = self.client.get(self.url, {"tool": "explanation"})

        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.context["selected_tool"], "explanation")

    def test_study_plan_link_preselects_study_plan_tool(self):
        self.client.force_login(self.student)

        response = self.client.get(self.url, {"tool": "study_plan"})

        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.context["selected_tool"], "study_plan")

    @patch("academics.ai_services.Groq")
    def test_study_plan_requires_academic_data_consent(self, mock_groq):
        self.client.force_login(self.student)

        response = self.client.post(
            self.url,
            {
                "subject": self.subject.pk,
                "tool": "study_plan",
            },
        )

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Confirm sharing your academic details")
        mock_groq.assert_not_called()

    def test_practice_link_preselects_practice_tool(self):
        self.client.force_login(self.student)

        response = self.client.get(self.url, {"tool": "practice"})

        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.context["selected_tool"], "practice")

    def test_new_ai_tools_can_be_preselected(self):
        self.client.force_login(self.student)

        for tool in ("notes", "summary", "question"):
            with self.subTest(tool=tool):
                response = self.client.get(self.url, {"tool": tool})

                self.assertEqual(response.status_code, 200)
                self.assertEqual(response.context["selected_tool"], tool)

    def test_invalid_tool_query_defaults_to_explanation(self):
        self.client.force_login(self.student)

        response = self.client.get(self.url, {"tool": "unknown"})

        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.context["selected_tool"], "explanation")

    def test_student_only_sees_enrolled_subjects(self):
        other_subject = Subject.objects.create(
            name="Computer Science",
            code="CS101",
            teacher=self.teacher,
            is_active=True,
        )
        self.client.force_login(self.student)

        response = self.client.get(self.url)

        self.assertContains(response, "Data Science")
        self.assertNotContains(response, "Computer Science")

        self.assertEqual(
            list(response.context["subjects"]),
            [self.subject],
        )
        self.assertNotIn(other_subject, response.context["subjects"])

    @patch("academics.ai_views.generate_topic_explanation")
    def test_student_can_request_topic_explanation(self, mock_generate):
        mock_generate.return_value = "A linear regression explanation."
        self.client.force_login(self.student)

        response = self.client.post(
            self.url,
            {
                "subject": self.subject.pk,
                "tool": "explanation",
                "topic": "Linear Regression",
                "difficulty": "beginner",
            },
        )

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "A linear regression explanation.")
        mock_generate.assert_called_once_with(
            self.student,
            self.subject,
            "Linear Regression",
            "beginner",
        )

    @patch("academics.ai_views.generate_study_plan")
    def test_student_can_request_study_plan(self, mock_generate):
        mock_generate.return_value = "Your seven-day study plan."
        self.client.force_login(self.student)

        response = self.client.post(
            self.url,
            {
                "subject": self.subject.pk,
                "tool": "study_plan",
                "academic_data_consent": "yes",
            },
        )

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Your seven-day study plan.")
        mock_generate.assert_called_once_with(
            self.student,
            self.subject,
            consent_to_share_academic_data=True,
        )

    @patch("academics.ai_views.generate_practice_questions")
    def test_student_can_request_practice_questions(self, mock_generate):
        mock_generate.return_value = "Practice question one."
        self.client.force_login(self.student)

        response = self.client.post(
            self.url,
            {
                "subject": self.subject.pk,
                "tool": "practice",
                "topic": "Python Lists",
                "difficulty": "intermediate",
                "question_count": "5",
            },
        )

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Practice question one.")
        mock_generate.assert_called_once_with(
            self.student,
            self.subject,
            "Python Lists",
            "intermediate",
            5,
        )

    @patch("academics.ai_views.generate_study_notes")
    def test_student_can_request_study_notes(self, mock_generate):
        mock_generate.return_value = "Organized Python notes."
        self.client.force_login(self.student)

        response = self.client.post(
            self.url,
            {
                "subject": self.subject.pk,
                "tool": "notes",
                "topic": "Python Lists",
                "difficulty": "intermediate",
            },
        )

        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.context["selected_tool"], "notes")
        self.assertContains(response, "Organized Python notes.")
        mock_generate.assert_called_once_with(
            self.student,
            self.subject,
            "Python Lists",
            "intermediate",
        )

    @patch("academics.ai_views.summarize_educational_content")
    def test_student_can_summarize_educational_content(self, mock_generate):
        mock_generate.return_value = "A concise source summary."
        self.client.force_login(self.student)
        source_text = "Educational source material about data science."

        response = self.client.post(
            self.url,
            {
                "subject": self.subject.pk,
                "tool": "summary",
                "educational_text": source_text,
            },
        )

        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.context["selected_tool"], "summary")
        self.assertContains(response, "A concise source summary.")
        mock_generate.assert_called_once_with(
            self.student,
            self.subject,
            source_text,
        )

    @patch("academics.ai_views.answer_educational_question")
    def test_student_can_ask_an_educational_question(self, mock_generate):
        mock_generate.return_value = "An educational answer."
        self.client.force_login(self.student)
        question = "How does linear regression estimate a line?"

        response = self.client.post(
            self.url,
            {
                "subject": self.subject.pk,
                "tool": "question",
                "question": question,
                "difficulty": "advanced",
            },
        )

        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.context["selected_tool"], "question")
        self.assertContains(response, "An educational answer.")
        mock_generate.assert_called_once_with(
            self.student,
            self.subject,
            question,
            "advanced",
        )

    def test_new_tools_display_validation_errors_for_missing_input(self):
        self.client.force_login(self.student)
        requests = (
            ("notes", {"topic": ""}, "Enter a topic"),
            ("summary", {"educational_text": ""}, "Enter educational text"),
            ("question", {"question": ""}, "Enter an educational question"),
        )

        for tool, tool_data, error in requests:
            with self.subTest(tool=tool):
                response = self.client.post(
                    self.url,
                    {"subject": self.subject.pk, "tool": tool, **tool_data},
                )

                self.assertEqual(response.status_code, 200)
                self.assertEqual(response.context["selected_tool"], tool)
                self.assertContains(response, error)

    def test_student_cannot_use_another_students_subject(self):
        other_subject = Subject.objects.create(
            name="Unenrolled Subject",
            code="UN101",
            teacher=self.teacher,
            is_active=True,
        )
        self.client.force_login(self.student)

        response = self.client.post(
            self.url,
            {
                "subject": other_subject.pk,
                "tool": "study_plan",
            },
        )

        self.assertEqual(response.status_code, 404)

    @patch("academics.ai_views.generate_topic_explanation")
    def test_ai_service_error_is_displayed(self, mock_generate):
        from academics.ai_services import AIServiceError

        mock_generate.side_effect = AIServiceError(
            "The AI service is temporarily unavailable."
        )
        self.client.force_login(self.student)

        response = self.client.post(
            self.url,
            {
                "subject": self.subject.pk,
                "tool": "explanation",
                "topic": "Statistics",
                "difficulty": "beginner",
            },
        )

        self.assertEqual(response.status_code, 200)
        self.assertContains(
            response,
            "The AI service is temporarily unavailable.",
        )

    def test_student_without_subjects_sees_empty_state(self):
        self.client.force_login(self.other_student)

        response = self.client.get(self.url)

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "No active subjects")
