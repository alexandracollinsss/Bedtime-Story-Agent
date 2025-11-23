"""
What I Could Have Built With Two More Hours
If I'd had two extra hours, I would've focused on three key improvements.

First, I'd add multi-round refinement. Instead of just one revision pass, the system would automatically regenerate stories that don't meet quality standards, like when the judge flags unclear lessons, inappropriate content, or structural issues. It will keep on iterating until the story actually works. I'd set a minimum quality bar (the judge has to give at least a "satisfactory" rating) and track how many attempts each story type typically needs.

Second, I'd customize the prompts for each story category. Right now I use the same settings for all three genres, but that doesn't make sense. Everyday life stories need lower temperature and explicit moral guidance to keep the lessons clear. Fantasy stories should run hotter with fewer guardrails to let creativity breathe. Adventure stories need something in between, with emphasis on pacing and building tension.

Third, I'd build in real error handling. My current version has basic safeguards, but it falls apart on edge cases (for example when the API times out). If it times out during the judge's evaluation, you lose both the story and the feedback. I'd add retry logic with exponential backoff so these temporary failures don't kill the entire process. I'd also add validation that rejects overly vague inputs and a clarification prompt like "Your request is a bit unclear. Can you add a character, setting, or problem you'd like to see?"

These three changes (quality loops, category specific tuning, and error handling) would improve the agent for real world use.
"""
import openai
from dotenv import load_dotenv

# Import functions from our custom modules
from story_generator.memory import load_preferences, update_preferences, get_personalization_context
from story_generator import llm_prompts

load_dotenv()

try:
    client = openai.OpenAI()
except Exception as e:
    print(f"Error initializing OpenAI client: {e}")
    print(" Make sure OPENAI_API_KEY is set correctly in a .env file.")
    exit()

MODEL_NAME = "gpt-3.5-turbo"


def call_model(prompt: str, max_tokens=1000, temperature=0.7) -> str:
    """Calls the OpenAI Chat Completions API."""
    try:
        resp = client.chat.completions.create(
            model=MODEL_NAME,
            messages=[{"role": "user", "content": prompt}],
            max_tokens=max_tokens,
            temperature=temperature,
        )
        return resp.choices[0].message.content
    except Exception as e:
        return f"An API error occurred: {e}"


def main():
    # Load preferences and display current history
    prefs = load_preferences()
    print("-----------------------------------------------------")
    print(f"📚 Personalized Bedtime Story Generator 🌙")
    print(f"Stories heard so far: {prefs['story_count']}.")
    print("-----------------------------------------------------")

    user_input = input("😴 Time to dream! Tell me what story you want to hear tonight. ")

    # Stage 1: Categorization
    print("\n--- Stage 1: Categorizing Request ---")
    category_response = call_model(llm_prompts.get_categorization_prompt(user_input), max_tokens=10, temperature=0.1)
    category = category_response.strip()

    if "Error" in category:
        print(category)
        return

    print(f"**Request Categorized As:** {category}")

    # Stage 2: Initial Story Generation
    print("\n--- Stage 2: Drafting the Story ---")
    personalization_context = get_personalization_context(prefs)
    story_prompt = llm_prompts.get_storyteller_prompt(user_input, category, personalization_context)

    initial_story = call_model(story_prompt, max_tokens=1000, temperature=0.7)

    if "Error" in initial_story:
        print(initial_story)
        return

    # Stage 3: Judge Review
    print("\n--- Stage 3: LLM Judge Review ---")
    judge_feedback = call_model(llm_prompts.get_judge_prompt(user_input, initial_story, category), max_tokens=500,
                                temperature=0.1)

    if "Error" in judge_feedback:
        print(judge_feedback)
        return

    print("\n**Judge's Feedback:**")
    print(judge_feedback)

    # Stage 4: Final Revision
    print("\n--- Stage 4: Final Story Revision ---")
    final_story = call_model(llm_prompts.get_revision_prompt(initial_story, judge_feedback, user_input),
                             max_tokens=1000, temperature=0.5)

    if "Error" in final_story:
        print(final_story)
        return

    # Final Output
    print("\n--- 🌙 The Final Bedtime Story! ---")
    print("---------------------------------")
    print(final_story)
    print("---------------------------------")

    # Update and Save Preferences
    updated_prefs = update_preferences(category, prefs)
    print(f"Preferences updated. Total stories heard now: {updated_prefs['story_count']}.")

    # Stage 5: User Feedback Loop
    feedback = input(
        "\nDo you have any feedback or want to request a minor change to the final story? (Type 'No' to finish): ")
    if feedback.lower() != 'no':
        print("\n--- Stage 5: User-Requested Change ---")
        user_revision_prompt = f"The final story is:\n---\n{final_story}\n---\nThe user wants this change: '{feedback}'. Please revise the story based on this one change and generate the new final version."
        final_story_with_feedback = call_model(user_revision_prompt, max_tokens=1000, temperature=0.5)

        print("\n--- Story with User Change ---")
        print("---------------------------------")
        print(final_story_with_feedback)
        print("---------------------------------")


if __name__ == "__main__":
    main()