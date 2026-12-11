from google import genai
from google.genai import types
from dotenv import load_dotenv
import os
import json
from question_storage import load_question , save_question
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
    new_question = json.loads(gemini_response.text)["questions"]
    result=load_question()
    saved_count=0
    for new in new_question:
        if new not in result:
            result.append(new)
            saved_count +=1
    if saved_count > 0:
        save_question(result)
        print(f"{saved_count}question saved")
    else:
        print("this question already exists")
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
    for question in questions:
        score += run_quiz(question)
    print (f"you score is:{score}/{len(questions)}")
def practice_saved_question():
    questions = load_question()
    if not questions:
        print("no questions available")
        return
    conduct_quiz(questions)
def main_menu():
    while True:
        print("\n welcome to medical mcq app")
        print("1.generate new question")
        print("2.practice the saved question")
        print("3.Exit")
        choice=int(input("enter the number of your choice"))
        if choice == 1:
            questions=generate_question()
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

