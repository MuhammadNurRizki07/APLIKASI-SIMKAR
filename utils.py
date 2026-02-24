
from datetime import datetime

def parse_date(s: str):
    return datetime.strptime(s, "%Y-%m-%d").date()

def parse_time(s: str):
    return datetime.strptime(s, "%H:%M").time()
