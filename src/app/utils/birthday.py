from datetime import date

def age_on(birthday: date, on_date: date) -> int:
    """Compute age on a specific date."""
    years = on_date.year - birthday.year
    if (on_date.month, on_date.day) < (birthday.month, birthday.day):
        years -= 1
    return years
