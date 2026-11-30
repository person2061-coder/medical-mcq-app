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
            "question": {"type": "STRING"},
            "options": {"type": "ARRAY",
                    "items":{"type":"STRING"}},
            "correct_answer": {"type": "STRING"},
            "explanation":{"type":"STRING"}
        },
        "required": ["question", "options", "correct_answer","explanation"]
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
        contents="make a question on the human heart",
        config=types.GenerateContentConfig(
            response_mime_type="application/json",
            response_schema=schema
        )
    )
    return gemini_response
gemini_client=client()
gemini_response=response(gemini_client)
new_question = json.loads(gemini_response.text)
result=load_question()
if new_question not in result:
    result.append(new_question)
    save_question(result)
    print("question saved")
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