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