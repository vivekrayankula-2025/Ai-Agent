from flask import Flask, render_template, request, session, jsonify

from utils.quiz_generator import generate_quiz
from utils.planner import create_study_plan
from utils.pdf_reader import extract_text
from utils.summarizer import summarize_text
from utils.mocktest import generate_mock_test


app = Flask(__name__)

# Flask session key
app.secret_key = "study_ai_secret_key"




@app.route("/")
def home():
    return render_template("index.html")




@app.route("/quiz", methods=["GET", "POST"])
def quiz():

    result = ""

    if request.method == "POST":

        topic = request.form.get("topic", "").strip()

        if topic:
            result = generate_quiz(topic)

    return render_template(
        "quiz.html",
        result=result
    )



@app.route("/planner", methods=["GET", "POST"])
def planner():

    result = ""

    if request.method == "POST":

        subjects = request.form.get("subjects", "").strip()
        days = request.form.get("days", "").strip()

        if subjects and days:

            result = create_study_plan(
                subjects,
                days
            )

    return render_template(
        "planner.html",
        result=result
    )



@app.route("/summary", methods=["GET", "POST"])
def summary():

    result = ""

    if request.method == "POST":

        pdf_file = request.files.get("pdf")

        if pdf_file:

            text = extract_text(pdf_file)

            result = summarize_text(text)

    return render_template(
        "summary.html",
        result=result
    )




@app.route("/mock-test", methods=["GET", "POST"])
def mock_test():


    if request.method == "GET":

        return render_template(
            "mock-test.html",
            test=None,
            score=None,
            results=None,
            topic="",
            error=None
        )




    action = request.form.get("action")


    if action == "generate":

        topic = request.form.get(
            "topic",
            ""
        ).strip()


        # No topic
        if not topic:

            return render_template(
                "mock-test.html",
                test=None,
                score=None,
                results=None,
                topic="",
                error="Please enter a topic."
            )


        try:

            # Generate test using Groq
            test = generate_mock_test(topic)

        except Exception as e:

            print("Mock test generation error:", e)

            return render_template(
                "mock-test.html",
                test=None,
                score=None,
                results=None,
                topic=topic,
                error=f"Could not generate test: {e}"
            )


        # Check AI response
        if not test or not test.get("mcqs"):

            return render_template(
                "mock-test.html",
                test=None,
                score=None,
                results=None,
                topic=topic,
                error="AI could not generate the test. Please try again."
            )


        # Make sure there are questions
        questions = test["mcqs"]


        # Save test in session
        session["mock_test"] = test
        session["mock_topic"] = topic


        # Show questions
        return render_template(
            "mock-test.html",
            test=test,
            score=None,
            results=None,
            topic=topic,
            error=None
        )


    if action == "submit":

        # Get test from session
        test = session.get("mock_test")


        # Test doesn't exist
        if not test:

            return render_template(
                "mock-test.html",
                test=None,
                score=None,
                results=None,
                topic="",
                error="Your test has expired. Please generate a new test."
            )


        score = 0

        results = []


   

        for i, question in enumerate(test["mcqs"]):

            # User's selected answer
            user_answer = request.form.get(
                f"question_{i}"
            )


            # Correct answer from AI
            correct_answer = question.get(
                "answer",
                ""
            )


            # Compare
            is_correct = (
                user_answer == correct_answer
            )


            # Increase score
            if is_correct:
                score += 1


            # Store result
            results.append({
                "question": question.get(
                    "question",
                    ""
                ),

                "user_answer": user_answer,

                "correct_answer": correct_answer,

                "is_correct": is_correct
            })



        session["mock_score"] = score


  

        return render_template(
            "mock-test.html",
            test=test,
            score=score,
            results=results,
            topic=session.get(
                "mock_topic",
                ""
            ),
            error=None
        )


   

    return render_template(
        "mock-test.html",
        test=None,
        score=None,
        results=None,
        topic="",
        error=None
    )



@app.route("/violation", methods=["POST"])
def violation():

    if "violations" not in session:
        session["violations"] = 0

    session["violations"] += 1

    return jsonify({
        "violations": session["violations"],
        "terminated": session["violations"] >= 3
    })




if __name__ == "__main__":
    app.run(
        debug=True,
    )