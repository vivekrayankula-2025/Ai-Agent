import os
import json
from pathlib import Path

from groq import Groq
from dotenv import load_dotenv




BASE_DIR = Path(__file__).resolve().parent.parent

ENV_FILE = BASE_DIR / ".env"

load_dotenv(ENV_FILE)




api_key = os.getenv("GROQ_API_KEY")


if not api_key:

    raise RuntimeError(
        f"GROQ_API_KEY is missing.\n"
        f"Create this file:\n{ENV_FILE}\n\n"
        f"And put this inside:\n"
        f"GROQ_API_KEY=YOUR_API_KEY"
    )




client = Groq(
    api_key=api_key
)




def generate_mock_test(topic):

    prompt = f"""
Create exactly 10 multiple-choice questions about {topic}.

Return ONLY valid JSON.

Use exactly this format:

{{
    "mcqs": [
        {{
            "question": "Question text",
            "options": [
                "Option A",
                "Option B",
                "Option C",
                "Option D"
            ],
            "answer": "Option A"
        }}
    ]
}}

Rules:

1. Generate exactly 10 questions.
2. Each question must have exactly 4 options.
3. The options must be different.
4. There must be exactly one correct answer.
5. The "answer" value MUST exactly match one of the options.
6. No explanations.
7. No markdown.
8. Return JSON only.
"""



    response = client.chat.completions.create(

        model="llama-3.1-8b-instant",

        messages=[
            {
                "role": "user",
                "content": prompt
            }
        ],

        temperature=0.7
    )




    content = response.choices[0].message.content.strip()


    print("\nAI RESPONSE:")
    print(content)




    try:

        test = json.loads(content)

    except json.JSONDecodeError:

        print("\nAI returned invalid JSON:")
        print(content)

        return {
            "mcqs": []
        }


  

    if "mcqs" not in test:

        return {
            "mcqs": []
        }


    if not isinstance(test["mcqs"], list):

        return {
            "mcqs": []
        }


    # Keep maximum 10 questions
    test["mcqs"] = test["mcqs"][:10]



    valid_questions = []


    for question in test["mcqs"]:

        if not isinstance(question, dict):
            continue


        question_text = question.get(
            "question"
        )

        options = question.get(
            "options"
        )

        answer = question.get(
            "answer"
        )


        if not question_text:
            continue


        if not isinstance(options, list):
            continue


        if len(options) != 4:
            continue


        if answer not in options:
            continue


        valid_questions.append({
            "question": question_text,
            "options": options,
            "answer": answer
        })


   

    return {
        "mcqs": valid_questions
    }