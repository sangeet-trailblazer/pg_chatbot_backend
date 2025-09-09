from django.http import JsonResponse
from django.views.decorators.csrf import csrf_exempt
import json
from .questions import questions
from .models import Booking, RoomPrice, MealPrice

#session store
user_sessions = {}

@csrf_exempt
def chatbot_handler(request):
    if request.method != "POST":
        return JsonResponse({"error": "Invalid request"}, status=400)

    #JSON request body
    try:
        data = json.loads(request.body.decode("utf-8"))
    except Exception:
        return JsonResponse({"error": "Invalid JSON"}, status=400)

    # Identify user/session and normalize the input message
    user_id = data.get("session_id") or data.get("from") or "guest"
    user_message = (data.get("message") or "").strip()

    # Initialize or retrieve session state for this user_id
    session = user_sessions.setdefault(user_id, {
        "step_idx": 0,
        "answers": {},
        "first_prompt_shown": False,
        "last_msg_by_step": {},
    })
    step_idx = session["step_idx"]

    # If all done then:
    if step_idx >= len(questions):
        return JsonResponse({"text": "Your booking is complete! Thank you."})

    # start first message
    if step_idx == 0 and not session.get("first_prompt_shown"):
        session["first_prompt_shown"] = True
        first = questions[0]
        session["last_msg_by_step"] = {0: "SYSTEM:Q1"}
        return JsonResponse({
            "text": first.get("question", "Let's start your booking."),
            "options": first.get("options", []) or []
        })

    
    #Go back takes to first question
   
    if user_message.lower() == "go back":
        user_sessions[user_id] = {
            "step_idx": 0,
            "answers": {},
            "first_prompt_shown": True,
            "last_msg_by_step": {},
        }
        session = user_sessions[user_id]
        step_idx = session["step_idx"]

        first = questions[0]
        q_text = first.get("question", "Let's start your booking.")
        q_opts = first.get("options", []) or []
        session["last_msg_by_step"] = {0: "SYSTEM:Q1"}

        return JsonResponse({
            "text": q_text,
            "options": q_opts
        })

    #  last message
    if not isinstance(session.get("last_msg_by_step"), dict):
        session["last_msg_by_step"] = {}

    # If user repeats the same message at the same step, re-emit current prompt
    if session["last_msg_by_step"].get(step_idx) == user_message:
        step = questions[step_idx]
        return JsonResponse({
            "text": step.get("question", "Next question:"),
            "options": step.get("options", []) or []
        })

    # Current step setup
    current_step = questions[step_idx]
    current_key = current_step["key"]
    validator = current_step["validation"]

   
    # VALIDATE INPUT
  
    user_answer = validator(user_message)
    if not user_answer:
        return JsonResponse({
            "text": f" Hello, do you want to book a  {current_step['key']}",
            "options": current_step.get("options", []) or []
        })

    # Persist the normalized answer and remember the raw message for de-dupe
    session["answers"][current_key] = user_answer
    session["last_msg_by_step"][step_idx] = user_message


    #  CONFIRM step
    if current_key == "confirm":
        if isinstance(user_answer, str) and user_answer.lower() == "no":
            user_sessions[user_id] = {
                "step_idx": 0,
                "answers": {},
                "first_prompt_shown": True,
                "last_msg_by_step": {},
            }
            session = user_sessions[user_id]
            step_idx = session["step_idx"]

            step0 = questions[0]
            session["last_msg_by_step"] = {0: "SYSTEM:Q1"}

            return JsonResponse({
                "text": "Okay, " + step0.get("question", "let's start your booking."),
                "options": step0.get("options", []) or []
            })


    if current_key == "phone":
        answers = session["answers"]

        room_type = answers.get("room")
        meal_type = answers.get("meal")

        # Normalize numeric meal choices
        numeric_map = {"1": "Once a day", "2": "Twice a day", "3": "Thrice a day"}
        if meal_type in numeric_map:
            meal_type = numeric_map[meal_type]
            answers["meal"] = meal_type

        # Look up prices
        try:
            room_price = RoomPrice.objects.filter(
                room_type=room_type
            ).values_list("price", flat=True).first() or 0
        except Exception:
            room_price = 0

        try:
            meal_price = MealPrice.objects.filter(
                meal_type=meal_type
            ).values_list("price", flat=True).first() or 0
        except Exception:
            meal_price = 0

        total_cost = (room_price or 0) + (meal_price or 0)

        #booking
        try:
            Booking.objects.create(
                phone_number=answers.get("phone"),
                room_type=room_type,
                meal_type=meal_type,
            )
        except Exception:
            pass

        # Clearing the memory
        user_sessions.pop(user_id, None)

        return JsonResponse({
            "text": f"Estimated expense: {total_cost}. Our representative will call shortly. Thank you!"
        })

    
    session["step_idx"] += 1
    if session["step_idx"] >= len(questions):
        return JsonResponse({"text": "Your booking is complete! Thank you."})

    next_step = questions[session["step_idx"]]
    return JsonResponse({
        "text": next_step.get("question", "Next question:"),
        "options": next_step.get("options", []) or []
    })

