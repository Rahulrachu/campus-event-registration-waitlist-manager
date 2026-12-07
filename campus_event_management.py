"""Campus event registration and waitlist manager.

Data is stored in participants.json in the current working directory.
"""

import json
import os
from pathlib import Path
from typing import Any

CAPACITY = 3
FILE = Path("participants.json")


def empty_data() -> dict[str, dict[str, dict[str, str]]]:
    return {"registered": {}, "waitlist": {}}


def load_data(file_path: Path = FILE) -> dict[str, dict[str, dict[str, str]]]:
    """Load registration data, accepting the older `reg` key if present."""
    if not file_path.exists():
        return empty_data()

    with file_path.open("r", encoding="utf-8") as file:
        data: Any = json.load(file)

    if not isinstance(data, dict):
        raise ValueError("Registration data must be a JSON object.")

    registered = data.get("registered", data.get("reg", {}))
    waitlist = data.get("waitlist", {})
    if not isinstance(registered, dict) or not isinstance(waitlist, dict):
        raise ValueError("The registered and waitlist values must be JSON objects.")

    return {"registered": registered, "waitlist": waitlist}


def save_data(data: dict[str, dict[str, dict[str, str]]], file_path: Path = FILE) -> None:
    """Save data atomically so an interrupted write is less likely to corrupt it."""
    file_path.parent.mkdir(parents=True, exist_ok=True)
    temp_path = file_path.with_name(file_path.name + ".tmp")
    with temp_path.open("w", encoding="utf-8") as file:
        json.dump(data, file, indent=4, ensure_ascii=False)
        file.write("\n")
    os.replace(temp_path, file_path)


def _event_registration_count(registered: dict[str, dict[str, str]], event: str) -> int:
    return sum(1 for participant in registered.values() if participant.get("event") == event)


def register_participant(
    data: dict[str, dict[str, dict[str, str]]],
    participant_id: str,
    name: str,
    department: str,
    event: str,
    capacity: int = CAPACITY,
) -> str:
    """Register a participant, or append them to the selected event's waitlist."""
    participant_id = participant_id.strip()
    name, department, event = name.strip(), department.strip(), event.strip()
    if not all((participant_id, name, department, event)):
        return "Participant ID, name, department, and event are required."
    if capacity < 1:
        return "Capacity must be at least 1."

    registered = data["registered"]
    waitlist = data["waitlist"]
    if participant_id in registered or participant_id in waitlist:
        return "Participant ID is already registered or waitlisted."

    participant = {"name": name, "department": department, "event": event}
    if _event_registration_count(registered, event) < capacity:
        registered[participant_id] = participant
        return "Registration successful."

    waitlist[participant_id] = participant
    return "Event is full. Participant added to the waitlist."


def cancel_participant(data: dict[str, dict[str, dict[str, str]]], participant_id: str) -> str:
    """Cancel a registration and promote the earliest waiter for that event."""
    participant_id = participant_id.strip()
    registered = data["registered"]
    waitlist = data["waitlist"]

    if participant_id in registered:
        cancelled = registered.pop(participant_id)
        event = cancelled.get("event")
        next_id = next(
            (pid for pid, person in waitlist.items() if person.get("event") == event),
            None,
        )
        if next_id is not None:
            registered[next_id] = waitlist.pop(next_id)
            return f"Registration cancelled. {next_id} was promoted from the {event} waitlist."
        return "Registration cancelled."

    if participant_id in waitlist:
        del waitlist[participant_id]
        return "Waitlist registration cancelled."

    return "Participant not found."


def department_summary(data: dict[str, dict[str, dict[str, str]]]) -> dict[str, int]:
    """Return confirmed registration totals grouped by department."""
    totals: dict[str, int] = {}
    for participant in data["registered"].values():
        department = participant.get("department", "Unknown")
        totals[department] = totals.get(department, 0) + 1
    return dict(sorted(totals.items(), key=lambda item: item[0].casefold()))


def display_participants(data: dict[str, dict[str, dict[str, str]]]) -> None:
    print("\nConfirmed participants:")
    if not data["registered"]:
        print("  (none)")
    for participant_id, details in data["registered"].items():
        print(f"  {participant_id}: {details}")

    print("\nWaitlisted participants:")
    if not data["waitlist"]:
        print("  (none)")
    for participant_id, details in data["waitlist"].items():
        print(f"  {participant_id}: {details}")


def main() -> None:
    try:
        data = load_data()
    except (OSError, json.JSONDecodeError, ValueError) as error:
        print(f"Could not load {FILE}: {error}")
        return

    while True:
        print("\nCAMPUS EVENT MANAGEMENT")
        print("1. Register participant")
        print("2. Cancel registration")
        print("3. Display participants")
        print("4. Department-wise summary")
        print("5. Exit")
        choice = input("Enter your choice: ").strip()

        if choice == "1":
            participant_id = input("Enter participant ID: ")
            name = input("Enter participant name: ")
            department = input("Enter department: ")
            event = input("Enter event choice: ")
            print(register_participant(data, participant_id, name, department, event))
            save_data(data)
        elif choice == "2":
            participant_id = input("Enter participant ID to cancel: ")
            print(cancel_participant(data, participant_id))
            save_data(data)
        elif choice == "3":
            display_participants(data)
        elif choice == "4":
            print("\nDepartment-wise confirmed registrations:")
            totals = department_summary(data)
            if not totals:
                print("  No confirmed registrations.")
            for department, count in totals.items():
                print(f"  {department}: {count}")
        elif choice == "5":
            print("Program ended.")
            break
        else:
            print("Invalid choice. Please enter a number from 1 to 5.")


if __name__ == "__main__":
    main()
