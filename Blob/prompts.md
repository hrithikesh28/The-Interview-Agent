# Vibe-Coding Log 🤖
**Project:** AI Interview Agent
**Description:** This document contains the core prompts and AI chat transcripts used to generate, debug, and refine this project, verifying the vibe-coding process.

---

## 1. UI Refinement & JSON Parsing
**Prompt:** 
> "Why it looks different as a error message make it look like a proffesional"

**Result:** The AI provided JavaScript to parse the raw JSON tool-call output (`end_interview`) and dynamically generate a professional, color-coded HTML feedback card summarizing the candidate's Strengths, Gaps, and Next Steps.

**Subsequent Debugging Prompts:**
* *"🚨 NETWORK ERROR: appendSystemMessage is not defined"*
* *"🚨 NETWORK ERROR: Cannot read properties of null (reading 'appendChild')"*
* *"there is only chatboc not the chat-message and the message"*

**Resolution:** Iteratively refined the DOM selection logic to ensure the JavaScript correctly targeted the `chatbox` container and safely appended the HTML card.

---

## 2. Backend Stability & Network Handling
**Prompt:** 
> "🚨 BACKEND ERROR: Request timed out." / "why timeout =20"

**Result:** Implemented a robust `timeout=20.0` parameter in the OpenAI/Groq client setup within `app.py`. Added specific `try/except` blocks for `APITimeoutError` and `APIConnectionError` to return graceful error messages to the frontend instead of crashing the server.

**Prompt:** 
> "🚨 BACKEND ERROR: Tool call validation failed: parameters for tool end_interview did not match schema..."

**Result:** Updated the AI's System Prompt to strictly enforce the JSON schema, requiring it to output all four fields (`summary`, `strengths`, `gaps`, `next`) simultaneously.

---

## 3. Advanced UX & State Management (Single Page App Flow)
**Prompt:** 
> "Now make the program after the feedback the message should be turned off"

**Prompt:** 
> "while using this program in vercel i cannot refresh it so after completing the interview it should store that this person has finished interview and the next person can be selected and start the interview"

**Result:** Upgraded the frontend JavaScript to act as a seamless Single Page Application (SPA). 
* Added logic to permanently disable the chat input once the interview concludes.
* Injected inline CSS into the feedback card to ensure styles rendered perfectly regardless of external stylesheet load orders.
* Added logic to automatically mark the current candidate as "✅ (Completed)", cycle the dropdown to the next candidate, and reset the `sessionId` without requiring a page refresh.

---

## 4. Prompt Engineering: Eliminating AI Sycophancy 
**Prompt:** 
> "if i give unrelavent answer then also it gives me a good feedback and it is telling proud of the candidate"

**Result:** Redesigned the `SYSTEM_PROMPT` to strip away the default LLM "cheerleader" persona. Added strict rules forcing the AI to evaluate critically, reject irrelevant answers, and provide harsh but realistic corporate feedback.

**Prompt:** 
> "does this as follow up question"

**Result:** Added "FOLLOW-UP LOGIC" to the system prompt, allowing the AI to dynamically pause the curriculum progression to ask targeted, probing questions if a candidate's answer is vague or incomplete.

---

## 5. UI Theme: ABtalks Dark Mode
**Prompt:** 
> "Give me a css file like in the website ABtalks"

**Result:** Generated a complete drop-in replacement for `style.css`. Transformed the UI into a moody, high-contrast dark theme with deep blacks, stark whites, and signature red accents mimicking the ABtalks aesthetic. Overrode the inline JS styles to ensure the final feedback card matched the dark mode environment.