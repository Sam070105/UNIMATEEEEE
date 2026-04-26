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
        
        # RESULTS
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
        
        # Subject Attendance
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