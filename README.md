# Campus Event Registration and Waitlist Manager

A small Python command-line project for managing university event registrations. Participant records are stored in a local JSON file, with a separate waitlist for each event.

## Features

- Register participants using unique participant IDs, names, departments, and event choices.
- Prevent a participant ID from being registered more than once.
- Enforce a capacity of **3 confirmed participants per event** (configurable with the `CAPACITY` constant in the Python file).
- Add participants to an event's waitlist when it is full.
- Promote the earliest waitlisted participant for the same event when a confirmed participant cancels.
- Display confirmed and waitlisted participants.
- Show confirmed registration totals by department.
- Save data in `participants.json` so registrations persist between runs.

## Requirements

- Python 3.8 or later
- No third-party packages are required.

## Run the program

1. Clone or download this repository.
2. Open a terminal in the project directory.
3. Run:

   ```bash
   python3 campus_event_management.py
   ```

   On Windows, `python campus_event_management.py` may be used instead.
4. Choose an option from the menu. The program creates `participants.json` the first time it saves registration data.

## Data format

The JSON file has two objects keyed by participant ID:

```json
{
  "registered": {
    "STU001": {
      "name": "Asha Rao",
      "department": "Computer Science",
      "event": "Tech Fest"
    }
  },
  "waitlist": {}
}
```

`participants.json` is runtime data and is excluded from Git so your registrations are not committed accidentally.

## Project files

- `campus_event_management.py` — application logic and interactive menu.
- `README.md` — project documentation and usage instructions.
- `Campus_Event_Registration_Project.docx` — Word project brief with the team roster and GitHub link.
- `test_campus_event_management.py` — automated tests for registration, capacity, cancellation, promotion, summaries, and JSON persistence.

## Run tests

From the project directory, run:

```bash
python3 -m unittest -v test_campus_event_management.py
```

## Project team

| Name | Student ID |
| --- | --- |
| Shounk Das | 26MCAR0019 |
| B. Satheesh | 26MCAR0159 |
| Rajeshwari K S | 26MCAR0046 |
| Rahul S R | 26MCAR0045 |
