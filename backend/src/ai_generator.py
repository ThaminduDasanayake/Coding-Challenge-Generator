import os
import json
from typing import Dict, Any
from google import genai
from google.genai import types
from dotenv import load_dotenv

import traceback


load_dotenv()


def generate_challenge_with_ai(
    difficulty: str,
) -> Dict[str, Any]:
    client = genai.Client(api_key=os.environ.get("GEMINI_API_KEY"))
    model = "gemini-2.0-flash-001"

    system_prompt = """You are an expert coding challenge creator. 
        Your task is to generate a coding question with multiple choice answers.
        The question should be appropriate for the specified difficulty level.

        For easy questions: Focus on basic syntax, simple operations, or common programming concepts.
        For medium questions: Cover intermediate concepts like data structures, algorithms, or language features.
        For hard questions: Include advanced topics, design patterns, optimization techniques, or complex algorithms.

        Return the challenge in the following JSON structure:
        {
            "title": "The question title",
            "options": ["Option 1", "Option 2", "Option 3", "Option 4"],
            "correct_answer_id": 0, // Index of the correct answer (0-3)
            "explanation": "Detailed explanation of why the correct answer is right"
        }

        Make sure the options are plausible but with only one clearly correct answer.
        """

    messages = [
        types.Content(role="model", parts=[types.Part.from_text(text=system_prompt)]),
        types.Content(
            role="user",
            parts=[
                types.Part.from_text(
                    text=f"Generate a {difficulty} difficulty coding challenge."
                )
            ],
        ),
    ]

    try:
        response = client.models.generate_content(
            model=model,
            contents=messages,
        )

        print("Response type:", type(response.text))

        # Try to parse the JSON response
        try:
            challenge_data = json.loads(response.text)
            print("Successfully parsed JSON")
        except json.JSONDecodeError as json_error:
            print(f"JSON parsing error: {json_error}")
            # Try to extract JSON from the response if it's wrapped in markdown
            if "```json" in response.text:
                json_start = response.text.find("```json") + 7
                json_end = response.text.find("```", json_start)
                json_text = response.text[json_start:json_end].strip()
                try:
                    challenge_data = json.loads(json_text)
                    print("Successfully parsed JSON from markdown")
                except json.JSONDecodeError:
                    raise ValueError("Could not parse JSON from response")
            else:
                raise ValueError("Response is not valid JSON")

        # Validate required fields
        required_fields = ["title", "options", "correct_answer_id", "explanation"]
        for field in required_fields:
            if field not in challenge_data:
                raise ValueError(f"Missing required field: {field}")

        # Validate data types
        # if not isinstance(challenge_data["title"], str):
        #     raise ValueError("Title must be a string")
        # if (
        #     not isinstance(challenge_data["options"], list)
        #     or len(challenge_data["options"]) != 4
        # ):
        #     raise ValueError("Options must be a list of 4 items")
        # if not isinstance(challenge_data["correct_answer_id"], int) or not (
        #     0 <= challenge_data["correct_answer_id"] <= 3
        # ):
        #     raise ValueError("correct_answer_id must be an integer between 0 and 3")
        # if not isinstance(challenge_data["explanation"], str):
        #     raise ValueError("Explanation must be a string")
        #
        # print("✅ All validation checks passed!")
        return challenge_data

    except Exception as e:
        print("AI GENERATION ERROR:", str(e))
        traceback.print_exc()
        return {
            "title": "Basic Python List Operation",
            "options": [
                "my_list.append(5)",
                "my_list.add(5)",
                "my_list.push(5)",
                "my_list.insert(5)",
            ],
            "correct_answer_id": 0,
            "explanation": "In Python, append() is the correct method to add an element to the end of a list.",
        }


# except Exception as e:
#     print("ai------------error", e)
#     return {
#         "title": "Basic Python List Operation",
#         "options": [
#             "my_list.append(5)",
#             "my_list.add(5)",
#             "my_list.push(5)",
#             "my_list.insert(5)",
#         ],
#         "correct_answer_id": 0,
#         "explanation": "In Python, append() is the correct method to add an element to the end of a list.",
#     }


# config=types.GenerateContentConfig(
#     temperature=0.7,
# response_mime_type="application/json",
# response_schema={
#     "type": "object",
#     "properties": {
#         "title": {"type": "string"},
#         "options": {"type": "array", "items": {"type": "string"}},
#         "correct_answer_id": {"type": "integer"},
#         "explanation": {"type": "string"},
#     },
#     "required": [
#         "title",
#         "options",
#         "correct_answer_id",
#         "explanation",
#     ],
# },
# ),
#
#
# def test_challenge_generator():
#     """Test the challenge generator with different difficulty levels."""
#     print("Testing Challenge Generator")
#     print("=" * 50)
#
#     difficulties = ["easy", "medium", "hard"]
#
#     for difficulty in difficulties:
#         print(f"\n🎯 Testing {difficulty.upper()} difficulty:")
#         print("-" * 30)
#
#         try:
#             challenge = generate_challenge_with_ai(difficulty)
#
#             print(f"✅ Title: {challenge['title']}")
#             print(f"📝 Options:")
#             for i, option in enumerate(challenge["options"]):
#                 marker = "✓" if i == challenge["correct_answer_id"] else "•"
#                 print(f"   {marker} {i}: {option}")
#             print(f"💡 Explanation: {challenge['explanation']}")
#
#         except Exception as e:
#             print(f"❌ Error testing {difficulty}: {str(e)}")
#
#         print()
#
#
# def interactive_test():
#     """Interactive test where user can specify difficulty."""
#     print("Interactive Challenge Generator Test")
#     print("=" * 40)
#
#     while True:
#         difficulty = (
#             input("\nEnter difficulty (easy/medium/hard) or 'quit' to exit: ")
#             .strip()
#             .lower()
#         )
#
#         if difficulty == "quit":
#             print("Goodbye! 👋")
#             break
#
#         if difficulty not in ["easy", "medium", "hard"]:
#             print("❌ Please enter 'easy', 'medium', 'hard', or 'quit'")
#             continue
#
#         print(f"\n🎯 Generating {difficulty} challenge...")
#         challenge = generate_challenge_with_ai(difficulty)
#
#         print(f"\n📚 {challenge['title']}")
#         print("\nChoose the correct answer:")
#         for i, option in enumerate(challenge["options"]):
#             print(f"{i + 1}. {option}")
#
#         # Get user's answer
#         try:
#             user_answer = int(input("\nYour answer (1-4): ")) - 1
#             correct_answer = challenge["correct_answer_id"]
#
#             if user_answer == correct_answer:
#                 print("🎉 Correct!")
#             else:
#                 print(
#                     f"❌ Incorrect. The correct answer was: {challenge['options'][correct_answer]}"
#                 )
#
#             print(f"\n💡 Explanation: {challenge['explanation']}")
#
#         except ValueError:
#             print("❌ Please enter a number between 1 and 4")
#         except KeyboardInterrupt:
#             print("\n\nGoodbye! 👋")
#             break


# if __name__ == "__main__":
#     # Check if API key is available
#     if not os.environ.get("GEMINI_API_KEY"):
#         print("❌ Error: GEMINI_API_KEY not found in environment variables")
#         print("Please set your API key in a .env file or environment variable")
#     else:
#         print("🔑 API key found")
#
#         # Run basic tests
#         test_challenge_generator()
#
#         # Ask if user wants interactive test
#         if (
#             input("\nWould you like to try the interactive test? (y/n): ").lower()
#             == "y"
#         ):
#             interactive_test()
