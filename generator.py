"""generator.py
Basic password generator.

This uses Python's standard library only (random + string).
"""

import random
import string


def generate_password(length=12):
    """Generate a random password.

    The password tries to include:
    - uppercase
    - lowercase
    - digits
    - special characters

    This is not "military grade" security — just a simple student project.
    """

    # Keep it reasonable and avoid very tiny passwords
    if length < 4:
        length = 4

    upper = string.ascii_uppercase
    lower = string.ascii_lowercase
    digits = string.digits
    special = "!@#$%^&*()-_=+[]{};:,.?/"

    # Start with one from each group so it's not all one type
    pw_list = [
        random.choice(upper),
        random.choice(lower),
        random.choice(digits),
        random.choice(special),
    ]

    all_chars = upper + lower + digits + special

    while len(pw_list) < length:
        pw_list.append(random.choice(all_chars))

    random.shuffle(pw_list)
    return "".join(pw_list)
