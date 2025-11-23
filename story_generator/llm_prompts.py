def get_categorization_prompt(user_request: str) -> str:
    """Agent 1: Categorizes the request (low temperature for consistency)."""
    return f"""
    Analyze the user's request and categorize it into one of the following genres:
    1. Adventure (involves a journey, exploration, or quest)
    2. Fantasy (involves magic, mythical creatures, or impossible settings)
    3. Everyday Life/Lesson (focuss on school, friends, family, or learning a simple skill/value)

    User Request: "{user_request}"

    Respond ONLY with the single category name (e.g., 'Adventure').
    """


def get_storyteller_prompt(user_request: str, category: str, personalization_context: str) -> str:
    """Agent 2: Generates the initial story draft, incorporating personalization."""

    return f"""
    You are a professional children's book author. Your task is to write a complete story.

    To 'tell a story' for this age group (5-10) means:
    1.  **Character:** Introduce a main character.
    2.  **Conflict/Problem:** Give the character a clear, simple problem to solve.
    3.  **Action/Climax:** Show the character solving the problem, following a **simple story arc**.
    4.  **Resolution:** The problem is solved, and the character learns a gentle, positive lesson.

    **Target Age & Tone:** 5 to 10 years old. The tone must be warm, calming, and appropriate for bedtime.
    **Category:** {category}. {personalization_context}

    The user's request is: "{user_request}"

    Generate the story now.
    """


def get_judge_prompt(user_request: str, generated_story: str, category: str) -> str:
    """Agent 3: Critiques the story for quality and age-appropriateness (low temperature)."""
    return f"""
    You are an expert LLM Judge specializing in children's literature for the 5-10 age range.
    Your task is to review the generated story against these criteria:
    1.  **Story Arc Efficacy:** Does it have a clear problem and a satisfying, gentle resolution?
    2.  **Age Appropriateness:** Is the vocabulary clear and the tone calming for bedtime?
    3.  **Thematic Fit:** Does the story fit its categorized genre ({category})?

    **User Request:** "{user_request}"
    **Story to Review:**
    ---
    {generated_story}
    ---

    **Your Output Format:**
    First, provide a one-sentence strength summary.
    Second, provide **two specific, constructive bullet points** detailing mandatory improvements for the revision.
    """


def get_revision_prompt(original_story: str, judge_feedback: str, user_request: str) -> str:
    """Agent 2: Revises the story based on the Judge's feedback (medium temperature)."""
    return f"""
    You are a professional children's book author. Revise the following story based *only* on the judge's specific feedback to create the final, high-quality bedtime story for a child aged 5-10.

    **Original User Request:** "{user_request}"

    **LLM Judge's Feedback for Improvement (Mandatory Changes):**
    ---
    {judge_feedback}
    ---

    Please generate the **final, revised story** now. Do not include any introductory or concluding remarks.
    """