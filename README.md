Name: Aspa Eldrian

Section: BSIT WMT 4-2 

Original Starter Link: [https://github.com/Jackson-Soriano/f1-elec4-stack-simulator-starter.git](https://github.com/Jackson-Soriano/f1-elec4-stack-simulator-starter.git)

Description: An introductory reading and setup activity exploring how Python and Flask connect to HTML, CSS, Bootstrap, JavaScript, and jQuery for a Stack Simulator.

---

# Flask Stack and Queue Simulators

Two separate Flask applications demonstrating Python classes, POST forms,
session storage, flash messages, and Jinja template inheritance.

## Run on Windows (PowerShell)

From the repository root, create a virtual environment with `python -m venv venv`, then install dependencies:

```powershell
.\venv\Scripts\python.exe -m pip install -r requirements.txt
```

Run the stack:

```powershell
.\venv\Scripts\python.exe app.py
```

Open http://127.0.0.1:5000. In a second terminal, run the queue:

```powershell
.\venv\Scripts\python.exe queue-simulator\app.py
```

Open http://127.0.0.1:5001. Stop each server with Ctrl+C.
If recreating the environment, run `python -m venv venv` first.

## How the code works

- `stack_model.py`: `append(value)` adds at the top, `pop()` removes the last
  element, and `items[-1]` peeks. The page reverses the list to show Top first.
- `queue-simulator/queue_model.py`: `append(value)` adds at the rear,
  `pop(0)` removes exactly one front element, and `items[0]` peeks.
  The page displays the original list order, Front to Rear (top to bottom).
- Each `app.py` restores its Python object from the session, calls its methods,
  saves the updated lists, and redirects to the page. Refresh does not repeat
  the operation. Each app has a separate session cookie name.
- Each `templates/index.html` uses Jinja loops to show active and removed items.
  Peek highlights only `loop.first`, so duplicate values work correctly.
- Clear empties both the active collection and removal history.

These are small classroom demos using Flask's signed cookie sessions. State is
per browser, intended for short lists, and resets when the server restarts
unless a persistent `SECRET_KEY` environment variable is configured. Session
contents are signed, not encrypted.

## Test

```powershell
.\venv\Scripts\python.exe -m unittest -v
```

Also check the forms in your browser:

| Queue action | Expected result |
| --- | --- |
| Enqueue 100, 200, 300 | Front 100; Rear 300 |
| Peek | Only 100 highlighted; no removal |
| Dequeue | Removed 100; Front 200 |
| Enqueue 400 | Order 200, 300, 400 |
| Dequeue | Removed 200; Front 300 |
| Clear | Queue and removed history empty |
| Dequeue or Peek when empty | Message displayed |
| Enqueue blank or spaces | Message; nothing added |
| Enqueue 100, 100, 200; Dequeue | One 100 remains before 200 |

For the stack, Push 100, 200, 300; Peek must highlight 300 and Pop must
remove 300. Clear must empty both areas.

## Assignment progress and submission

Week 12 completes the original Stack starter in the repository root. Week 13
adds the independent FIFO application in `queue-simulator/`.
Both keep the starter limits: 24 characters per value, 20 active items,
and the 20 most recently removed values.

Test both applications in your browser before committing. Commit the Stack
changes first with `Complete Flask stack simulator`, then add the queue and
tests with `Implement Flask queue simulator`. Push to the existing origin.
Preserve the Week 11 commits; do not initialize a replacement repository.

Submit the public repository link, a GitHub commit-history screenshot, and a
public or unlisted 1–2 minute YouTube demonstration showing both applications.
Verify the instructor can access both links before turning in on MS Teams.
