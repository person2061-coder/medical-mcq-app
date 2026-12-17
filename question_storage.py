import json
from pathlib import Path
project_folder=Path(__file__).resolve().parent
question_file= project_folder / "question.json"
def validate_question(questions):
    if not isinstance(questions, dict):
        raise ValueError("Each question must be a dictionary.")

    required_fields = [
        "topic",
        "question",
        "options",
        "correct_answer",
        "explanation"
    ]

    for field in required_fields:
        if field not in questions:
            raise ValueError(f"Question is missing: {field}")

    if not isinstance(questions["topic"], str):
        raise ValueError("The topic must be a string.")

    if not questions["topic"].strip():
        raise ValueError("The topic cannot be empty.")

    if not isinstance(questions["question"], str):
        raise ValueError("The question must be a string.")

    if not questions["question"].strip():
        raise ValueError("The question cannot be empty.")

    if not isinstance(questions["options"], list):
        raise ValueError("The options must be a list.")
    
    if len(questions["options"]) != 4:
        raise ValueError("Each question must have exactly four options.")

    if not all(isinstance(option, str) for option in questions["options"]):
        raise ValueError("Every option must be a string.")

    if not all(option.strip() for option in questions["options"]):
        raise ValueError("Options cannot be empty.")

    if len(set(questions["options"])) != 4:
        raise ValueError("Options must be unique.")

    if not isinstance(questions["correct_answer"], str):
        raise ValueError("The correct answer must be a string.")

    if not questions["correct_answer"].strip():
        raise ValueError("The correct answer cannot be empty.")

    if questions["correct_answer"] not in questions["options"]:
        raise ValueError("The correct answer must be one of the options.")

    if not isinstance(questions["explanation"], str):
        raise ValueError("The explanation must be a string.")

    if not questions["explanation"].strip():
        raise ValueError("The explanation cannot be empty.")
def load_question():
    if not question_file.exists():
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

    for questions in question:
        validate_question(questions)
        
    return question

def save_question(question):
    temporary_file=question_file.with_suffix(".tmp")
    with open(temporary_file,"w",encoding="utf-8")as file:
        json.dump(question,file,indent=4)
    temporary_file.replace(question_file)