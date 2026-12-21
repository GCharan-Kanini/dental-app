# Development tasks for US-007: Response links work once and only for their own appointment

# Task - TASK-037

## Task ID
* TASK-037

## Task Title
* Store signed response links tied to their reminder and appointment

## Overview
* Adds a stored record for each signed response link. The record holds the link value, the reminder and appointment it was sent for, and a used marker. Constraints keep link values unique and tie each link to exactly one existing reminder and appointment, so a response can be checked as known, unused and for the right appointment before any appointment changes.

## Requirement Reference
### User Story
* US-007

### Parent Epic
* EP-DATA

### Acceptance Criteria Implemented
* AC-1: Given a reminder has been sent to a patient for an appointment with a signed response link, When the patient's response arrives through that link, Then the stored link record shows the reminder and appointment it was sent for, and the response is accepted for that appointment
* AC-3: Given no signed response link with the given value has been stored, When a response arrives through that unknown link, Then the response is rejected and no appointment's status or time slot changes
* AC-4: Given a stored response link is tied to one appointment, When a response arrives through that link for a different appointment, Then the response is rejected and neither appointment's status or time slot changes

## Layer
* database

## Technology Stack
* PostgreSQL

## Implementation Plan
1. Define a response link record holding the signed link value, a reference to the reminder it was sent with, a reference to the appointment it acts on, and a used marker that starts as unused with the time it was used.
2. Add a uniqueness constraint on the link value so no two stored links share a value and a lookup by value returns at most one link.
3. Add required references with integrity constraints from each link to an existing reminder and an existing appointment, so a link cannot exist without both or point at a missing one.
4. Add a lookup by link value that returns the tied reminder and appointment and the used marker. A missing value returns no record.
5. Add a conditional update that marks a link used only when it is unused and tied to the given appointment. It reports whether a row changed, so an unknown or mismatched link changes nothing.

## Validation Strategy
* AC-1: After a link is stored for a sent reminder and its appointment, looking up the link by its value returns that reminder and that appointment. Marking it used for that same appointment succeeds and sets the used marker.
* AC-3: Looking up a link value that was never stored returns no record. Attempting to mark that value used changes no row, and the status and time slot of every appointment stay unchanged.
* AC-4: For a link stored for appointment A, attempting to mark it used for appointment B changes no row, and the status and time slots of both A and B stay unchanged.

## Checklist
- [ ] Every stored response link has a unique value and references exactly one existing reminder and one existing appointment.
- [ ] Inserting a link with a duplicate value or a missing reminder or appointment is refused by the database.
- [ ] A link can be looked up by value to get its reminder, appointment and used state.
- [ ] A link can be marked used only once and only for its own appointment.

## Dependencies
* N/A

## Impact
- **UI impact**: No
- **AI impact**: No

# Task - TASK-038

## Task ID
* TASK-038

## Task Title
* Record each response link with its reminder and appointment when sent

## Overview
* When a reminder carrying a signed response link is sent, the backend records that link against the reminder and appointment it was sent for, marked as unused. A response that arrives through that link is then matched to the record and accepted for that appointment. This gives every response a trusted, stored origin, as DR-041 requires.

## Requirement Reference
### User Story
* US-007

### Parent Epic
* EP-DATA

### Acceptance Criteria Implemented
* AC-1: Given a reminder has been sent to a patient for an appointment with a signed response link, When the patient's response arrives through that link, Then the stored link record shows the reminder and appointment it was sent for, and the response is accepted for that appointment

## Layer
* backend

## Technology Stack
* Python

## Implementation Plan
1. At the point where the backend sends a reminder with a signed response link, create a link record through the storage delivered by the earlier link-storage task. The record names the reminder and the appointment and is marked unused.
2. Make sure a reminder with a response link is only treated as sent once its link record is stored, so no sent link lacks a record.
3. When a response arrives through a link, look up the stored link record and confirm it names the reminder and appointment the response is for.
4. Accept the response for the appointment named in the matching link record, and leave the record available to show which reminder and appointment it was sent for.

## Validation Strategy
* AC-1: Given a reminder has been sent to a patient for an appointment with a signed response link, the stored link record names that reminder and that appointment and is marked unused.
* AC-1: When the patient's response arrives through that link, the response is accepted and applied to the appointment named in the link record. The link record still shows the reminder and appointment it was sent for.

## Checklist
- [ ] Every reminder sent with a signed response link has a stored link record naming its reminder and appointment.
- [ ] A newly sent link is recorded as unused.
- [ ] A response arriving through a recorded link is accepted for the appointment that link was sent for.
- [ ] Tests for both AC-1 checks pass.

## Dependencies
* TASK-037

## Impact
- **UI impact**: No
- **AI impact**: No

# Task - TASK-039

## Task ID
* TASK-039

## Task Title
* Validate incoming response links and accept or reject the response

## Overview
* This task adds backend handling for a patient's reply that arrives through a signed response link. The handler looks up the stored link by its value and checks which appointment it is tied to. A matching response is accepted for that appointment; an unknown link, or a link used for a different appointment, is rejected without changing any appointment. This stops a forged or misdirected link from altering a patient's booking.

## Requirement Reference
### User Story
* US-007

### Parent Epic
* EP-DATA

### Acceptance Criteria Implemented
* AC-1: Given a reminder has been sent to a patient for an appointment with a signed response link, When the patient's response arrives through that link, Then the stored link record shows the reminder and appointment it was sent for, and the response is accepted for that appointment
* AC-3: Given no signed response link with the given value has been stored, When a response arrives through that unknown link, Then the response is rejected and no appointment's status or time slot changes
* AC-4: Given a stored response link is tied to one appointment, When a response arrives through that link for a different appointment, Then the response is rejected and neither appointment's status or time slot changes

## Layer
* backend

## Technology Stack
* Python

## Implementation Plan
1. Receive an incoming response with its link value and the appointment it targets, and look up the stored link record by that value.
2. When no stored link matches the value, reject the response and leave every appointment's status and time slot unchanged.
3. When the stored link is tied to an appointment other than the one the response targets, reject the response and change neither appointment.
4. When the stored link matches and is tied to the targeted appointment, accept the response for that appointment, using the reminder and appointment recorded on the link.
5. Return a clear accepted or rejected outcome to the caller for each response.

## Validation Strategy
* AC-1: Set up a reminder sent with a stored signed link for an appointment. When a response arrives through that link for that appointment, the link record shows that reminder and appointment, and the response is accepted for that appointment.
* AC-3: When a response arrives with a link value that was never stored, it is rejected, and no appointment's status or time slot differs from before.
* AC-4: Take a stored link tied to appointment A. When a response arrives through that link targeting appointment B, it is rejected, and the status and time slot of both A and B are unchanged.

## Checklist
- [ ] Responses through a known link for its own appointment are accepted for that appointment.
- [ ] Responses through unknown links are rejected without changing any appointment.
- [ ] Responses through a link tied to a different appointment are rejected and neither appointment changes.
- [ ] Each response gets an explicit accepted or rejected outcome.

## Dependencies
* TASK-037

## Impact
- **UI impact**: No
- **AI impact**: No

# Task - TASK-040

## Task ID
* TASK-040

## Task Title
* Claim response links atomically so each link is used only once

## Overview
* This task makes accepting a patient response claim its signed link and mark it used in the same atomic step that changes the appointment. A repeated or concurrent submission through an already used link is then rejected and leaves the appointment's status and time slot unchanged. This enforces the single-use rule of DR-041 on top of the link validation delivered by TASK-039.

## Requirement Reference
### User Story
* US-007

### Parent Epic
* EP-DATA

### Acceptance Criteria Implemented
* AC-2: Given a response link has already been used once to respond to its appointment, When a second response arrives through the same link, Then the response is rejected and the appointment's status and time slot are the same as before the second response

## Layer
* backend

## Technology Stack
* Python

## Implementation Plan
1. Extend the response acceptance flow from TASK-039 so that, after a link passes validation, claiming the link as used and applying the appointment's status or time slot change happen together in one atomic transaction that either fully commits or fully rolls back.
2. Make the claim conditional on the link still being unused at the moment of claiming, so that of several concurrent submissions through the same link exactly one succeeds.
3. When the claim finds the link already used, reject the response with an already-used outcome and leave the appointment untouched.
4. Record the time the link was claimed and the response it accepted, so a later attempt can be identified as a repeat.

## Validation Strategy
* AC-2: Given a link that has already been used once to respond to its appointment, when a second response arrives through the same link, the second response is rejected and the appointment's status and time slot equal their values before the second response.
* AC-2: Given an unused link, when two responses through that link are submitted at the same time, exactly one is accepted, the other is rejected as already used, and the appointment reflects only the accepted response.

## Checklist
- [ ] A response link can be claimed only once, and claiming it is atomic with the appointment change.
- [ ] Repeated and concurrent submissions through a used link are rejected without changing the appointment's status or time slot.
- [ ] Automated tests cover the repeated-use case and the concurrent-use case.

## Dependencies
* TASK-039

## Impact
- **UI impact**: No
- **AI impact**: No

# Task - TASK-041

## Task ID
* TASK-041

## Task Title
* Test response link acceptance, single use and every rejection case

## Overview
* Adds automated backend tests for the response link behaviour built by the earlier tasks. They show that a valid link is stored with its reminder and appointment and accepted for that appointment. They also show that reused, concurrent duplicate, unknown and mismatched links are rejected without changing any appointment's status or time slot.

## Requirement Reference
### User Story
* US-007

### Parent Epic
* EP-DATA

### Acceptance Criteria Implemented
* AC-1: Given a reminder has been sent to a patient for an appointment with a signed response link, When the patient's response arrives through that link, Then the stored link record shows the reminder and appointment it was sent for, and the response is accepted for that appointment
* AC-2: Given a response link has already been used once to respond to its appointment, When a second response arrives through the same link, Then the response is rejected and the appointment's status and time slot are the same as before the second response
* AC-3: Given no signed response link with the given value has been stored, When a response arrives through that unknown link, Then the response is rejected and no appointment's status or time slot changes
* AC-4: Given a stored response link is tied to one appointment, When a response arrives through that link for a different appointment, Then the response is rejected and neither appointment's status or time slot changes

## Layer
* backend

## Technology Stack
* Python

## Implementation Plan
1. Set up shared test fixtures that create patients, appointments with known status and time slot, and sent reminders, each with a signed response link recorded for it.
2. Write a test that sends a response through a valid link and asserts two things: the stored link record names the reminder and appointment it was sent for, and the response is accepted for that appointment.
3. Write a test that uses a link once, then sends a second response through the same link. It asserts the second response is rejected and the appointment's status and time slot match their values from before the second response.
4. Write a concurrency test that sends two simultaneous responses through the same unused link. It asserts exactly one is accepted, the other is rejected, and the appointment changes only once.
5. Write a test that sends a response with a link value that was never stored. It asserts the response is rejected and no appointment's status or time slot changes.
6. Write a test that sends a response through a link tied to one appointment but aimed at a different appointment. It asserts the response is rejected and neither appointment's status or time slot changes.
7. Run the full suite and confirm every test passes against the link storage, validation and claiming behaviour.

## Validation Strategy
* AC-1: After a reminder with a signed link is sent and a response arrives through that link, the stored link record holds that reminder and appointment, and the response is accepted for that appointment.
* AC-2: After a link has been used once, a second response through it is rejected, and the appointment's status and time slot equal their values from before the second response.
* AC-2: When two responses through the same unused link arrive at the same time, exactly one is accepted and the other is rejected, and the appointment's state reflects only the accepted response.
* AC-3: A response through a link value that was never stored is rejected, and every appointment's status and time slot are unchanged.
* AC-4: A response through a link tied to appointment A that targets appointment B is rejected, and the status and time slot of both appointments are unchanged.

## Checklist
- [ ] Automated tests exist for valid acceptance, reuse, concurrent duplicate use, unknown links and mismatched links.
- [ ] Every rejection test asserts that no appointment's status or time slot changed.
- [ ] The concurrency test shows a link is accepted at most once.
- [ ] All tests pass in the backend test run.

## Dependencies
* TASK-038
* TASK-039
* TASK-040

## Impact
- **UI impact**: No
- **AI impact**: No

## Tasks

| Task ID | Title | Layer | Status |
|---|---|---|---|
| TASK-037 | Store signed response links tied to their reminder and appointment | database | passed |
| TASK-038 | Record each response link with its reminder and appointment when sent | backend | passed |
| TASK-039 | Validate incoming response links and accept or reject the response | backend | passed |
| TASK-040 | Claim response links atomically so each link is used only once | backend | passed |
| TASK-041 | Test response link acceptance, single use and every rejection case | backend | passed |

## Acceptance criteria

| Acceptance criterion | Implemented by | Verified by |
|---|---|---|
| AC-1 | TASK-037, TASK-038, TASK-039, TASK-041 | TASK-037, TASK-038, TASK-039, TASK-041 |
| AC-2 | TASK-040, TASK-041 | TASK-040, TASK-041 |
| AC-3 | TASK-037, TASK-039, TASK-041 | TASK-037, TASK-039, TASK-041 |
| AC-4 | TASK-037, TASK-039, TASK-041 | TASK-037, TASK-039, TASK-041 |

## Not verified

Every acceptance criterion is verified.

## Delivery order

1. TASK-037
2. TASK-038, TASK-039
3. TASK-040
4. TASK-041

## Interface contract

Tests start from the exported functions below.

- Function: `def record_response_link(reminder_id: int, appointment_id: int, link_value: str) -> ResponseLink` in backend/reminders/response_links.py
- Function: `def find_response_link(link_value: str) -> ResponseLink | None` in backend/reminders/response_links.py
- Function: `def handle_response(link_value: str, appointment_id: int, response: PatientResponse) -> ResponseOutcome` in backend/reminders/response_links.py

## Dropped

None.

## Unresolved ids

None.

## Likely duplicates (advisory)

None.
