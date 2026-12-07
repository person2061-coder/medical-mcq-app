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
                                       "question":{"type":"STRING"},
                                       "options": {"type": "ARRAY",
                                          "items":{"type":"STRING"}},
                                       "correct_answer": {"type": "STRING"},
                                     "explanation":{"type":"STRING"}
        },"required": ["question", "options", "correct_answer","explanation"
                       ]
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
    
def response(gemini_client):
    gemini_response = gemini_client.models.generate_content(
        model="gemini-3.6-flash",
        contents="Generate 5 multiple-choice questions on the human heart. Each question must have exactly 4 options, one correct answer, and an explanation.",
        config=types.GenerateContentConfig(
            response_mime_type="application/json",
            response_schema=schema
        )
    )
    return gemini_response
gemini_client=client()
gemini_response=response(gemini_client)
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

def run_quiz(result):
    print("\n" + result["question"])
    for index,option in enumerate(result["options"],start=1):
        print(f"{index}.{option}")
    user_answer= input("enter the correct options 1-4:")
    if user_answer==str(result["options"].index(result["correct_answer"])+1):
        print("you are right")
        return 1 
    else:
        print("you are wrong")
        print("\n correct:",result["correct_answer"])
        print("explaination:",result["explanation"])
        return 0
score=0
for question in result:
   score += run_quiz(question)
print (f"you score is:{score}/{len(result)}")