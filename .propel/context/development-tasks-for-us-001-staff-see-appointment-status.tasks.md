# Development tasks for US-001: Staff see appointment status changes made from reminder responses

# Task - TASK-001

## Task ID
* TASK-001

## Task Title
* Store appointments with patient, time slot and allowed status values

## Overview
* Defines the stored appointment record holding its patient, time slot and status, with status limited to booked, confirmed, cancelled or moved. This gives the existing booking records one place where each appointment and every status change from a reminder response is kept, so staff see the current status without checking elsewhere.

## Requirement Reference
### User Story
* US-001

### Parent Epic
* EP-DATA

### Acceptance Criteria Implemented
* AC-1: Given an appointment has been booked for a patient in a time slot, When a clinic staff member opens that appointment in the existing booking records, Then the record shows the patient, the time slot and the status booked
* AC-2: Given a booked appointment has a reminder sent to the patient, When the patient confirms the appointment through the reminder response, Then the existing booking records show the appointment's status as confirmed
* AC-3: Given a booked appointment has a reminder sent to the patient, When the patient cancels the appointment through the reminder response, Then the existing booking records show the appointment's status as cancelled
* AC-4: Given a booked appointment has a reminder sent to the patient, When the patient moves the appointment to another time slot through the reminder response, Then the existing booking records show the appointment's status as moved

## Layer
* database

## Technology Stack
* PostgreSQL

## Implementation Plan
1. Define the stored appointment structure so each record holds a reference to its patient, its time slot and its status, with patient, time slot and status all required.
2. Restrict the status to the four allowed values booked, confirmed, cancelled and moved, so the store rejects any other value.
3. Make a newly stored appointment take the status booked when no other status is given.
4. Allow an existing appointment's status to be updated in place to confirmed, cancelled or moved, so a reminder response changes the same record the booking records read, and a move also updates its time slot.
5. Add the schema change as a versioned migration that applies cleanly to an empty database and to one already holding booking records.

## Validation Strategy
* AC-1: After storing an appointment for a patient in a time slot with no status given, reading that appointment returns the same patient, the same time slot and the status booked.
* AC-1: Storing an appointment with a status outside booked, confirmed, cancelled or moved is refused and no record is stored.
* AC-2: After updating a booked appointment's status to confirmed, reading that same appointment returns the status confirmed and the same patient and time slot.
* AC-3: After updating a booked appointment's status to cancelled, reading that same appointment returns the status cancelled.
* AC-4: After updating a booked appointment to another time slot with status moved, reading that same appointment returns the status moved and the new time slot.

## Checklist
- [ ] Every stored appointment holds a patient, a time slot and a status.
- [ ] The store accepts only booked, confirmed, cancelled or moved as status values.
- [ ] New appointments default to booked.
- [ ] Status changes update the existing appointment record that the booking records read.
- [ ] The migration applies cleanly and all verification checks pass.

## Dependencies
* N/A

## Impact
- **UI impact**: No
- **AI impact**: No

# Task - TASK-002

## Task ID
* TASK-002

## Task Title
* Preserve existing appointments when applying the appointment shape change

## Overview
* This task applies the appointment shape change from the earlier storage task to appointments that were stored before reminders existed. Each existing appointment keeps its patient, time slot and status exactly as before, so staff still see it unchanged in the booking records they already use.

## Requirement Reference
### User Story
* US-001

### Parent Epic
* EP-DATA

### Acceptance Criteria Implemented
* AC-1: Given an appointment has been booked for a patient in a time slot, When a clinic staff member opens that appointment in the existing booking records, Then the record shows the patient, the time slot and the status booked

## Layer
* database

## Technology Stack
* PostgreSQL

## Implementation Plan
1. Take a count and a snapshot of every existing appointment's patient, time slot and status before any change is applied.
2. Write the data change that moves existing appointments into the new appointment shape, mapping each one's current status to the allowed status value booked without altering its patient or time slot.
3. Make the data change safe to run more than once, so a second run leaves already migrated appointments untouched.
4. Provide a reverse step that returns appointments to their earlier shape with the same patient, time slot and status if the change must be rolled back.
5. Compare the appointments after the change against the snapshot and confirm the count and every patient, time slot and status value match.

## Validation Strategy
* AC-1: Given an appointment booked for a patient in a time slot before the change, after the data change runs, reading that appointment returns the same patient, the same time slot and the status booked.
* AC-1: After the data change runs, the number of stored appointments equals the number before it, and no appointment has a different patient or time slot than in the snapshot.
* AC-1: Running the data change a second time leaves every appointment's patient, time slot and status identical to the result of the first run.

## Checklist
- [ ] Every appointment stored before reminders exists in the new shape with its original patient, time slot and status.
- [ ] No appointment was lost or duplicated by the data change.
- [ ] The data change can be repeated without altering migrated appointments.
- [ ] The data change can be reversed without losing any appointment data.

## Dependencies
* TASK-001

## Impact
- **UI impact**: No
- **AI impact**: No

# Task - TASK-003

## Task ID
* TASK-003

## Task Title
* Apply confirm, cancel and move reminder responses to appointment status

## Overview
* This task adds the backend rule that turns a patient's reminder response into a status change on the stored appointment: confirm sets confirmed, cancel sets cancelled and move sets moved. Every change is written to the existing booking records, so clinic staff see the current status without checking anywhere else. How the new time slot of a moved appointment is recorded stays open until the owner answers.

## Requirement Reference
### User Story
* US-001

### Parent Epic
* EP-DATA

### Acceptance Criteria Implemented
* AC-2: Given a booked appointment has a reminder sent to the patient, When the patient confirms the appointment through the reminder response, Then the existing booking records show the appointment's status as confirmed
* AC-3: Given a booked appointment has a reminder sent to the patient, When the patient cancels the appointment through the reminder response, Then the existing booking records show the appointment's status as cancelled
* AC-4: Given a booked appointment has a reminder sent to the patient, When the patient moves the appointment to another time slot through the reminder response, Then the existing booking records show the appointment's status as moved

## Layer
* backend

## Technology Stack
* Python

## Implementation Plan
1. Define the backend handling of a reminder response for a booked appointment that has a reminder sent, recognising the three response types confirm, cancel and move.
2. Map a confirm response to the confirmed status and write it to the appointment's existing booking record.
3. Map a cancel response to the cancelled status and write it to the appointment's existing booking record.
4. Map a move response to the moved status and write it to the appointment's existing booking record, leaving how the new time slot is recorded to the owner's later answer.
5. Add tests for each response type that start from a booked appointment with a reminder sent and check the status shown in the booking records afterwards.

## Validation Strategy
* AC-2: Given a booked appointment with a reminder sent, after a confirm reminder response is applied, the appointment's status in the booking records is confirmed.
* AC-3: Given a booked appointment with a reminder sent, after a cancel reminder response is applied, the appointment's status in the booking records is cancelled.
* AC-4: Given a booked appointment with a reminder sent, after a move reminder response is applied, the appointment's status in the booking records is moved.

## Checklist
- [ ] A confirm reminder response leaves the appointment with the confirmed status in the existing booking records.
- [ ] A cancel reminder response leaves the appointment with the cancelled status in the existing booking records.
- [ ] A move reminder response leaves the appointment with the moved status in the existing booking records.
- [ ] Tests for all three response types pass.
- [ ] How the new time slot of a moved appointment is recorded is still marked as open for the owner.

## Dependencies
* TASK-001

## Impact
- **UI impact**: No
- **AI impact**: No

# Task - TASK-004

## Task ID
* TASK-004

## Task Title
* Write every reminder status change to the existing booking records

## Overview
* Make each booked appointment, with its patient, time slot and status, and every status change made from a reminder response reach the existing booking records clinic staff already use. Staff then see whether an appointment is booked, confirmed, cancelled or moved without checking any other screen or record. The work keeps the target behind one boundary, because the owner has not decided whether those records are this system's own data or a separate booking system.

## Requirement Reference
### User Story
* US-001

### Parent Epic
* EP-DATA

### Acceptance Criteria Implemented
* AC-1: Given an appointment has been booked for a patient in a time slot, When a clinic staff member opens that appointment in the existing booking records, Then the record shows the patient, the time slot and the status booked
* AC-5: Given an appointment's status has been changed from a reminder response, When a clinic staff member views the booking records, Then the change is visible without the staff member using any screen or record other than the existing booking records

## Layer
* backend

## Technology Stack
* Python

## Implementation Plan
1. Define one backend boundary for writing to the existing booking records. It carries the appointment's patient, time slot and status, and the status is limited to booked, confirmed, cancelled or moved.
2. When an appointment is booked, write its record through that boundary with its patient, time slot and the status booked.
3. Subscribe to the status changes that the reminder response handling from the earlier task applies. Write each change through the boundary to the matching appointment in the existing booking records.
4. Treat a status change as complete only after the write to the existing booking records succeeds. When the write fails, retry it and log the failure, so that no change is held only outside the booking records.
5. Keep the boundary independent of whether the booking records are this system's own store or a separate booking system, so the owner's later decision changes only the boundary's implementation.

## Validation Strategy
* AC-1: After an appointment is booked for a patient in a time slot, reading that appointment from the existing booking records returns the same patient, the same time slot and the status booked.
* AC-5: After a reminder response confirms, cancels or moves an appointment, reading the existing booking records returns the new status for that appointment, with no other record or store needed to see the change.
* AC-5: When the first write of a reminder status change to the booking records fails, the change is retried and the booking records end up holding the new status. The change is never reported as applied while missing from them.

## Checklist
- [ ] Every booked appointment appears in the existing booking records with its patient, time slot and status.
- [ ] Every status change from a reminder response is written to the existing booking records.
- [ ] No reminder status change exists only outside the existing booking records.
- [ ] Status values are limited to booked, confirmed, cancelled and moved.
- [ ] The write target sits behind one boundary that works whether the records are internal or a separate booking system.

## Dependencies
* TASK-003

## Impact
- **UI impact**: No
- **AI impact**: No

# Task - TASK-005

## Task ID
* TASK-005

## Task Title
* Verify appointment storage and reminder status changes in booking records

## Overview
* This task adds backend tests showing that a booked appointment is stored with its patient, time slot and status booked. The tests also show that confirm, cancel and move reminder responses change the status to confirmed, cancelled and moved in the existing booking records. This confirms that staff see every change in the records they already use, building on the storage and status-change work already delivered.

## Requirement Reference
### User Story
* US-001

### Parent Epic
* EP-DATA

### Acceptance Criteria Implemented
* AC-1: Given an appointment has been booked for a patient in a time slot, When a clinic staff member opens that appointment in the existing booking records, Then the record shows the patient, the time slot and the status booked
* AC-2: Given a booked appointment has a reminder sent to the patient, When the patient confirms the appointment through the reminder response, Then the existing booking records show the appointment's status as confirmed
* AC-3: Given a booked appointment has a reminder sent to the patient, When the patient cancels the appointment through the reminder response, Then the existing booking records show the appointment's status as cancelled
* AC-4: Given a booked appointment has a reminder sent to the patient, When the patient moves the appointment to another time slot through the reminder response, Then the existing booking records show the appointment's status as moved
* AC-5: Given an appointment's status has been changed from a reminder response, When a clinic staff member views the booking records, Then the change is visible without the staff member using any screen or record other than the existing booking records

## Layer
* backend

## Technology Stack
* Python

## Implementation Plan
1. Set up test fixtures that create a patient, a time slot and a booked appointment through the existing booking flow, and record a reminder as sent for it.
2. Add a test that reads the appointment from the existing booking records and asserts the patient, the time slot and the status booked.
3. Add tests that apply a confirm, a cancel and a move reminder response to separate booked appointments, then assert the status read from the existing booking records is confirmed, cancelled and moved.
4. Add a test that, after a reminder status change, reads only the existing booking records and asserts the changed status is present there with no other record or source consulted.
5. Run the full test set and confirm each acceptance criterion maps to at least one passing test.

## Validation Strategy
* AC-1: After an appointment is booked for a patient in a time slot, reading it from the existing booking records returns that patient, that time slot and the status booked.
* AC-2: After a reminder is sent for a booked appointment and the patient's confirm response is applied, the existing booking records return the appointment's status as confirmed.
* AC-3: After a reminder is sent for a booked appointment and the patient's cancel response is applied, the existing booking records return the appointment's status as cancelled.
* AC-4: After a reminder is sent for a booked appointment and the patient's move response to another time slot is applied, the existing booking records return the appointment's status as moved.
* AC-5: After a status change from a reminder response, a query of the existing booking records alone returns the changed status, with no other record or store needed to see it.

## Checklist
- [ ] Each of AC-1 to AC-5 has at least one automated backend test.
- [ ] The tests show booked appointments stored with patient, time slot and status booked.
- [ ] The tests show confirm, cancel and move responses appear as confirmed, cancelled and moved in the existing booking records.
- [ ] The tests show status changes are visible from the existing booking records alone.
- [ ] All the new tests pass.

## Dependencies
* TASK-001
* TASK-002
* TASK-003
* TASK-004

## Impact
- **UI impact**: No
- **AI impact**: No

## Tasks

| Task ID | Title | Layer | Status |
|---|---|---|---|
| TASK-001 | Store appointments with patient, time slot and allowed status values | database | passed |
| TASK-002 | Preserve existing appointments when applying the appointment shape change | database | passed |
| TASK-003 | Apply confirm, cancel and move reminder responses to appointment status | backend | passed |
| TASK-004 | Write every reminder status change to the existing booking records | backend | passed |
| TASK-005 | Verify appointment storage and reminder status changes in booking records | backend | passed |

## Acceptance criteria

| Acceptance criterion | Implemented by | Verified by |
|---|---|---|
| AC-1 | TASK-001, TASK-002, TASK-004, TASK-005 | TASK-001, TASK-002, TASK-004, TASK-005 |
| AC-2 | TASK-001, TASK-003, TASK-005 | TASK-001, TASK-003, TASK-005 |
| AC-3 | TASK-001, TASK-003, TASK-005 | TASK-001, TASK-003, TASK-005 |
| AC-4 | TASK-001, TASK-003, TASK-005 | TASK-001, TASK-003, TASK-005 |
| AC-5 | TASK-004, TASK-005 | TASK-004, TASK-005 |

## Not verified

Every acceptance criterion is verified.

## Delivery order

1. TASK-001
2. TASK-002, TASK-003
3. TASK-004
4. TASK-005

## Interface contract

None. The tasks name no public surface, so no coding lane can start from them.

## Dropped

None.

## Unresolved ids

None.

## Likely duplicates (advisory)

None.
