from difflib import get_close_matches

def normalize_choice(user_input, valid_options):
    user_input = user_input.strip().lower()
    valid_options_lower = [opt.lower() for opt in valid_options]
    matches = get_close_matches(user_input, valid_options_lower, n=1, cutoff=0.5)
    if matches:
        matched_index = valid_options_lower.index(matches[0])
        return valid_options[matched_index]
    return None
