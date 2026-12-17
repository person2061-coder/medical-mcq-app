from google import genai
from google.genai import types
from dotenv import load_dotenv
import os
import json
import random
from question_storage import load_question , save_question , validate_question
from google.genai.errors import APIError
load_dotenv()
schema = {
        "type": "OBJECT",
        "properties": {
            "questions": {"type": "ARRAY",
                          "items":{"type":"OBJECT",
                                   "properties":{
                                       "topic":{"type":"STRING"},
                                       "question":{"type":"STRING"},
                                       "options": {"type": "ARRAY",
                                          "items":{"type":"STRING"}},
                                       "correct_answer": {"type": "STRING"},
                                     "explanation":{"type":"STRING"}
        },"required": ["topic","question", "options", "correct_answer","explanation"]
                          }
            }
        },"required":["questions"]
    }
def client():
    gemini_client=genai.Client(
        api_key=os.getenv("GEMINI_API_KEY"),
        http_options={"timeout":120000}
    )
    return gemini_client
    
def response(gemini_client,topic,difficulty,number):
    try:
        gemini_response = gemini_client.models.generate_content(
            model="gemini-3.6-flash",
            contents=f"""
                Generate {number} multiple-choice questions on {topic}
                at {difficulty} difficulty.

                For every question:
                - Set the topic field to exactly "{topic}".
                - Provide exactly 4 options.
                - Provide one correct answer.
                - Provide an explanation.
                """,
            config=types.GenerateContentConfig(
                response_mime_type="application/json",
                response_schema=schema
            )
        )
        return gemini_response
    except APIError as error:
        print(f"gemini api error:{error}")
        return None
def generate_question():
    gemini_client=client()
    topic=input("enter the topic:").strip()
    while not topic:
        print("please enter the topic")
        topic=input("enter the topic:").strip()
    difficulty=input("enter the level of difficulty easy/medium/hard:").strip().lower()
    while difficulty not in ["easy","medium","hard"]:
        print("invalid difficulty please try again")
        difficulty=input("enter the level of difficulty easy/medium/hard:").strip().lower()
    while True:
        try:
            number=int(input("enter the number of question to generate:"))
            if number > 0:
                break
            else:
                print("enter number greater than 0 ")
        except ValueError:
            print("enter the whole number greater than 0")
    gemini_response=response(gemini_client,topic,difficulty,number)
    if gemini_response is None:
        print("unable to generate the questions please try again")
        return[]
    try:
        new_question = json.loads(gemini_response.text)["questions"]
    except (json.JSONDecodeError, TypeError, KeyError) as error:
        print(f"Invalid response received from Gemini: {error}")
        return []
    if not isinstance(new_question,list):
        print("invalid response the question must be list")
        return[]
    try:
        for question in new_question:
            validate_question(question)
    except ValueError as error:
        print(f"the generated question failed validation:{error}")
        return []
    if len(new_question) != number :
        print(
            f"expected {number} question but contain {len(new_question)}"
        )
        return []
    
    result=load_question()
    saved_count=0
    for new in new_question:
        if new not in result:
            result.append(new)
            saved_count +=1
    if saved_count > 0:
        save_question(result)
        print(f"{saved_count} questions saved successfully.")
    else:
        print("All generated questions already exist in the question bank.")
    return new_question
def run_quiz(result):
    print("\n" + result["question"])
    for index,option in enumerate(result["options"],start=1):
        print(f"{index}.{option}")
    while True:
        user_answer= input("enter the correct options 1-4:").strip()
        if user_answer in ["1","2","3","4"]:
            break
        print("enter the valid option")

    if user_answer==str(result["options"].index(result["correct_answer"])+1):
        print("you are right")
        score = 1 
    else:
        print("you are wrong")
        print("\n correct:",result["correct_answer"])
        score = 0
    print("explaination:",result["explanation"])
    return score
def conduct_quiz(questions):
    score=0
    wrong_question=[]
    if not questions:
        print("no questions available for this quiz")
        return
    for question in questions:
        result= run_quiz(question)
        score += result
        if result == 0:
            wrong_question.append(question) 
    total = len(questions)
    incorrect = total-score
    percentage = (score / total )*100
    print ("------quiz result------")
    print(f"toal question:{total}")
    print(f"correct:{score}")
    print(f"incorrect:{incorrect}")
    print(f"perceentage:{percentage:.2f}%")
    if wrong_question:
        choice = input("would you like to review wrong questiion,yes/no?").strip().lower()
        if choice == "yes":
            print("--mistaken questions explained--")
            for question in wrong_question:
                print("\n question:", question["question"])
                print("correct answer:", question["correct_answer"])
                print("explanation:",question["explanation"])
def practice_saved_question():
    questions = load_question()
    if not questions:
        print("no questions available")
        return
    topics = sorted(set(question["topic"] for question in questions))
    print("\n available topics:")
    for index , topic in enumerate(topics , start = 1):
        count=sum( 1 for question in questions if question["topic"] == topic)
        print(f"{index}.{topic}({count}questions)")
    while True:
        try:
            choice=int(input("choose the topic:"))
            if 1 <= choice <= len(topics):
                break 
            print("please enter the available topic in number")
        except ValueError:
            print("enter the available number only")
    selected_topic = topics[choice-1]
    selected_questions=[
        question for question in questions
        if question["topic"] == selected_topic
    ]
    random.shuffle(selected_questions)
    print(f"\n starting practice :{selected_topic}:{len(selected_questions)} available")
    while True:
        try:
            number=int(input("enter the number of question you want to practice: enter 0 for all"))
            if 0 <= number <= len(selected_questions):
                break
            print(f"enter the number between 0 and {len(selected_questions)}")
        except ValueError:
            print("enter the valid number")
    if number == 0:
        practice_question = selected_questions
    else:
        practice_question =selected_questions[:number]
    print(f"starting practice with {len(practice_question)} question")
    conduct_quiz(practice_question)
    
def main_menu():
    while True:
        print("\n welcome to medical mcq app")
        print("1.generate new question")
        print("2.practice the saved question")
        print("3.Exit")
        try:
            choice=int(input("enter the number of your choice"))
        except ValueError:
            print("please enter the valid number")
            continue
        if choice == 1:
            questions=generate_question()
            if questions:
                conduct_quiz(questions)
        elif choice == 2:
            practice_saved_question()
        elif choice == 3:
            print("thanks for using the medical quiz app ")
            break
        else:
            print("enter the valid number")

if __name__ == "__main__":
    main_menu()

