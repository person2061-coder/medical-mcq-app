import json
import os
from pathlib import Path
project_folder=Path(__file__).resolve().parent
question_file= project_folder / "question.json"
def load_question():
    if not os.path.exists("question.json"):
        return []
    try:
        with open(question_file,"r") as file:
            question=json.load(file)
            
    except json.JSONDecodeError as error:
        raise ValueError(
            "questions.json contains invalid JSON. "
            "Please check the file."
        ) from error
    if not isinstance(question, list):
        raise ValueError("Question data must be a list.")
    required_fields=[
        "topic",
        "question",
        "options",
        "correct_answer",
        "explanation"
    ]
    for questions in question:
        if not isinstance(questions,dict):
            raise ValueError("the question must be dictionary")
        if not isinstance(questions["topic"],str):
            raise ValueError("the topic must be string")
        if not isinstance(questions["question"],str):
            raise ValueError("the question must be string")
        if not isinstance(questions["options"],list):
            raise ValueError("the options must be list types")
        if not isinstance(questions["correct_answer"],str):
            raise ValueError("the correct answer must be string")
        if not isinstance(questions["explanation"],str):
            raise ValueError("the explanation must be string")
        for field in required_fields:
            if field not in questions:
                raise ValueError(f"question is missing:{required_fields}")
    return question

def save_question(question):
    temporary_file=question_file.with_suffix(".tmp")
    with open(temporary_file,"w",encoding="utf-8")as file:
        json.dump(question,file,indent=4)
    temporary_file.replace(question_file)