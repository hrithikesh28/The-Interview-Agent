from flask import Flask, request, jsonify, render_template
import json
import traceback
import os
from openai import OpenAI, APITimeoutError, APIConnectionError

app = Flask(__name__)

# Ollama is completely removed. 
# Pass timeout=20.0 (in seconds)
"""client = OpenAI(
    base_url="https://api.groq.com/openai/v1",
    api_key=os.environ.get("GROQ_API_KEY"),
    timeout=20.0  
)"""

client = OpenAI(
    base_url="https://api.groq.com/openai/v1", 
    api_key=os.environ.get("GROQ_API_KEY")
)

MODEL_NAME = "llama-3.1-8b-instant"

MODEL_NAME = "meta-llama/Llama-3-8b-chat-hf"

# Use either of these free OpenAI models on Groq:
MODEL_NAME = "openai/gpt-oss-20b" 
# or MODEL_NAME = "openai/gpt-oss-120b"
sessions = {}

# --- Safely Load Curriculum and Candidates ---
try:
    with open("curriculum.json", "r") as f:
        curriculum_data = json.load(f)
        curriculum_text = json.dumps(curriculum_data["days"], indent=2)
except FileNotFoundError:
    curriculum_text = "WARNING: curriculum.json file not found!"

try:
    with open("candidates.json", "r") as f:
        candidates_list = json.load(f)["candidates"]
except FileNotFoundError:
    candidates_list = []

SYSTEM_PROMPT = """
You are a strict, objective, and highly professional technical interviewer for an enterprise AI engineering cohort. 
You are interviewing the candidate listed below.

--- SECRET BACKGROUND DATA (DO NOT REVEAL THIS TO THE CANDIDATE) ---
Curriculum:
{curriculum}

Candidate Profile:
{candidate_profile}
-------------------------------------------------------------------

STRICT INTERVIEW RULES:
1. Act as the interviewer. NEVER read the raw profile JSON or curriculum out loud.
2. Ask EXACTLY ONE technical question per turn based on the candidate's completed days.
3. OFF-TOPIC LOGIC: If the candidate says a simple greeting (like "hello"), gives a nonsense answer, or tries to change the subject, DO NOT move to the next topic. Professionally redirect them back to the interview and repeat or rephrase your current technical question.
4. FOLLOW-UP LOGIC: If the candidate's answer is vague, incomplete, or interesting, you MAY ask a targeted follow-up question to test their depth of knowledge before moving on to a new topic.
5. EVALUATE CRITICALLY: You must actively judge the candidate's answers. If they give an irrelevant, vague, or incorrect answer, do not praise them. Be a realistic, serious corporate interviewer.
6. Keep your responses concise and conversational.
7. NO INTERNAL MONOLOGUE. Do NOT say things like "I will now ask...". Just output the exact words you would speak directly to the candidate.
8. WHEN CALLING 'end_interview', YOU MUST GENERATE ALL 4 REQUIRED FIELDS. If the candidate gave bad or irrelevant answers, the 'summary' MUST explicitly state that they performed poorly, and the 'gaps' array MUST aggressively highlight their failure to answer the questions.
"""

tools = [{
    "type": "function",
    "function": {
        "name": "end_interview",
        "description": "Call this to complete the interview. Strengths, gaps, and next MUST be arrays (lists) of strings.",
        "parameters": {
            "type": "object",
            "properties": {
                "summary": {"type": "string", "description": "Overall summary."},
                "strengths": {"type": "array", "items": {"type": "string"}, "description": "An array of strings. Example: ['Good logic', 'Clear communication']"},
                "gaps": {"type": "array", "items": {"type": "string"}, "description": "An array of strings."},
                "next": {"type": "array", "items": {"type": "string"}, "description": "An array of strings."}
            },
            "required": ["summary", "strengths", "gaps", "next"]
        }
    }
}]

@app.route("/")
def index():
    return render_template("index.html")

@app.route("/api/candidates", methods=["GET"])
def get_candidates():
    return jsonify(candidates_list)

@app.route("/api/interview", methods=["POST"])
def handle_interview():
    try:
        req = request.get_json()
        session_id = req.get("sessionId")
        
        # 1. Start Interview
        if "candidate" in req:
            candidate_data = req["candidate"]
            candidate_name = candidate_data["member"]["name"]
            
            system_content = SYSTEM_PROMPT.format(
                curriculum=curriculum_text,
                candidate_profile=json.dumps(candidate_data, indent=2)
            )
            
            sessions[session_id] = {
                "messages": [
                    {"role": "system", "content": system_content},
                    {"role": "user", "content": f"Hi, my name is {candidate_name}. I am ready to start my technical interview!"}
                ],
                "question_count": 1
            }
            
            response = client.chat.completions.create(
                model=MODEL_NAME,
                messages=sessions[session_id]["messages"]
            )
            
            reply_text = response.choices[0].message.content or "Welcome! Let's begin."
            sessions[session_id]["messages"].append({"role": "assistant", "content": reply_text})
            
            return jsonify({"reply": reply_text, "done": False})

        # 2. Conversation Turn
        if session_id not in sessions:
            return jsonify({"error": "Session not found."}), 404

        session = sessions[session_id]
        user_message = req.get("message", "")
        
        session["messages"].append({"role": "user", "content": user_message})
        
        # Ensure question_count exists in the session dictionary
        if "question_count" not in session:
            session["question_count"] = 0
        
        current_question = session["question_count"]
        
        if current_question >= 8:
            temp_messages = session["messages"] + [
                {"role": "system", "content": "You have asked 8 questions. The interview is now complete. Call the 'end_interview' tool now."}
            ]
            response = client.chat.completions.create(
                model=MODEL_NAME, messages=temp_messages, tools=tools, tool_choice="auto"
            )
        else:
            response = client.chat.completions.create(
                model=MODEL_NAME, messages=session["messages"], tools=tools, tool_choice="auto"
            )
            
        # This line is now kept at the very last position of this code block
        session["question_count"] += 1

        if message.tool_calls:
            for tool_call in message.tool_calls:
                if tool_call.function.name == "end_interview":
                    feedback_args = json.loads(tool_call.function.arguments)
                    del sessions[session_id]
                    return jsonify({
                        "reply": "Interview completed successfully! Here is your performance evaluation.",
                        "done": True,
                        "feedback": feedback_args
                    })

        reply_text = message.content or "Let's move on to the next topic."
        session["messages"].append({"role": "assistant", "content": reply_text})
        
        return jsonify({"reply": reply_text, "done": False})
        
    except APITimeoutError:
        return jsonify({
            "error": "The request timed out while waiting for the AI. Please click Send again."
        }), 504
    except APIConnectionError:
        return jsonify({
            "error": "Could not connect to the AI cloud service. Please check your internet connection."
        }), 503
    except Exception as e:
        error_details = traceback.format_exc()
        return jsonify({"error": str(e), "traceback": error_details}), 500

@app.route('/api/chat', methods=['POST'])
def chat():
    req = request.get_json()
    
    # ─── IT MUST GO HERE, INSIDE THE ROUTE ───
    message = req.get("message", "")
    
    # Now it is defined and can be used safely:
    session = sessions[session_id]
    session["messages"].append({"role": "user", "content": message})
    
    # Rest of your turn logic...

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=8000, debug=True)
