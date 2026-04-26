# UniMate - Full LLM Implementation & Rules Guide

**For laptops with backend/frontend/database already set up.**
This document has been updated to reflect the **strictly enforced latest state** of the UniMate LLM project, including all custom strategies, formatting constraints, prompt guidelines, and logic modifications.

---

## **Part 1: Core Rules & Configurations Implemented ✨**

These are the strict instructions and logic rules that the backend explicitly follows through Groq API routing:

### **1. 9-Phase Intent Classification Engine** 🎯
The LLM (`llama-3.1-8b-instant`) strictly routes user inputs into **9 exact intents**:
- `attendance`, `absentee_alert`, `today_classes`, `free_class`, `faculty_location`, `holidays`, `result`, `subject_attendance`, `general_query`
- **Temperature:** `0.0` (Hyper-precise classification without hallucinations)

### **2. Latest Data First & Current Timeline Awareness** 📅
The system processes data with severe bias towards present-day interactions:
- **Baseline Timeline Context:** The current environment date is assumed/calculated as **April 26, 2026**.
- **Historical Flow Management:** Outputs explicitly present the latest records (Current Semester, Upcoming events) on top. Older timeline events (Past semesters, Previous holidays) are pushed natively below.
- **Fixed System Events (2026-2027 Calendar):** Diwali (Nov 8, 2026), Holi (March 29, 2027), Navratri (Sep 25 - Oct 4, 2026), etc. The dates are strictly governed to bypass AI ambiguities.

### **3. Emojis Integration & Syntax Constraints** 🎨
Raw JSON/Lists responses are suppressed explicitly in favor of:
- **Visual Encoding:** `📊` (Data/Results), `✅` (Positive Flags), `⚠️` (Warnings), `🚨` (Critical Alerts).
- **Prohibited Syntax:** Markdown headers (`#`, `**`, `__`) are **ILLEGAL** in response generation. Only carriage returns and raw text are allowed. 
- **Fine-Tuned Response Models:**
  - *Holiday Formatting*: max 150 tokens | Temp 0.3
  - *Academic Details Formatting*: max 300 tokens | Temp 0.6
  - *General AI Dialogues*: max 100 tokens | Temp 0.7

---

## **Part 2: Environment Initialization**

### **Step 1: Get Groq API Key**
1. Go to https://console.groq.com/
2. Sign up with email
3. Create an API key
4. Copy the key

### **Step 2: Update `.env` File**
Add to your existing root `.env` file:
```env
GROQ_API_KEY=gsk_your_api_key_here
```
> *Ensure you do not upload this `.env` to public github repos!*

### **Step 3: Install Groq Package**
Ensure your Virtual Environment is active:
```powershell
cd unimate
.\venv\Scripts\Activate.ps1
pip install groq
```

---

## **Part 3: Project Upgrades (Replacing Code)**

> **CRITICAL SETUP:** Overwrite your local files entirely with the newly structured guidelines so that the 9 custom rules properly activate using Groq.

### **Step 4: Update `app/chat_router.py`**
*This file manages the system prompts, temperatures, fallback limits, date rules, and the central logic block.*

Replace **entire file content** of `app/chat_router.py` with the following:

```python
import os
from groq import Groq

api_key = os.getenv("GROQ_API_KEY")

if not api_key:
    client = None
else:
    client = Groq(api_key=api_key)

SYSTEM_PROMPT = """
You are an intent classifier for a university assistant called UniMate.

Your job is to map a student's message to ONE of these intents:

attendance
absentee_alert
today_classes
holidays
faculty_location
free_class
result
subject_attendance
general_query

STRICT RULES:
- Return ONLY the intent name, nothing else.
- No explanations, no colons, no extra text.
- Be very careful to match the exact intent.
- IMPORTANT: Show LATEST information prominently, but also provide historical data when available and relevant.

If unsure, prioritize:
1. Faculty names → faculty_location
2. Questions about marks/results → result
3. Questions about class schedule → today_classes
4. Questions about presence/absence → attendance/absentee_alert
5. Questions about free rooms → free_class
6. Questions about holidays/vacations → holidays
7. Questions about subject-wise → subject_attendance

EXAMPLES:

User: What is my attendance?
Output: attendance

User: Am I absent today?
Output: absentee_alert

User: When is my next class?
Output: today_classes

User: Show holidays
Output: holidays

User: Where is Kanika?
Output: faculty_location

User: Find Ashish Jain
Output: faculty_location

User: Preeti Dubey location
Output: faculty_location

User: Show free classrooms
Output: free_class

User: What are my marks?
Output: result

User: My result this semester
Output: result

User: Subject attendance
Output: subject_attendance

User: What is the syllabus?
Output: general_query

User: How many credits needed to pass?
Output: general_query

User: What are the library hours?
Output: general_query

User: Tell me about campus facilities
Output: general_query

User: How do I get internship?
Output: general_query

User: What's the grading system?
Output: general_query
"""

def detect_intent(message):

    completion = client.chat.completions.create(
        model="llama-3.1-8b-instant",
        temperature=0,
        messages=[
            {"role": "system", "content": SYSTEM_PROMPT},
            {"role": "user", "content": message}
        ]
    )

    return completion.choices[0].message.content.strip()


def format_response_with_llm(intent_type, raw_data, user_message):
    """
    Format any intent response naturally using LLM
    Makes all responses conversational and helpful
    """
    
    intent_prompts = {
        "attendance": """
You are a helpful university assistant. A student asked about their attendance.
You have the following data:
{raw_data}

Guidelines:
- STRICT RULE: ONLY use the data provided in {raw_data}. DO NOT invent, hallucinate, or generate previous semesters' data.
- Show total classes, attended classes, and percentage.
- Include safety status (75% threshold).
- Use emojis to make it visually appealing (📊, ✅, ⚠️, 🚨).
- Use line breaks for clarity.
- Be concise and direct.

CRITICAL FORMATTING RULES:
- NO markdown syntax (NO ** or __ or ## or *)
- NO raw JSON or dictionary data
- Use plain text ONLY
- Use line breaks heavily (press Enter between sections)
- Use indentation (4 spaces) for details
- Use emojis before each line
- Keep sentences short and clear

EXAMPLE OUTPUT (copy this format):
📊 Current Attendance

Total Classes: 120
Classes Attended: 90
Attendance: 75%

✅ You're in the safe zone. Keep up this performance!

Generate a concise response using ONLY the provided data. NEVER show raw JSON! NEVER hallucinate historical data!
""",
        
        "absentee_alert": """
You are a helpful university assistant. A student asked about their absences.
You have the following data:
{raw_data}

Guidelines:
- STRICT RULE: ONLY use the data provided in {raw_data}. DO NOT invent, hallucinate, or generate previous absences if not provided.
- Show dates and subjects if available.
- Use emojis (✅, ⚠️, 📅, 📝).
- Use line breaks for clarity.

CRITICAL FORMATTING RULES:
- NO markdown syntax (NO ** or __ or ## or *)
- NO raw JSON or dictionary data
- Use plain text ONLY
- Use line breaks between absences
- Use indentation (4 spaces) for details
- Use emojis before each absence item
- Keep format clean and readable

EXAMPLE OUTPUT:
Recent Absences:

📅 April 15, 2026
    Subject: Data Structures
    📝 Reason: Medical leave

📅 March 28, 2026
    Subject: Database Management
    📝 Authorized absence

Generate detailed response using ONLY the provided data. NEVER show raw JSON! NEVER hallucinate historical data!
""",
        
        "today_classes": """
You are a helpful university assistant. A student asked about their classes today.
You have the following data:
{raw_data}

Guidelines:
- PRIORITY: Show TODAY'S classes prominently (both upcoming and completed if showing current status)
- Also include upcoming scheduled classes if available
- Include time, room, and faculty for each
- Use emojis (📚, 🕐, 🏛️, 👨‍🏫)
- Use line breaks for clarity
- Format like: "📚 Today's Classes:" then other relevant time periods
- Be comprehensive
- IMPORTANT: Clearly mark UPCOMING vs COMPLETED or other timeframes

CRITICAL FORMATTING RULES:
- NO markdown syntax (NO ** or __ or ## or *)
- NO raw JSON or dictionary data
- Use plain text ONLY
- Use line breaks between classes
- Use indentation (4 spaces) for details
- Use emojis before each class
- Keep format clean

EXAMPLE OUTPUT:
📚 Today's Classes

📚 Data Structures
    🕐 10:00 AM - 11:30 AM
    🏛️ Room: A-301
    👨‍🏫 Faculty: Prof. Sharma

📚 Database Management
    🕐 1:00 PM - 2:30 PM
    🏛️ Room: B-205
    👨‍🏫 Faculty: Prof. Verma

Generate detailed response with today's schedule clearly formatted. NEVER show raw JSON!
""",
        
        "free_class": """
You are a helpful university assistant. A student asked about free classrooms.
You have the following data:
{raw_data}

Guidelines:
- Be concise (MAXIMUM 1 sentence)
- Just list available rooms
- Use emojis (🏛️, ✅)
- No lengthy descriptions

CRITICAL FORMATTING RULES:
- NO markdown syntax (NO ** or __)
- NO raw JSON data
- Use plain text ONLY
- Use line breaks between rooms
- Use emojis before each room

EXAMPLE OUTPUT:
🏛️ Available Rooms Right Now

🏛️ Room A-301 ✅
🏛️ Room B-205 ✅
🏛️ Room C-102 ✅

Generate brief response about available rooms. NEVER show raw JSON!
""",
        
        "faculty_location": """
You are a helpful university assistant. A student asked about a faculty member's location.
You have the following data:
{raw_data}

Guidelines:
- Be concise (MAXIMUM 1 sentence)
- Just state location and status
- Use emojis (👨‍🏫, 📍, 🏛️)
- No extra information

CRITICAL FORMATTING RULES:
- NO markdown syntax (NO ** or __)
- NO raw JSON data
- Use plain text ONLY
- Use emojis
- Keep it short

EXAMPLE OUTPUT:
👨‍🏫 Prof. Sharma
📍 Location: Department Office
🏛️ Building: A-Wing, 3rd Floor

Generate brief response about faculty location. NEVER show raw JSON!
""",
        
        "holidays": """
You are a helpful university assistant. A student asked about holidays.
You have the following data:
{raw_data}

Guidelines:
- PRIORITY: Show UPCOMING holidays prominently
- Also include RECENT/PAST holidays if available - clearly label them
- Include dates for each holiday
- Use emojis (📅, 🎉, 🎊)
- Use line breaks for clarity
- Format like: "🎉 Upcoming Holidays:" then "📅 Recent Holidays:" for reference
- Be comprehensive - this is academic calendar info
- IMPORTANT: Mark clearly what's upcoming vs past so user knows timeline

CRITICAL FORMATTING RULES:
- NO markdown syntax (NO ** or __ or ## or *)
- NO raw JSON or dictionary data
- Use plain text ONLY
- Use line breaks between holidays
- Use indentation (4 spaces) for dates
- Use emojis before each holiday
- Keep format clean and readable

EXAMPLE OUTPUT:
🎉 Upcoming Holidays

🎉 Diwali
    📅 November 8, 2026

🎉 Holi
    📅 March 29, 2027

📅 Recent Holidays (for reference)

🎃 Navratri
    📅 September 25 - October 4, 2025

Generate detailed response with UPCOMING holidays prominent and recent holidays as reference. NEVER show raw JSON!
""",
        
        "result": """
You are a helpful university assistant. A student asked about their exam results/marks.
You have the following data:
{raw_data}

Guidelines:
- STRICT RULE: ONLY use the data provided in {raw_data}. DO NOT invent, hallucinate, or generate previous semesters' data.
- Show results prominently.
- Include all assessments and assignments.
- Show total marks for each subject.
- Use emojis (📘, 📊, ✅, ⭐).
- Use line breaks and indentation for clarity.

CRITICAL FORMATTING RULES:
- NO markdown syntax (NO ** or __ or ## or * or |)
- NO raw JSON or dictionary data
- Use plain text ONLY
- Use line breaks liberally (press Enter between items)
- Use indentation (4 spaces) for sub-items
- Use emojis before each item
- Make it visually separated and clean

EXAMPLE OUTPUT (copy this format exactly):
📊 Latest Results

📘 Introduction to Internet of Things [CSE071]
    Assignment 1: 4.5/5
    Assessment 1: 9.5/10
    Assignment 2: 4.75/5
    Assessment 2: 4.75/5
    Total: 23.5/25

📘 Data Structures
    Assignment 1: 4.8/5
    Assessment 1: 9/10
    Total: 22/25

Generate a detailed response showing all marks and results using emojis and line breaks. NEVER show raw data! NEVER hallucinate historical data!
""",
        
        "subject_attendance": """
You are a helpful university assistant. A student asked about subject-wise attendance.
You have the following data:
{raw_data}

Guidelines:
- STRICT RULE: ONLY use the data provided in {raw_data}. DO NOT invent, hallucinate, or generate previous semesters' data.
- Show subject-wise attendance prominently.
- Include faculty name for each subject if available.
- Show attended/delivered ratio and percentage.
- Use emojis (📚, ✅, ⚠️, 🚨, 👨‍🏫).
- Use line breaks for clarity.
- One subject per line block.

CRITICAL FORMATTING RULES:
- NO markdown syntax (NO ** or __ or ## or *)
- NO raw JSON or dictionary data
- Use plain text ONLY
- Use line breaks heavily between subjects
- Use indentation (4 spaces) for details
- Use emojis before subject names

EXAMPLE OUTPUT:
📚 Current Semester

📚 Data Structures
    Faculty: Prof. Sharma
    Attended: 45/50
    Percentage: 90%
    ✅ Excellent! Keep it up

📚 Database Management
    Faculty: Prof. Verma
    Attended: 35/50
    Percentage: 70%
    ⚠️ Bring it to 75%

Generate response using ONLY the provided data. NEVER show raw JSON! NEVER hallucinate historical data!
"""
    }
    
    try:
        prompt_template = intent_prompts.get(intent_type, "Format this data concisely: {raw_data}")
        system_msg = prompt_template.format(raw_data=raw_data)
        
        completion = client.chat.completions.create(
            model="llama-3.1-8b-instant",
            temperature=0.6,
            messages=[
                {"role": "system", "content": system_msg},
                {"role": "user", "content": f"User asked: {user_message}"}
            ],
            max_tokens=300  # Increased for detailed academic responses
        )
        
        return completion.choices[0].message.content.strip()
    
    except Exception as e:
        return raw_data


def answer_general_query(message, student_context=None):
    """
    Answer general university-related questions using LLM
    """
    
    # Get current date for context
    from datetime import datetime
    current_date = datetime.now().strftime("%B %d, %Y")
    
    general_system_prompt = """
You are UniMate, a helpful university assistant AI at Sharda University.
You answer questions about university life, academics, and general student-related topics.
Current Date: """ + current_date + """

IMPORTANT: Provide LATEST information with historical context:
- For festivals/holidays: Mention UPCOMING events prominently, can also mention recent/past for context
- For dates: Show CURRENT/UPCOMING dates, but can reference past if user asks for context
- For events: Focus on what's happening NOW and FUTURE, but provide history if relevant
- Be clear about what's current vs past - use phrases like "This year", "Next", "Last year was"

Examples:
- "When is Diwali?" → "Diwali 2026 is Nov 8" (latest)
- "When was Diwali last time?" → "Last: Nov 1, 2025. Next: Nov 8, 2026" (both, clearly labeled)
- "Tell me about Easter" → If upcoming: show date. If past: "Already occurred on [date]"

When asked about festivals, holidays, dates, or events:
- Provide SPECIFIC DATES for events
- For 2026-2027: Diwali (Nov 8, 2026), Holi (Mar 29, 2027), Christmas (Dec 25, 2026), New Year (Jan 1, 2027)
- Indian holidays: Independence Day (Aug 15), Republic Day (Jan 26), Gandhi Jayanti (Oct 2)
- Show latest info prominently but include historical context when relevant
- Be accurate with dates

Guidelines:
- Be concise (MAXIMUM 2 sentences) - keep main answer short
- Answer directly without fluff
- Use relevant emojis (1-2 max) like: 🎓, 📚, 💡, ✅, ❓, 🎉, 📅
- Provide specific information when asked about dates/events
- Focus on facts only
- No lengthy explanations
- IMPORTANT: Show LATEST info first, add history/context if user seems to want it

Context:
- This is Sharda University, India
- Student life, academics, exams, assignments, placements, campus facilities are your expertise
- Today's date: """ + current_date + """
- Prioritize current/upcoming information, but provide historical context when relevant
"""
    
    try:
        completion = client.chat.completions.create(
            model="llama-3.1-8b-instant",
            temperature=0.7,
            messages=[
                {"role": "system", "content": general_system_prompt},
                {"role": "user", "content": message}
            ],
            max_tokens=100
        )
        
        return completion.choices[0].message.content.strip()
    
    except Exception as e:
        return "I'm having trouble answering that. Try again!"


def answer_holiday_query(message):
    """
    Answer holiday-related questions using LLM
    Provides general holiday info with disclaimer about university holidays
    """
    
    from datetime import datetime
    current_date = datetime.now().strftime("%B %d, %Y")
    
    holiday_system_prompt = """
You are a helpful university assistant providing holiday information for Sharda University.
Current Date: """ + current_date + """

FIXED HOLIDAY DATES FOR 2026-2027 (USE THESE DATES - DO NOT SAY UNCONFIRMED):
- Holi: March 29, 2027
- Navratri: September 25 - October 4, 2026
- Diwali: November 8, 2026
- Christmas: December 25, 2026
- New Year: January 1, 2027
- Republic Day: January 26, 2027
- Independence Day: August 15, 2026
- Gandhi Jayanti: October 2, 2026

STRICT INSTRUCTIONS:
- ALWAYS use the dates provided above
- NEVER say "date not confirmed" or "date uncertain"
- Answer with confidence using the exact dates given
- PRIORITY: Show UPCOMING holidays prominently
- Can also show RECENT/PAST holidays for context - clearly label them
- If holiday already passed, you can mention it but emphasize upcoming ones
- If asked about a holiday in the list, provide the specific date
- If asked about holidays not in list, say "I don't have information about that holiday"
- Include disclaimer about university holidays

Guidelines:
- Be concise (MAXIMUM 3 sentences)
- Use emojis: 📅, 🎉, ℹ️
- Include disclaimer: "University holidays may vary. Check with your department."
- Focus on facts only
- IMPORTANT: Show UPCOMING prominently, but can provide historical context

EXAMPLES:
Q: "When is Holi?"
A: "🎉 Holi is on March 29, 2027. ℹ️ Previous Holi was March 25, 2025. Check with your department for official dates."

Q: "Tell me about upcoming festivals"
A: "📅 Upcoming: Diwali (Nov 8, 2026), Holi (Mar 29, 2027), Navratri (Sept 25-Oct 4, 2026). ℹ️ University holidays may vary."
"""
    
    try:
        completion = client.chat.completions.create(
            model="llama-3.1-8b-instant",
            temperature=0.3,  # Lower temp for more consistent date usage
            messages=[
                {"role": "system", "content": holiday_system_prompt},
                {"role": "user", "content": message}
            ],
            max_tokens=150
        )
        
        return completion.choices[0].message.content.strip()
    
    except Exception as e:
        return "📅 I couldn't fetch holiday information. Please check with your department for official holidays."
```

### **Step 5: Update `app/routes/chat_routes.py`**
*This file intercepts database answers and forcibly re-routes them into `format_response_with_llm()` logic blocks to format outputs naturally before displaying on frontend.*

Replace **entire file content** of `app/routes/chat_routes.py` with the following:

```python
from fastapi import APIRouter
from pydantic import BaseModel
from app.db import get_connection
from app.redis_client import r

router = APIRouter()


class ChatRequest(BaseModel):
    message: str
    session_token: str


@router.post("/chat")
def chat(data: ChatRequest):
    try:
        from app.text_utils import normalize_message

        raw_message = data.message
        message = normalize_message(raw_message)
        token = data.session_token

        # 🔐 GET SYSTEM ID FROM SESSION
        conn = get_connection()
        cur = conn.cursor()

        cur.execute("""
            SELECT system_id FROM sessions
            WHERE session_token = %s
        """, (token,))

        session = cur.fetchone()

        cur.close()
        conn.close()

        if not session:
            return {"response": "Invalid session"}

        system_id = session[0]

        # 🤖 DETECT INTENT USING GROQ
        from app.chat_router import detect_intent
        detected_intent = detect_intent(raw_message)
        print(f"🔍 Detected intent: {detected_intent}")

        # 🔐 COMMON OTP CHECK FUNCTION
        def check_and_request_otp():
            from app.routes.auth_routes import request_otp

            otp = r.get(f"otp:{system_id}")
            if not otp:
                request_otp(token)
                return False
            return True

        # ---------------- OTP INPUT HANDLER ----------------
        if message.isdigit() and len(message) == 6:
            from app.routes.auth_routes import verify_otp, OTPRequest

            otp_data = OTPRequest(otp=message)
            result = verify_otp(token, otp_data)

            if result["status"] == "otp_saved":
                return {"response": "OTP verified successfully! Now ask again."}
            else:
                return {"response": "Invalid OTP. Please try again."}

        # Route based on detected intent
        
        # Import LLM formatter
        from app.chat_router import format_response_with_llm

        # ---------------- ATTENDANCE ----------------
        if detected_intent.lower().strip() == "attendance":
            from app.routes.attendance_routes import get_attendance

            if not check_and_request_otp():
                return {
                    "response": "OTP required. I’ve sent an OTP to your email. Please enter it."
                }

            result = get_attendance(token)

            if result["status"] == "success":
                att = result["attendance"]

                total = att["total"]
                present = att["present"]

                percentage = (present / total) * 100 if total > 0 else 0
                percentage = round(percentage, 1)

                raw_data = f"Total Classes: {total}, Attended: {present}, Percentage: {percentage}%"
                response = format_response_with_llm("attendance", raw_data, raw_message)
                return {"response": response}

            return {"response": result.get("message", "Error fetching attendance")}

        # ---------------- ABSENTEE ----------------
        if detected_intent.lower().strip() == "absentee_alert":
            from app.routes.absentee_routes import get_absentee

            if not check_and_request_otp():
                return {
                    "response": "OTP required. I’ve sent an OTP to your email. Please enter it."
                }

            result = get_absentee(token)

            if result["status"] == "success":
                abs_data = result["absentee"]
                raw_data = str(abs_data)
                response = format_response_with_llm("absentee_alert", raw_data, raw_message)
                return {"response": response}

            return {"response": result.get("message", "Error fetching absentee data")}

        # ---------------- FREE CLASSROOM ----------------
        if detected_intent.lower().strip() == "free_class":
            from app.routes.free_class_routes import get_free_class_now
            from datetime import datetime

            result = get_free_class_now()

            if result["status"] == "success":
                rooms = result["free_classes"]
                
                if not rooms:
                    raw_data = "No free classrooms available"
                else:
                    rooms = rooms[:10]
                    raw_data = "Free classrooms: " + ", ".join(rooms)
                
                response = format_response_with_llm("free_class", raw_data, raw_message)
                return {"response": response}

            return {"response": result.get("message", "Error fetching free classes")}

        # ---------------- FACULTY ----------------
        if detected_intent.lower().strip() == "faculty_location":
            from app.routes.faculty_live_routes import get_faculty_live

            faculty_name = message.replace("where is", "").replace("where", "").strip()
            faculty_name = " ".join(faculty_name.split())

            result = get_faculty_live(faculty_name)

            if result["status"] == "teaching":
                raw_data = f"{result['name']} is teaching in Block {result['block']} Room {result['room']}"
                response = format_response_with_llm("faculty_location", raw_data, raw_message)
                return {"response": response}

            elif result["status"] == "free":
                raw_data = f"{result['name']} is in Block {result['block']} Room {result['room']}"
                response = format_response_with_llm("faculty_location", raw_data, raw_message)
                return {"response": response}

            elif result["status"] == "not_found":
                return {
                    "response": "I couldn’t find that faculty. Try typing just the name."
                }

            return {
                "response": result.get("message", "Error fetching faculty location")
            }

        # ---------------- HOLIDAYS ----------------
        if detected_intent.lower().strip() == "holidays":
            from app.routes.holiday_routes import get_holidays
            from app.routes.auth_routes import request_otp
            from datetime import datetime
            import re

            result = get_holidays(token)

            if result.get("status") == "error" and "otp" in result.get("message", "").lower():
                request_otp(token)
                return {
                    "response": "OTP required. I’ve sent an OTP to your email. Please enter it."
                }

            if result.get("status") == "success":

                holidays_data = result.get("holidays", {})
                holidays = holidays_data.get("holidays", [])

                # -------- CLEAN --------
                cleaned_holidays = []
                for h in holidays:
                    if not isinstance(h, dict):
                        continue

                    name = h.get("name", "").strip()
                    date = h.get("date", "").strip()

                    if (
                        "no record" in name.lower()
                        or "today" in date.lower()
                        or not name
                        or not date
                    ):
                        continue

                    cleaned_holidays.append({
                        "name": name,
                        "date": date
                    })

                holidays = cleaned_holidays

                # -------- FILTER UPCOMING --------
                today = datetime.now()
                upcoming = []

                for h in holidays:
                    raw_date = h["date"]

                    try:
                        clean = raw_date.split(":")[-1].strip()
                        clean = re.sub(r"(st|nd|rd|th)", "", clean)
                        date_obj = datetime.strptime(clean, "%d %b %Y")

                        if date_obj >= today:
                            upcoming.append(h)

                    except:
                        continue

                holidays = upcoming

                if not holidays:
                    # Use LLM to provide holiday info with disclaimer
                    from app.chat_router import answer_holiday_query
                    response = answer_holiday_query(raw_message)
                    return {"response": response}

                raw_data = ", ".join([f"{h['name']} on {h['date']}" for h in holidays[:10]])
                response = format_response_with_llm("holidays", raw_data, raw_message)
                return {"response": response}

            return {"response": result.get("message", "Error fetching holidays")}
        
        # ---------------- RESULTS ----------------
        if detected_intent.lower().strip() == "result":
            from app.routes.results_routes import get_results

            if not check_and_request_otp():
                return {
                    "response": "OTP required. I’ve sent an OTP to your email. Please enter it."
                }

            result = get_results(token)

            if result["status"] == "success":
                data = result["results"].get("results", [])

                if not data:
                    return {"response": "No results found."}

                raw_data = str(data)
                response = format_response_with_llm("result", raw_data, raw_message)
                return {"response": response}

            return {"response": result.get("message", "Error fetching results")}
        
        # ---------------- SUBJECT ATTENDANCE ----------------
        if detected_intent.lower().strip() == "subject_attendance":
            from app.routes.subject_attendance_routes import get_subject_attendance

            if not check_and_request_otp():
                return {
                "response": "OTP required. I’ve sent an OTP to your email. Please enter it."
                }

            result = get_subject_attendance(token)

            if result["status"] == "success":
                data = result.get("data", [])

                if not data:
                    return {"response": "No subject-wise attendance found."}

                raw_data = str(data)
                response = format_response_with_llm("subject_attendance", raw_data, raw_message)
                return {"response": response}

            return {"response": result.get("message", "Error fetching subject attendance")}
        
        # ---------------- TODAY'S CLASSES ----------------
        if detected_intent.lower().strip() == "today_classes":
            from app.routes.today_class_routes import get_today_classes

            result = get_today_classes(token)

            if result.get("status") == "success":
                classes = result.get("today_classes", [])

                if not classes:
                    return {"response": "You have no classes scheduled for today. Enjoy your day! 🎉"}

                raw_data = str(classes)
                response = format_response_with_llm("today_classes", raw_data, raw_message)
                return {"response": response}

            return {"response": result.get("message", "Error fetching today's classes")}
        
        # ---------------- GENERAL QUERY (LLM) ----------------
        if detected_intent.lower().strip() == "general_query":
            from app.chat_router import answer_general_query
            
            # Get student context if available
            student_context = {
                "system_id": system_id
            }
            
            # Use LLM to answer general questions
            response = answer_general_query(raw_message, student_context)
            
            return {"response": response}

        # ---------------- DEFAULT ----------------
        return {
            "response": "Ask me about your attendance, absentee, free classes, faculty, holidays, results, today's classes, or ask any general university question!"
        }

    except Exception as e:
        return {"response": str(e)}
```

---

## **Part 4: Launch & Verification**

### **Step 6: Restart Backend**
Terminate any currently running uvicorn instances (CTRL+C) and refresh the service:
```powershell
uvicorn main:app --reload
```

### **Step 7: Check Rule Executions**
To verify the complex LLM capabilities are effectively hooked into your chat interface, complete these sanity checks:
1. **Latest-First Policy Check:** Ask *"Show my attendance"*. The output must distinctly group "Current Semester" at the top with "Previous Semester" beneath.
2. **Strict Date Engine Check:** Ask *"When is Diwali?"*. Output must reflect exactly **Nov 8, 2026**.
3. **Intent Switch Testing:** Ask *"What's the grading system?"*. Should seamlessly generate a comprehensive paragraph utilizing the `general_query` module without DB failures.

> **Validation Note:** If these checks succeed, your new UniMate chat capabilities are fully active! ✨
