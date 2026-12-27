import json

from academics.ai_services import (
    ACADEMIC_DATA_CONSENT_ERROR,
    AIServiceError,
    _check_student_enrollment,
    _generate_response,
    _get_student_subject_context,
    generate_practice_questions,
    generate_study_plan,
    generate_topic_explanation,
)
from academics.services import get_student_performance

MAX_AGENT_ACTIONS = 2
MIN_ASSESSMENTS_FOR_SUBJECT_COMPARISON = 2
AGENT_SELECTABLE_TOOLS = {"practice_questions", "topic_explanation"}
RESOURCE_CATALOG = (
    (
        "Khan Academy",
        "https://www.khanacademy.org/",
        "Free lessons and practice activities; search for the subject or focus area.",
    ),
    (
        "OpenStax",
        "https://openstax.org/subjects",
        "Free, openly licensed textbooks for supported subject areas.",
    ),
    (
        "MIT OpenCourseWare",
        "https://ocw.mit.edu/",
        "Open course materials and lecture resources; availability varies by topic.",
    ),
)


def analyze_student_performance(student):
    performance = get_student_performance(student)
    all_subjects = [
        {
            "name": item["subject"].name,
            "percentage": item["percentage"],
            "assessment_count": item["assessment_count"],
        }
        for item in performance["subjects"]
    ]
    all_scored_subjects = [
        item for item in all_subjects if item["percentage"] is not None
    ]
    all_scored_subjects.sort(key=lambda item: item["percentage"])
    comparable_subjects = [
        item
        for item in all_scored_subjects
        if item["assessment_count"] >= MIN_ASSESSMENTS_FOR_SUBJECT_COMPARISON
    ]
    insufficient_subjects = [
        item
        for item in all_subjects
        if (
            item["percentage"] is None
            or item["assessment_count"] < MIN_ASSESSMENTS_FOR_SUBJECT_COMPARISON
        )
    ]

    if not comparable_subjects:
        insufficient_names = ", ".join(
            f"{item['name']} ({item['assessment_count']} graded)"
            for item in insufficient_subjects
        )
        detail = (
            f" Available subject evidence: {insufficient_names}."
            if insufficient_names
            else ""
        )
        return {
            "summary": (
                "There is not enough evidence to compare subjects. Each subject "
                f"needs at least {MIN_ASSESSMENTS_FOR_SUBJECT_COMPARISON} graded "
                "assessments; no weak subject or topic is identified."
                f"{detail} The application does not store topic tags."
            ),
            "focus_subjects": [],
            "subjects": all_subjects,
            "insufficient_evidence_subjects": insufficient_subjects,
            "topic_level_data_available": False,
        }

    if len(comparable_subjects) == 1:
        focus_subjects = []
        summary = (
            "Only one subject meets the minimum evidence requirement, so a "
            "cross-subject comparison is not possible. No weak subject is "
            "identified from a single-subject comparison."
        )
    else:
        average = sum(item["percentage"] for item in comparable_subjects) / len(
            comparable_subjects
        )
        focus_subjects = [
            item for item in comparable_subjects if item["percentage"] < average
        ]
        if focus_subjects:
            focuses = ", ".join(
                f"{item['name']} ({item['percentage']}%)" for item in focus_subjects
            )
            summary = (
                "Relative focus subjects based on weighted percentages from at "
                f"least {MIN_ASSESSMENTS_FOR_SUBJECT_COMPARISON} graded "
                f"assessments per subject: {focuses}. This is not an "
                "at-risk classification or institutional threshold."
            )
        else:
            summary = (
                "No scored subject is below this student's mean subject "
                "percentage. This does not establish mastery or rule out a need "
                "for topic-level support."
            )
    summary += (
        " The application does not store topic tags, so specific weak topics "
        "cannot be identified from these records."
    )
    if insufficient_subjects:
        names = ", ".join(
            f"{item['name']} ({item['assessment_count']} graded)"
            for item in insufficient_subjects
        )
        summary += f" Excluded from the comparison for insufficient evidence: {names}."

    return {
        "summary": summary,
        "focus_subjects": focus_subjects,
        "subjects": all_subjects,
        "insufficient_evidence_subjects": insufficient_subjects,
        "topic_level_data_available": False,
    }


def recommend_study_resources(subject, focus_subjects):
    if focus_subjects:
        focus_names = ", ".join(item["name"] for item in focus_subjects)
    else:
        focus_names = subject.name

    recommendations = [
        f"- {name}: {description} {url}" for name, url, description in RESOURCE_CATALOG
    ]
    return (
        f"Suggested resource catalogs for {focus_names}:\n"
        + "\n".join(recommendations)
        + "\nThese are general external catalogs, not course-specific or "
        "topic-verified recommendations. Check that a resource matches your "
        "teacher's materials."
    )


AVAILABLE_TOOLS = {
    "performance_analysis",
    "study_plan",
    "resource_recommendations",
    "practice_questions",
    "topic_explanation",
}


def _create_agent_plan(
    student,
    subject,
    goal,
    difficulty,
    performance_analysis,
):
    context = _get_student_subject_context(student, subject)
    context["cross_subject_performance_analysis"] = performance_analysis

    system_prompt = (
        "You are the planning component of an educational learning agent. "
        "Analyse the supplied student context and learning goal. "
        "The application will always run cross-subject performance analysis, "
        "create a goal-aware roadmap, and provide resource catalogs. "
        "Choose zero, one, or two additional useful tools from the permitted list. "
        "Return ONLY valid JSON with this structure: "
        '{"summary":"short analysis",'
        '"actions":[{"tool":"tool_name","topic":"topic",'
        '"difficulty":"beginner","question_count":5}]}. '
        "Permitted additional tools: practice_questions, topic_explanation. "
        "Provide a relevant topic for each additional tool. "
        "Use only the supplied student context. "
        "Do not invent grades, results or assessment deadlines. "
        "Do not request or propose changes to official academic records. "
        "Select no more than two additional actions."
    )

    user_prompt = (
        f"Subject: {subject.name}\n"
        f"Student difficulty preference: {difficulty}\n"
        f"Learning goal: {goal}\n\n"
        f"Student academic context:\n{json.dumps(context, indent=2)}\n\n"
        "Choose the most useful learning actions for this student. "
        "Return the required JSON only."
    )

    response = _generate_response(
        system_prompt,
        user_prompt,
        max_tokens=500,
    )

    try:
        plan = json.loads(response)
    except (TypeError, ValueError):
        raise AIServiceError(
            "The learning agent could not create a valid action plan. Please try again."
        ) from None

    if not isinstance(plan, dict):
        raise AIServiceError("The learning agent returned an invalid plan.")

    summary = plan.get("summary")
    actions = plan.get("actions")

    if not isinstance(summary, str) or not summary.strip():
        raise AIServiceError("The learning agent returned an invalid summary.")

    if not isinstance(actions, list) or len(actions) > MAX_AGENT_ACTIONS:
        raise AIServiceError(
            "The learning agent may select no more than two additional actions."
        )

    validated_actions = []

    for action in actions:
        if not isinstance(action, dict):
            raise AIServiceError("The learning agent selected an invalid action.")

        tool_name = action.get("tool")

        if (
            not isinstance(tool_name, str)
            or tool_name not in AGENT_SELECTABLE_TOOLS
            or tool_name not in AVAILABLE_TOOLS
        ):
            raise AIServiceError("The learning agent selected an unavailable tool.")

        topic = action.get("topic", "")

        if not isinstance(topic, str):
            raise AIServiceError("The learning agent supplied an invalid topic.")

        topic = topic.strip()

        if not 1 <= len(topic) <= 120:
            raise AIServiceError("The learning agent must provide a valid topic.")

        action_difficulty = action.get("difficulty", difficulty)

        if not isinstance(action_difficulty, str) or action_difficulty not in {
            "beginner",
            "intermediate",
            "advanced",
        }:
            raise AIServiceError("The learning agent selected an invalid difficulty.")

        validated_action = {
            "tool": tool_name,
            "topic": topic,
            "difficulty": action_difficulty,
        }

        if tool_name == "practice_questions":
            question_count = action.get("question_count", 5)

            if type(question_count) is not int or question_count not in range(3, 11):
                raise AIServiceError(
                    "The learning agent selected an invalid question count."
                )

            validated_action["question_count"] = question_count

        validated_actions.append(validated_action)

    return {
        "summary": summary.strip()[:1000],
        "actions": validated_actions,
    }


def _tool_result(tool, result, topic="", failed=False):
    return {
        "tool": tool,
        "topic": topic,
        "result": result,
        "status": "unavailable" if failed else "completed",
    }


def run_learning_agent(
    student,
    subject,
    goal,
    difficulty="beginner",
    consent_to_share_academic_data=False,
):
    _check_student_enrollment(student, subject)

    if not isinstance(goal, str):
        raise AIServiceError("Enter a valid learning goal.")

    goal = goal.strip()

    if not 1 <= len(goal) <= 500:
        raise AIServiceError("Your learning goal must contain 1 to 500 characters.")

    if not isinstance(difficulty, str) or difficulty not in {
        "beginner",
        "intermediate",
        "advanced",
    }:
        raise AIServiceError("Select a valid difficulty level.")

    if consent_to_share_academic_data is not True:
        raise AIServiceError(ACADEMIC_DATA_CONSENT_ERROR)

    performance_analysis = analyze_student_performance(student)
    workflow_errors = []

    try:
        plan = _create_agent_plan(
            student,
            subject,
            goal,
            difficulty,
            performance_analysis,
        )
    except AIServiceError as error:
        plan = {
            "summary": (
                "Academic analysis is complete. Optional learning actions "
                "could not be selected for this request."
            ),
            "actions": [],
        }
        workflow_errors.append(f"Optional tool selection unavailable: {error}")

    results = [
        _tool_result(
            "performance_analysis",
            performance_analysis["summary"],
        )
    ]

    try:
        study_plan = generate_study_plan(
            student,
            subject,
            goal=goal,
            learning_context=performance_analysis,
            consent_to_share_academic_data=True,
        )
        results.append(_tool_result("study_plan", study_plan))
    except AIServiceError as error:
        results.append(
            _tool_result(
                "study_plan",
                f"This step could not be completed: {error}",
                failed=True,
            )
        )
        workflow_errors.append("The personalized roadmap could not be generated.")

    resources = recommend_study_resources(
        subject,
        performance_analysis["focus_subjects"],
    )
    results.append(_tool_result("resource_recommendations", resources))

    for action in plan["actions"]:
        tool_name = action["tool"]

        try:
            if tool_name == "practice_questions":
                result = generate_practice_questions(
                    student,
                    subject,
                    action["topic"],
                    action["difficulty"],
                    action["question_count"],
                )
            else:
                result = generate_topic_explanation(
                    student,
                    subject,
                    action["topic"],
                    action["difficulty"],
                )
            results.append(
                _tool_result(
                    tool_name,
                    result,
                    topic=action["topic"],
                )
            )
        except AIServiceError as error:
            results.append(
                _tool_result(
                    tool_name,
                    f"This step could not be completed: {error}",
                    topic=action["topic"],
                    failed=True,
                )
            )
            workflow_errors.append(f"The {tool_name.replace('_', ' ')} tool failed.")

    summary = plan["summary"]
    if workflow_errors:
        summary += (
            " Some steps could not be completed; see their status below. "
            "Completed analysis and resource suggestions are still available."
        )

    return {
        "summary": summary,
        "actions": results,
        "partial": bool(workflow_errors),
    }
