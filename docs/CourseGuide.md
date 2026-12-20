# Study guide

Read the code in this order. The references below identify the topic in the supplied SW material. The exact project code is specific to Campus Hub.

| Topic | Course material | Example to trace |
|---|---|---|
| HTML forms and GitHub | Lab 3 | src/templates/login.html |
| Flask and Jinja | Lab 4 | Login form to auth_controller.py |
| Use cases | Lab 5 | Student requests a place in an event |
| MVC and sequence diagrams | Lecture 6 and Lab 6 | Events page, controller and model |
| Blueprints | Labs 7 and 8 | src/app.py registers each group of routes |
| Data access | Lab 8 | registration_repository.py checks capacity and stores a booking |
| Unit and integration tests | Lectures 9 and 10 | tests/test_workflows.py |
| GitHub Actions | Lecture 11 | .github/workflows/ |
| Docker | Lecture 12 | Dockerfile and docker-compose.yml |
| Strategy | Lecture 8 | notification_strategy.py chooses which events to show |
| Factory and Adapter | Project brief, section 1B and 1D | create_app selects settings. TicketAdapter reads and writes QR images. |

## Trace a registration

1. The student selects Register in event_details.html.
2. The registration controller reads the signed-in account and the event ID.
3. The repository checks that the event is approved, has not started and has room.
4. A successful booking gets a ticket. The image is generated when the browser requests it.
5. The manager checks the image. Only an active ticket for that event can record attendance.

## Supporting tools

QR image creation and recognition use qrcode, Pillow and zxing-cpp.
Email recovery uses signed links, password hashes and SMTP. The test suite uses mock objects and a temporary MySQL database.
These tools support the project requirements. They are not presented as examples copied from the lectures.
