import json

from academics.ai_services import (
    AIServiceError,
    _check_student_enrollment,
    _generate_response,
    _get_student_subject_context,
    generate_practice_questions,
    generate_study_plan,
    generate_topic_explanation,
)

MAX_AGENT_ACTIONS = 2

AVAILABLE_TOOLS = {
    "study_plan": generate_study_plan,
    "practice_questions": generate_practice_questions,
    "topic_explanation": generate_topic_explanation,
}


def _create_agent_plan(student, subject, goal, difficulty):
    context = _get_student_subject_context(student, subject)

    system_prompt = (
        "You are the planning component of an educational learning agent. "
        "Analyse the supplied student context and learning goal. "
        "Choose one or two useful tools from the permitted tool list. "
        "Return ONLY valid JSON with this structure: "
        '{"summary":"short analysis",'
        '"actions":[{"tool":"tool_name","topic":"topic",'
        '"difficulty":"beginner","question_count":5}]}. '
        "Permitted tools: study_plan, practice_questions, topic_explanation. "
        "For study_plan, topic is not required. "
        "For practice_questions and topic_explanation, provide a relevant topic. "
        "Use only the supplied student context. "
        "Do not invent grades, results or assessment deadlines. "
        "Do not request or propose changes to official academic records. "
        "Select no more than two actions."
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
            "The learning agent could not create a valid action plan. "
            "Please try again."
        ) from None

    if not isinstance(plan, dict):
        raise AIServiceError("The learning agent returned an invalid plan.")

    summary = plan.get("summary")
    actions = plan.get("actions")

    if not isinstance(summary, str) or not summary.strip():
        raise AIServiceError("The learning agent returned an invalid summary.")

    if (
        not isinstance(actions, list)
        or not actions
        or len(actions) > MAX_AGENT_ACTIONS
    ):
        raise AIServiceError(
            "The learning agent must select between one and two actions."
        )

    validated_actions = []

    for action in actions:
        if not isinstance(action, dict):
            raise AIServiceError("The learning agent selected an invalid action.")

        tool_name = action.get("tool")

        if not isinstance(tool_name, str) or tool_name not in AVAILABLE_TOOLS:
            raise AIServiceError(
                "The learning agent selected an unavailable tool."
            )

        topic = action.get("topic", "")

        if not isinstance(topic, str):
            raise AIServiceError("The learning agent supplied an invalid topic.")

        topic = topic.strip()

        if tool_name != "study_plan" and not 1 <= len(topic) <= 120:
            raise AIServiceError(
                "The learning agent must provide a valid topic."
            )

        action_difficulty = action.get("difficulty", difficulty)

        if (
            not isinstance(action_difficulty, str)
            or action_difficulty not in {"beginner", "intermediate", "advanced"}
        ):
            raise AIServiceError(
                "The learning agent selected an invalid difficulty."
            )

        validated_action = {
            "tool": tool_name,
            "topic": topic,
            "difficulty": action_difficulty,
        }

        if tool_name == "practice_questions":
            question_count = action.get("question_count", 5)

            if (
                type(question_count) is not int
                or question_count not in range(3, 11)
            ):
                raise AIServiceError(
                    "The learning agent selected an invalid question count."
                )

            validated_action["question_count"] = question_count

        validated_actions.append(validated_action)

    return {
        "summary": summary.strip()[:1000],
        "actions": validated_actions,
    }


def run_learning_agent(student, subject, goal, difficulty="beginner"):
    _check_student_enrollment(student, subject)

    if not isinstance(goal, str):
        raise AIServiceError("Enter a valid learning goal.")

    goal = goal.strip()

    if not 1 <= len(goal) <= 500:
        raise AIServiceError(
            "Your learning goal must contain 1 to 500 characters."
        )

    if (
        not isinstance(difficulty, str)
        or difficulty not in {"beginner", "intermediate", "advanced"}
    ):
        raise AIServiceError("Select a valid difficulty level.")

    plan = _create_agent_plan(student, subject, goal, difficulty)

    results = []

    for action in plan["actions"]:
        tool_name = action["tool"]

        if tool_name == "study_plan":
            result = generate_study_plan(student, subject)

        elif tool_name == "practice_questions":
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

        results.append({
            "tool": tool_name,
            "topic": action["topic"],
            "result": result,
        })

    return {
        "summary": plan["summary"],
        "actions": results,
    }
