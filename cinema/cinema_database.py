import json
import os
from datetime import datetime

BOOKINGS_DB = 'bookings.json'
RESERVATIONS_DB = 'reservations.json'

def save_booking(booking_details):
    """Saves a completed booking to the bookings database."""
    bookings = []
    if os.path.exists(BOOKINGS_DB):
        with open(BOOKINGS_DB, 'r') as f:
            try:
                bookings = json.load(f)
            except json.JSONDecodeError:
                pass # Start with an empty list if file is corrupt
    
    # Add a timestamp and a unique booking ID
    booking_details['booking_id'] = f"BK-{datetime.now().strftime('%Y%m%d%H%M%S')}"
    booking_details['timestamp'] = datetime.now().isoformat()
    
    bookings.append(booking_details)
    
    with open(BOOKINGS_DB, 'w') as f:
        json.dump(bookings, f, indent=4)
    
    return booking_details['booking_id']

def get_reserved_seats(showing_id):
    """
    Loads the set of reserved seats for a specific movie showing.
    Filters through a flat list of all reservations for better organization.
    """
    if not os.path.exists(RESERVATIONS_DB):
        return []

    try:
        title, location, date, schedule = showing_id.split('|')
    except ValueError:
        return [] # showing_id is not in the expected format

    reserved_for_showing = []
    with open(RESERVATIONS_DB, 'r') as f:
        try:
            all_reservations = json.load(f)
            # Ensure the database is a list, if not, it's corrupt/in old format.
            if not isinstance(all_reservations, list):
                return [] 
            
            for res in all_reservations:
                # Check if the reservation matches the showing details
                if (res.get('movie') == title and
                    res.get('location') == location and
                    res.get('date') == date and
                    res.get('schedule') == schedule):
                    if 'seat_coords' in res:
                        reserved_for_showing.append(res['seat_coords'])
        except json.JSONDecodeError:
            return [] # File is corrupt or empty
            
    return reserved_for_showing

def reserve_seats(showing_id, seats_to_reserve):
    """Adds new reservation records to the flat list in the database."""
    all_reservations = []
    if os.path.exists(RESERVATIONS_DB):
        with open(RESERVATIONS_DB, 'r') as f:
            try:
                # Read existing records; if file is corrupt or not a list, start fresh
                data = json.load(f)
                if isinstance(data, list):
                    all_reservations = data
            except (json.JSONDecodeError, TypeError):
                pass 

    try:
        title, location, date, schedule = showing_id.split('|')
    except ValueError:
        print("Error: showing_id format is incorrect. Cannot reserve seats.")
        return

    for seat in seats_to_reserve:
        # The seat number conversion needs to account for the grid's column offset.
        # This logic is based on how seat labels are generated in the UI.
        seat_label = f"{chr(65 + seat[0])}{seat[1] + 1}"
        
        record = {
            "movie": title,
            "location": location,
            "date": date,
            "schedule": schedule,
            "seat_number": seat_label,
            "seat_coords": seat,
            "time_reserved": datetime.now().isoformat()
        }
        all_reservations.append(record)

    with open(RESERVATIONS_DB, 'w') as f:
        json.dump(all_reservations, f, indent=4) 