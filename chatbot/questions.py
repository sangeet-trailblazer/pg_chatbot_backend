from .utils import normalize_choice

questions = [
    {
        "key": "room",
        "question": "Hi! how can I help you? Do you want to book a room",
        "options": ["Shared Room", "Single Room"],
        "validation": lambda msg: normalize_choice(msg, ["Shared Room", "Single Room"]),
    },
    {
        "key": "meal",
        "question": "How many meals will you have per day?",
        "options": ["Once a day", "Twice a day", "Thrice a day", "Go back"],
        "validation": lambda msg: normalize_choice(
            msg, ["Once a day", "Twice a day", "Thrice a day", "1", "2", "3", "Go back"]
        ),
    },
    {
        "key": "confirm",
        "question": "Are you sure you want to proceed?",
        "options": ["Yes", "No"],
        "validation": lambda msg: normalize_choice(msg, ["Yes", "No"]),
    },
    {
    "key": "phone",
    "question": "Please enter your phone number so we can call.",
    "options": ["Go back"],
    "validation": lambda msg: (lambda s: s if (s.isdigit() and len(s) == 10) else None)(
        "".join(ch for ch in (msg or "").strip() if ch.isdigit())
    ),
}
]
