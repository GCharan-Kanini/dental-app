# Development tasks for US-002: Each time slot holds one appointment and reschedules move atomically

# Task - TASK-006

## Task ID
* TASK-006

## Task Title
* Enforce one active appointment per slot with cancelled and moved statuses

## Overview
* Change the stored appointment data so the database itself lets a time slot be held by at most one active appointment. Add cancelled and moved statuses so cancellation releases a slot and a reschedule atomically claims the new slot and releases the original. This protects patients from double-booked slots and lost appointments, as DR-042 requires.

## Requirement Reference
### User Story
* US-002

### Parent Epic
* EP-DATA

### Acceptance Criteria Implemented
* AC-1: Given a time slot is already held by a booked appointment, When a second appointment is booked into the same time slot, Then the second booking is refused and the slot remains held by the first appointment only
* AC-2: Given a patient's appointment holds a time slot, When the appointment is cancelled, Then the appointment status shows cancelled and the time slot can be booked by another appointment
* AC-3: Given a patient's appointment holds an original slot and the requested new slot is free, When the patient reschedules to the new slot, Then the appointment holds the new slot with status moved, and the original slot can be booked by another appointment
* AC-4: Given a patient's appointment holds an original slot and the requested new slot is already held by another appointment, When the patient tries to reschedule to that slot, Then the reschedule is refused and the appointment keeps its original slot and status

## Layer
* database

## Technology Stack
* PostgreSQL

## Implementation Plan
1. Extend the appointment status values so that cancelled and moved sit beside booked, and define which statuses count as holding a slot (booked and moved, but not cancelled).
2. Add a database-enforced uniqueness rule over the time slot that covers only appointments in a slot-holding status, so a second active appointment for the same slot is rejected by the database.
3. Provide a database-level cancel operation that sets the appointment status to cancelled, which removes it from the uniqueness rule and frees its slot for new bookings.
4. Provide a single atomic conditional database operation for rescheduling. It claims the new slot only if no active appointment holds it, moves the appointment to that slot with status moved, and releases the original slot, all in one transaction.
5. Make the reschedule operation fail with a clear refusal when the new slot is already held, with the transaction rolled back so the appointment keeps its original slot and status.
6. Migrate existing appointment rows to the new status values without changing which slots they hold, and confirm that no existing data breaks the new uniqueness rule.

## Validation Strategy
* AC-1: With a slot held by a booked appointment, inserting a second active appointment for the same slot is refused by the database, and exactly one active appointment, the first, holds that slot.
* AC-2: After cancelling an appointment that holds a slot, its stored status is cancelled, and a new appointment can then be booked into that slot successfully.
* AC-3: Rescheduling an appointment to a free slot leaves it holding the new slot with status moved, and a new appointment can then be booked into the original slot successfully.
* AC-4: Rescheduling an appointment to a slot held by another active appointment is refused. Afterwards the appointment still holds its original slot with its original status, and the other appointment is unchanged.

## Checklist
- [ ] The appointment statuses include cancelled and moved, and only booked and moved appointments hold a slot.
- [ ] The database rejects any second active appointment for an occupied time slot.
- [ ] Cancelling an appointment frees its slot for rebooking.
- [ ] A reschedule claims the new slot and releases the original in one atomic operation.
- [ ] A failed reschedule leaves the original appointment exactly as it was.
- [ ] Existing appointment data is migrated and satisfies the uniqueness rule.

## Dependencies
* N/A

## Impact
- **UI impact**: No
- **AI impact**: No

# Task - TASK-007

## Task ID
* TASK-007

## Task Title
* Refuse booking into a slot already held by an appointment

## Overview
* Changes the booking operation so it claims a time slot conditionally and refuses the booking when another active appointment already holds that slot. This keeps each slot held by at most one appointment, so a patient never arrives to find their slot double-booked.

## Requirement Reference
### User Story
* US-002

### Parent Epic
* EP-DATA

### Acceptance Criteria Implemented
* AC-1: Given a time slot is already held by a booked appointment, When a second appointment is booked into the same time slot, Then the second booking is refused and the slot remains held by the first appointment only

## Layer
* backend

## Technology Stack
* Python

## Implementation Plan
1. Change the booking operation so it claims the requested time slot only on the condition that no active appointment already holds it, relying on the one-active-appointment-per-slot rule from the dependency task.
2. When the conditional claim fails because the slot is already held, refuse the booking with a clear slot-unavailable outcome and store no new appointment.
3. Make sure a refused booking leaves the first appointment and its hold on the slot unchanged, including when two bookings for the same slot arrive at the same time.
4. Return the refusal to the caller with a message saying the slot is no longer available.

## Validation Strategy
* AC-1: Given a slot held by a booked appointment, booking a second appointment into that slot is refused with a slot-unavailable message, and no second appointment is stored.
* AC-1: After the refused second booking, the slot is still held only by the first appointment, and that appointment is unchanged.
* AC-1: When two bookings for the same free slot are submitted at the same time, exactly one succeeds and the other is refused, leaving one active appointment in the slot.

## Checklist
- [ ] Booking into a slot already held by an active appointment is refused with a slot-unavailable outcome.
- [ ] A refused booking stores no appointment and does not change the existing appointment.
- [ ] Concurrent bookings for one slot result in exactly one active appointment holding it.
- [ ] Tests for the refusal, the unchanged first appointment and the concurrent case pass.

## Dependencies
* TASK-006

## Impact
- **UI impact**: No
- **AI impact**: No

# Task - TASK-008

## Task ID
* TASK-008

## Task Title
* Cancel an appointment and release its time slot

## Overview
* Adds the backend cancellation operation that marks an appointment cancelled and frees the time slot it held. This lets another appointment book the slot, as DR-042 requires, relying on the one-active-appointment-per-slot rule delivered earlier.

## Requirement Reference
### User Story
* US-002

### Parent Epic
* EP-DATA

### Acceptance Criteria Implemented
* AC-2: Given a patient's appointment holds a time slot, When the appointment is cancelled, Then the appointment status shows cancelled and the time slot can be booked by another appointment

## Layer
* backend

## Technology Stack
* Python

## Implementation Plan
1. Add a backend cancellation operation that takes an existing appointment holding a time slot and changes its status to cancelled.
2. Make the cancellation release the slot so that, under the one-active-appointment-per-slot rule, the cancelled appointment no longer counts as holding it.
3. Perform the status change and the slot release together in one operation so the slot is never released while the appointment still shows as active.
4. Return the updated appointment with its cancelled status to the caller.

## Validation Strategy
* AC-2: Given an appointment holding a time slot, after it is cancelled the appointment's status reads cancelled.
* AC-2: Given an appointment holding a time slot, after it is cancelled a new booking of the same time slot by another appointment succeeds and that slot then holds only the new appointment.

## Checklist
- [ ] A cancelled appointment shows the cancelled status.
- [ ] A cancelled appointment no longer holds its time slot.
- [ ] Another appointment can book a slot released by cancellation.
- [ ] Tests for both AC-2 checks pass.

## Dependencies
* TASK-006

## Impact
- **UI impact**: No
- **AI impact**: No

# Task - TASK-009

## Task ID
* TASK-009

## Task Title
* Reschedule an appointment atomically to a free slot

## Overview
* This task builds the backend reschedule operation as one atomic conditional operation. When the new slot is free, it claims the new slot, releases the original slot and sets the status to moved. When the new slot is already held, it refuses and leaves the appointment unchanged. This keeps each slot held by at most one appointment and means a failed reschedule never loses a patient's appointment.

## Requirement Reference
### User Story
* US-002

### Parent Epic
* EP-DATA

### Acceptance Criteria Implemented
* AC-3: Given a patient's appointment holds an original slot and the requested new slot is free, When the patient reschedules to the new slot, Then the appointment holds the new slot with status moved, and the original slot can be booked by another appointment
* AC-4: Given a patient's appointment holds an original slot and the requested new slot is already held by another appointment, When the patient tries to reschedule to that slot, Then the reschedule is refused and the appointment keeps its original slot and status

## Layer
* backend

## Technology Stack
* Python

## Implementation Plan
1. Define the reschedule operation. It takes an existing appointment and a requested new slot, and it returns either the updated appointment or a refusal with a reason.
2. Claim the new slot conditionally, using the one-active-appointment-per-slot rule from the earlier task. The claim succeeds only when no other active appointment holds that slot.
3. Within the same atomic operation, release the original slot and set the appointment's status to moved once the claim of the new slot succeeds.
4. When the claim fails because another appointment holds the new slot, abort the whole operation so the original slot and status stay unchanged, and return a refusal that says the slot is taken.
5. Add backend tests for the successful reschedule and the refused reschedule, including two reschedules racing for the same slot.

## Validation Strategy
* AC-3: Given an appointment holding an original slot and a free new slot, after a reschedule the appointment holds the new slot with status moved, and a new booking of the original slot by another appointment succeeds.
* AC-4: Given an appointment holding an original slot and a new slot already held by another appointment, the reschedule attempt returns a refusal, and the appointment still holds its original slot with its original status.
* AC-4: When two appointments try at the same time to reschedule to the same free slot, exactly one succeeds. The other is refused and keeps its original slot and status.

## Checklist
- [ ] A reschedule to a free slot leaves the appointment on the new slot with status moved, and the original slot is free for others.
- [ ] A reschedule to a held slot is refused, and the appointment is unchanged.
- [ ] No partial state exists in which both slots or neither slot is held by the appointment.
- [ ] Tests for the success, refusal and race cases pass.

## Dependencies
* TASK-006

## Impact
- **UI impact**: No
- **AI impact**: No

# Task - TASK-010

## Task ID
* TASK-010

## Task Title
* Refuse rule-breaking reschedules before claiming a slot, keeping the original

## Overview
* This task adds a booking rule check that the reschedule runs before it claims any new slot, so a rule failure refuses the reschedule. A refusal leaves the appointment's original slot and status unchanged, building on the atomic reschedule delivered earlier. Which rules apply is still open with the owner, so the task builds only the refusal path and defines no specific rule.

## Requirement Reference
### User Story
* US-002

### Parent Epic
* EP-DATA

### Acceptance Criteria Implemented
* AC-5: Given a patient's appointment holds an original slot and the requested reschedule breaks a booking rule, When the patient tries to reschedule, Then the reschedule is refused and the appointment keeps its original slot and status

## Layer
* backend

## Technology Stack
* Python

## Implementation Plan
1. Define a booking rule check point in the reschedule flow that evaluates a set of configured rules against the requested reschedule and reports whether any rule is broken, with the set empty until the owner settles which rules apply.
2. Run the rule check before the atomic slot claim begins, so a broken rule stops the reschedule before any slot is claimed or released.
3. Return a refusal to the caller that states the reschedule broke a booking rule, and make no change to the appointment's slot or status.
4. Add tests that register a rule which always fails, attempt a reschedule, and confirm the refusal and that the original slot and status are unchanged.

## Validation Strategy
* AC-5: Given an appointment holding an original slot and a configured rule that the requested reschedule breaks, when the patient tries to reschedule, the reschedule is refused with a message saying a booking rule was broken.
* AC-5: After a reschedule refused for a broken booking rule, the appointment still holds its original slot with its original status, the requested slot stays free, and no slot claim was attempted.

## Checklist
- [ ] A reschedule that breaks any configured booking rule is refused before a slot is claimed.
- [ ] A refused reschedule leaves the appointment's original slot and status unchanged and the requested slot free.
- [ ] No specific booking rule is defined; the rule set can be filled once the owner decides which rules apply.
- [ ] Tests cover the refusal path with a test rule that always fails.

## Dependencies
* TASK-009

## Impact
- **UI impact**: No
- **AI impact**: No

# Task - TASK-011

## Task ID
* TASK-011

## Task Title
* Test concurrent slot claims and partial reschedule failure handling

## Overview
* This task adds backend tests that prove a time slot is held by at most one appointment when bookings or reschedules compete for it at the same moment. It also proves that a reschedule which fails partway leaves the appointment with exactly one slot, never both and never neither. This confirms the atomic conditional slot claim the story relies on, so patients never find a slot double-booked or an appointment lost.

## Requirement Reference
### User Story
* US-002

### Parent Epic
* EP-DATA

### Acceptance Criteria Implemented
* AC-1: Given a time slot is already held by a booked appointment, When a second appointment is booked into the same time slot, Then the second booking is refused and the slot remains held by the first appointment only
* AC-3: Given a patient's appointment holds an original slot and the requested new slot is free, When the patient reschedules to the new slot, Then the appointment holds the new slot with status moved, and the original slot can be booked by another appointment
* AC-4: Given a patient's appointment holds an original slot and the requested new slot is already held by another appointment, When the patient tries to reschedule to that slot, Then the reschedule is refused and the appointment keeps its original slot and status

## Layer
* backend

## Technology Stack
* Python

## Implementation Plan
1. Set up test fixtures with free time slots, a booked appointment holding a slot, and an appointment ready to reschedule, against a database configured like production.
2. Write a test in which a second booking targets a slot already held by an appointment, and assert that it is refused and the slot stays with the first appointment.
3. Write a concurrency test in which two bookings, and separately two reschedules, try to claim the same free slot at the same moment, and assert that exactly one succeeds and the other is refused.
4. Write a test in which a reschedule moves to a free slot, and assert that the appointment holds the new slot with status moved and that another appointment can then book the original slot.
5. Write a test in which a reschedule targets a slot held by another appointment, and assert that it is refused and the appointment keeps its original slot and status.
6. Write a test that injects a failure partway through a reschedule, and assert that afterwards the appointment holds its original slot only, the new slot stays free, and the status is unchanged.

## Validation Strategy
* AC-1: Given a slot held by a booked appointment, when a second appointment is booked into it, the booking is refused and the slot is held only by the first appointment.
* AC-1: When two bookings claim the same free slot concurrently, exactly one booking succeeds, the other is refused, and the slot is held by exactly one appointment.
* AC-3: Given an appointment on an original slot and a free new slot, after rescheduling the appointment holds the new slot with status moved, and a new booking into the original slot succeeds.
* AC-3: When two reschedules target the same free slot concurrently, exactly one appointment ends up holding it, and the losing appointment keeps its original slot.
* AC-4: Given the new slot is held by another appointment, the reschedule is refused, and the appointment keeps its original slot and status while the other appointment keeps its slot.
* AC-4: When a reschedule fails partway, the appointment holds exactly its original slot, never both slots and never neither, and its status is unchanged.

## Checklist
- [ ] Tests for AC-1, AC-3 and AC-4 exist and pass.
- [ ] Concurrent claim tests show that only one claimant wins a contested slot.
- [ ] Partial-failure tests show that no appointment ends with both slots or with no slot.
- [ ] The tests run repeatably in the backend test suite.

## Dependencies
* TASK-007
* TASK-009

## Impact
- **UI impact**: No
- **AI impact**: No

# Task - TASK-012

## Task ID
* TASK-012

## Task Title
* Test slot release on cancellation and refusal of rule-breaking reschedules

## Overview
* This task adds backend tests proving that cancelling an appointment releases its time slot so another appointment can book or reschedule into it. It also tests that a reschedule refused by the booking rule check leaves the original appointment's slot and status unchanged. Together these confirm the slot guarantees of DR-042 hold for cancellation and refused reschedules.

## Requirement Reference
### User Story
* US-002

### Parent Epic
* EP-DATA

### Acceptance Criteria Implemented
* AC-2: Given a patient's appointment holds a time slot, When the appointment is cancelled, Then the appointment status shows cancelled and the time slot can be booked by another appointment
* AC-5: Given a patient's appointment holds an original slot and the requested reschedule breaks a booking rule, When the patient tries to reschedule, Then the reschedule is refused and the appointment keeps its original slot and status

## Layer
* backend

## Technology Stack
* Python

## Implementation Plan
1. Set up test fixtures with a patient appointment holding a time slot, plus a second patient able to book or reschedule.
2. Write a test that cancels the appointment and asserts its status is cancelled and its time slot is no longer held.
3. Write tests that, after the cancellation, book a new appointment into the released slot and reschedule another appointment into it, asserting both succeed and the slot is held by exactly one appointment.
4. Write a test that requests a reschedule breaking a booking rule and asserts it is refused, the appointment keeps its original slot and status, and the requested slot stays unclaimed.
5. Run the tests and confirm they pass against the cancellation, reschedule and rule refusal behaviour from the dependency tasks.

## Validation Strategy
* AC-2: Given an appointment holding a time slot, when it is cancelled, the appointment status reads cancelled and the slot is no longer held by it.
* AC-2: After the cancellation, a new booking for that slot succeeds and the slot is held by exactly one appointment, the new one.
* AC-2: After the cancellation, rescheduling a different appointment into the released slot succeeds and that appointment now holds the slot.
* AC-5: Given an appointment with an original slot, a reschedule that breaks a booking rule is refused, and the appointment still holds its original slot with its status unchanged.
* AC-5: After the refused reschedule, the requested slot is not held by the appointment, and no other change to the original appointment is stored.

## Checklist
- [ ] Tests show that a cancelled appointment reads as cancelled and its slot is released.
- [ ] Tests show that a released slot can be taken by a new booking and by a reschedule.
- [ ] Tests show that a rule-breaking reschedule is refused and leaves the original slot and status in place.
- [ ] All new tests pass.

## Dependencies
* TASK-008
* TASK-009
* TASK-010

## Impact
- **UI impact**: No
- **AI impact**: No

## Tasks

| Task ID | Title | Layer | Status |
|---|---|---|---|
| TASK-006 | Enforce one active appointment per slot with cancelled and moved statuses | database | passed |
| TASK-007 | Refuse booking into a slot already held by an appointment | backend | passed |
| TASK-008 | Cancel an appointment and release its time slot | backend | passed |
| TASK-009 | Reschedule an appointment atomically to a free slot | backend | passed |
| TASK-010 | Refuse rule-breaking reschedules before claiming a slot, keeping the original | backend | passed |
| TASK-011 | Test concurrent slot claims and partial reschedule failure handling | backend | passed |
| TASK-012 | Test slot release on cancellation and refusal of rule-breaking reschedules | backend | passed |

## Acceptance criteria

| Acceptance criterion | Implemented by | Verified by |
|---|---|---|
| AC-1 | TASK-006, TASK-007, TASK-011 | TASK-006, TASK-007, TASK-011 |
| AC-2 | TASK-006, TASK-008, TASK-012 | TASK-006, TASK-008, TASK-012 |
| AC-3 | TASK-006, TASK-009, TASK-011 | TASK-006, TASK-009, TASK-011 |
| AC-4 | TASK-006, TASK-009, TASK-011 | TASK-006, TASK-009, TASK-011 |
| AC-5 | TASK-010, TASK-012 | TASK-010, TASK-012 |

## Not verified

Every acceptance criterion is verified.

## Delivery order

1. TASK-006
2. TASK-007, TASK-008, TASK-009
3. TASK-010, TASK-011
4. TASK-012

## Interface contract

Tests start from the exported functions below.

- Function: `class SlotUnavailableError(Exception)` in app/appointments/errors.py
- Function: `class BookingRuleViolationError(Exception)` in app/appointments/errors.py
- Function: `def book_appointment(patient_id: UUID, slot_id: UUID) -> Appointment` in app/appointments/service.py
- Function: `def cancel_appointment(appointment_id: UUID) -> Appointment` in app/appointments/service.py
- Function: `def reschedule_appointment(appointment_id: UUID, new_slot_id: UUID) -> Appointment` in app/appointments/service.py
- Function: `def register_booking_rule(rule: Callable[[Appointment, UUID], bool]) -> None` in app/appointments/rules.py
- Function: `def clear_booking_rules() -> None` in app/appointments/rules.py

## Dropped

None.

## Unresolved ids

None.

## Likely duplicates (advisory)

None.
