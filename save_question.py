import json
from question_storage import load_question, save_question


new_question=[
    {
        "question": "Which chamber pumps blood into the aorta?",
        "options": [
            "Right atrium",
            "Right ventricle",
            "Left atrium",
            "Left ventricle"
        ],
        "correct_answer": "Left ventricle",
        "explanation": "The left ventricle pumps oxygenated blood into the aorta."
    },
    {
        "question": "Which vitamin deficiency causes scurvy?",
        "options": [
            "Vitamin A",
            "Vitamin B12",
            "Vitamin C",
            "Vitamin D"
        ],
        "correct_answer": "Vitamin C",
        "explanation": "Vitamin C is essential for collagen synthesis."
    }
]

question=load_question()
if new_question not in question:
    question.append(new_question)
    save_question(question)
    print("successfully saved")
else:
    print("its already in the list")



