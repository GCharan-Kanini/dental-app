# Development tasks for US-004: Staff see every reminder delivery attempt and each failed delivery

# Task - TASK-023

## Task ID
* TASK-023

## Task Title
* Store reminder delivery attempt log entries per appointment and channel

## Overview
* Adds persistent storage for reminder delivery attempt log entries in PostgreSQL. Each entry is linked to its appointment and channel and records the outcome (sent, skipped or failed), the skip or failure reason, the attempt count and the time. Clinic staff can then see which patients were reminded and which deliveries failed after the bounded automatic retries.

## Requirement Reference
### User Story
* US-004

### Parent Epic
* EP-DATA

### Acceptance Criteria Implemented
* AC-1: Given an appointment whose patient has given email consent and has a usable email address, When a reminder for that appointment is sent by email, Then a delivery attempt log entry exists against that appointment and the email channel, with outcome sent, the attempt count and the time
* AC-2: Given an appointment whose patient has given SMS consent but has no mobile number recorded, When the reminder run reaches that appointment's SMS channel, Then a delivery attempt log entry exists against that appointment and the SMS channel with outcome skipped and the skip reason recorded
* AC-3: Given an appointment whose email reminder delivery keeps failing, When the delivery still fails after the last bounded automatic retry, Then the delivery attempt log entry for that appointment and the email channel shows outcome failed, the failure reason and the total attempt count

## Layer
* database

## Technology Stack
* PostgreSQL

## Implementation Plan
1. Define a delivery attempt log store. Each entry references its appointment and records the channel, limited to email or SMS.
2. Add an outcome field limited to sent, skipped or failed, plus fields for the skip or failure reason, the attempt count and the time of the attempt.
3. Add constraints. A reason is required when the outcome is skipped or failed. The attempt count is at least one for sent and failed entries and at least zero for skipped entries. Every entry must reference an existing appointment.
4. Allow at most one log entry per reminder, appointment and channel. A retry updates the attempt count, outcome, reason and time of that entry, so the final failed state holds the total attempt count.
5. Index entries by appointment and channel so staff can look up an appointment's delivery outcomes and list failed deliveries.
6. Write a reversible migration that creates the store, its constraints and its indexes.

## Validation Strategy
* AC-1: After storing an email entry with outcome sent, an attempt count and a time for an appointment, reading entries for that appointment and the email channel returns one entry with outcome sent, that attempt count and that time.
* AC-2: After storing an SMS entry with outcome skipped and the reason no mobile number recorded, reading entries for that appointment and the SMS channel returns outcome skipped and that reason.
* AC-2: Storing an entry with outcome skipped and no reason is refused, and no entry is stored.
* AC-3: After an email entry is updated through several retries and finally set to failed with a reason, reading it returns outcome failed, the failure reason and the total attempt count, and only one entry exists for that reminder and channel.
* AC-3: Storing an entry with outcome failed and no failure reason is refused.

## Checklist
- [ ] Delivery attempt log entries are stored against an existing appointment and the email or SMS channel.
- [ ] Each entry holds an outcome of sent, skipped or failed, a reason when skipped or failed, an attempt count and a time.
- [ ] A failed delivery after the last retry keeps its failure reason and its total attempt count.
- [ ] The schema change is applied by a reversible migration, and entries can be looked up by appointment and channel.

## Dependencies
* N/A

## Impact
- **UI impact**: No
- **AI impact**: No

# Task - TASK-024

## Task ID
* TASK-024

## Task Title
* Log sent and failed-after-retries reminder delivery outcomes per channel

## Overview
* Adds backend logic that writes a delivery attempt log entry against the appointment and the email channel when a reminder is sent. The entry records outcome sent, the attempt count including automatic retries, and the time. When delivery still fails after the last bounded automatic retry, the entry records outcome failed with the failure reason and the total attempt count, so staff can follow up on reminders that did not reach patients.

## Requirement Reference
### User Story
* US-004

### Parent Epic
* EP-DATA

### Acceptance Criteria Implemented
* AC-1: Given an appointment whose patient has given email consent and has a usable email address, When a reminder for that appointment is sent by email, Then a delivery attempt log entry exists against that appointment and the email channel, with outcome sent, the attempt count and the time
* AC-3: Given an appointment whose email reminder delivery keeps failing, When the delivery still fails after the last bounded automatic retry, Then the delivery attempt log entry for that appointment and the email channel shows outcome failed, the failure reason and the total attempt count

## Layer
* backend

## Technology Stack
* Python

## Implementation Plan
1. Hook into the email reminder send flow so that each send for an appointment is tied to one delivery attempt log entry for that appointment and the email channel, using the log storage delivered earlier.
2. Count every delivery attempt, including each bounded automatic retry, against that log entry.
3. On a successful send, write or update the log entry with outcome sent, the attempt count so far and the time of sending.
4. On a failed attempt with retries remaining, keep the entry from being marked failed and schedule the next bounded automatic retry.
5. When the last bounded automatic retry still fails, write the entry with outcome failed, the failure reason from the final attempt, the total attempt count and the time.
6. Add tests for a first-try success, a success after retries, and a failure that persists through all retries.

## Validation Strategy
* AC-1: Given an appointment whose patient has email consent and a usable email address, after its email reminder is sent the log holds exactly one entry for that appointment and the email channel. The entry has outcome sent, an attempt count of 1, and a recorded time.
* AC-1: When an email reminder succeeds on a retry, the log entry for that appointment and the email channel shows outcome sent and an attempt count equal to the number of attempts made, including the retries.
* AC-3: When every email delivery attempt fails, including the last bounded automatic retry, the log entry for that appointment and the email channel shows outcome failed, the failure reason from the final attempt, and a total attempt count equal to the initial attempt plus all retries.
* AC-3: While a failing email delivery still has automatic retries remaining, the log entry for that appointment and the email channel does not show outcome failed.

## Checklist
- [ ] Every sent email reminder has a log entry against its appointment and the email channel, with outcome sent, the attempt count and the time.
- [ ] Attempt counts include the automatic retries.
- [ ] An email delivery is recorded as failed, with the failure reason and the total attempt count, only after the last bounded automatic retry fails.
- [ ] Tests cover a first-try success, a success after retry, and a failure after all retries, and they pass.

## Dependencies
* TASK-023

## Impact
- **UI impact**: No
- **AI impact**: No

# Task - TASK-025

## Task ID
* TASK-025

## Task Title
* Log skipped reminder channels with outcome skipped and the skip reason

## Overview
* This task extends the reminder run so that a consented channel with no usable address or number still produces a delivery attempt log entry, with outcome skipped and the reason. Without it, staff cannot see that a patient was never reminded, and DR-039 requires a log entry for every reminder against its appointment and channel.

## Requirement Reference
### User Story
* US-004

### Parent Epic
* EP-DATA

### Acceptance Criteria Implemented
* AC-2: Given an appointment whose patient has given SMS consent but has no mobile number recorded, When the reminder run reaches that appointment's SMS channel, Then a delivery attempt log entry exists against that appointment and the SMS channel with outcome skipped and the skip reason recorded

## Layer
* backend

## Technology Stack
* Python

## Implementation Plan
1. Before sending on each channel, the reminder run checks whether the patient has a usable contact for that channel, for example a recorded mobile number for SMS.
2. When the channel is consented but no usable contact exists, the run does not attempt a send and builds a skip outcome with a clear reason, such as no mobile number recorded.
3. The run writes a delivery attempt log entry through the log storage from the dependency task. The entry holds the appointment, the channel, outcome skipped, the skip reason, an attempt count of zero and the time.
4. The run continues to the patient's other channels and appointments after recording the skip, without failing the run.

## Validation Strategy
* AC-2: Given an appointment whose patient has SMS consent but no mobile number, when the reminder run processes it, a delivery attempt log entry exists for that appointment and the SMS channel with outcome skipped and a non-empty skip reason stating that no mobile number is recorded.
* AC-2: In the same scenario, no SMS send is attempted, and the reminder run completes and processes the remaining appointments.

## Checklist
- [ ] Every consented channel without a usable contact produces exactly one skipped log entry per reminder run.
- [ ] Each skipped entry records the appointment, the channel, the skip reason and the time.
- [ ] A skipped channel does not stop the reminder run from handling other channels or appointments.

## Dependencies
* TASK-023

## Impact
- **UI impact**: No
- **AI impact**: No

# Task - TASK-026

## Task ID
* TASK-026

## Task Title
* Serve an appointment's failed reminder deliveries to clinic staff

## Overview
* Adds a backend read that returns the reminder deliveries recorded as failed after the bounded automatic retries for one appointment, each with its channel, failure reason and time. The booking records view needs this so clinic staff can see which reminders did not reach a patient and follow up.

## Requirement Reference
### User Story
* US-004

### Parent Epic
* EP-DATA

### Acceptance Criteria Implemented
* AC-4: Given a reminder delivery has been recorded as failed after the bounded automatic retries, When a clinic staff member views that appointment in the existing booking records, Then the failed delivery is shown with its channel, failure reason and time

## Layer
* backend

## Technology Stack
* Python

## Implementation Plan
1. Define the read for one appointment that selects, from the stored delivery attempt log, only the deliveries recorded as failed after the bounded automatic retries.
2. Shape each returned failed delivery to carry its channel, failure reason and the time it was recorded as failed.
3. Restrict the read to authenticated clinic staff and to appointments of the staff member's own clinic, refusing other callers.
4. Return an empty result, not an error, for an appointment with no failed deliveries, and a not-found refusal for an unknown appointment.
5. Add tests covering failed, sent and skipped entries so that only failed deliveries are returned with their details.

## Validation Strategy
* AC-4: Given an appointment with one reminder delivery recorded as failed after the bounded retries on the SMS channel with a failure reason, when a clinic staff member requests that appointment's failed deliveries, the result contains that delivery with channel SMS, the recorded failure reason and the recorded time.
* AC-4: Given an appointment whose log holds a sent, a skipped and a failed delivery, when its failed deliveries are requested, only the failed delivery is returned.
* AC-4: Given a caller who is not clinic staff, when they request an appointment's failed deliveries, the request is refused and no delivery data is returned.

## Checklist
- [ ] Clinic staff can retrieve an appointment's failed reminder deliveries from the backend.
- [ ] Each failed delivery returned carries its channel, failure reason and time.
- [ ] Sent and skipped deliveries are not returned as failures.
- [ ] Non-staff callers and other clinics' appointments are refused.
- [ ] Tests for AC-4 pass.

## Dependencies
* TASK-023

## Impact
- **UI impact**: No
- **AI impact**: No

# Task - TASK-027

## Task ID
* TASK-027

## Task Title
* Show failed reminder deliveries in an appointment's booking records view

## Overview
* Extends the existing booking records view of an appointment so clinic staff see each reminder delivery that failed after the automatic retries. Each failure shows its channel, failure reason and time, so staff can follow up with patients who were not reminded. It displays the failed delivery data already served to staff by the earlier backend task.

## Requirement Reference
### User Story
* US-004

### Parent Epic
* EP-DATA

### Acceptance Criteria Implemented
* AC-4: Given a reminder delivery has been recorded as failed after the bounded automatic retries, When a clinic staff member views that appointment in the existing booking records, Then the failed delivery is shown with its channel, failure reason and time

## Layer
* frontend

## Technology Stack
* React.js
* TypeScript

## Implementation Plan
1. Fetch the appointment's failed reminder deliveries from the staff-facing data the earlier task serves whenever a staff member opens that appointment in the booking records view.
2. Add a failed reminder deliveries section to the appointment's booking records view. Each failed delivery gets an entry showing its channel, failure reason and time.
3. Format each failure time in a readable form and label each entry's channel and reason clearly, so staff can tell entries apart.
4. Show a clear message in the section when the appointment has no failed deliveries, and an error message when the failed deliveries cannot be loaded.
5. Keep the section readable on the responsive layout used by the booking records view.

## Validation Strategy
* AC-4: Given an appointment with one reminder delivery recorded as failed after the bounded automatic retries, the test opens that appointment in the booking records view as a clinic staff member. It asserts that an entry shows the failed delivery's channel, failure reason and time, matching the recorded values.
* AC-4: Given an appointment with failed deliveries on two different channels, the view shows two separate entries, each with its own channel, failure reason and time.
* AC-4: Given an appointment with no failed reminder deliveries, the view shows no failed delivery entries and shows the no-failures message instead.

## Checklist
- [ ] Clinic staff viewing an appointment in the booking records view can see every reminder delivery that failed after the automatic retries.
- [ ] Each failed delivery shown states its channel, failure reason and time.
- [ ] The view handles appointments with no failed deliveries and a failure to load the data without breaking.
- [ ] Tests cover the AC-4 checks and pass.

## Dependencies
* TASK-026

## Impact
- **UI impact**: Yes
- **AI impact**: No

# Task - TASK-028

## Task ID
* TASK-028

## Task Title
* Verify logged reminder delivery outcomes and staff view of failures

## Overview
* Adds backend tests showing that every reminder writes a delivery attempt log entry against its appointment and channel. The tests cover outcome sent, outcome skipped with a reason, and outcome failed with a reason and the attempt count. They also show that a failed delivery is served to clinic staff only after the bounded automatic retries are used up, as the requirement asks.

## Requirement Reference
### User Story
* US-004

### Parent Epic
* EP-DATA

### Acceptance Criteria Implemented
* AC-1: Given an appointment whose patient has given email consent and has a usable email address, When a reminder for that appointment is sent by email, Then a delivery attempt log entry exists against that appointment and the email channel, with outcome sent, the attempt count and the time
* AC-2: Given an appointment whose patient has given SMS consent but has no mobile number recorded, When the reminder run reaches that appointment's SMS channel, Then a delivery attempt log entry exists against that appointment and the SMS channel with outcome skipped and the skip reason recorded
* AC-3: Given an appointment whose email reminder delivery keeps failing, When the delivery still fails after the last bounded automatic retry, Then the delivery attempt log entry for that appointment and the email channel shows outcome failed, the failure reason and the total attempt count
* AC-4: Given a reminder delivery has been recorded as failed after the bounded automatic retries, When a clinic staff member views that appointment in the existing booking records, Then the failed delivery is shown with its channel, failure reason and time

## Layer
* backend

## Technology Stack
* Python

## Implementation Plan
1. Set up test appointments with patient consent and contact data for each case: email consent with a usable address, SMS consent with no mobile number, and an email delivery that keeps failing.
2. Add a test that sends an email reminder for the consented appointment and asserts the log entry for that appointment and the email channel shows outcome sent, the attempt count and the time.
3. Add a test that runs the reminder run over the appointment with no mobile number and asserts the SMS channel entry shows outcome skipped and a recorded skip reason.
4. Add a test that makes email delivery fail on every attempt through the last bounded retry. It asserts the entry shows outcome failed, the failure reason and a total attempt count equal to the retry bound.
5. Add a test showing that while retries remain, the delivery is not recorded as failed and is not in the data served to staff for that appointment.
6. Add a test that requests the appointment's booking record data as a clinic staff member after the final failure, and asserts the failed delivery is returned with its channel, failure reason and time.

## Validation Strategy
* AC-1: Given an appointment whose patient has email consent and a usable email address, after the email reminder is sent, exactly one log entry exists for that appointment and the email channel. It has outcome sent, a positive attempt count and a recorded time.
* AC-2: Given an appointment whose patient has SMS consent but no mobile number, after the reminder run reaches the SMS channel, a log entry exists for that appointment and the SMS channel. It has outcome skipped and a non-empty skip reason naming the missing mobile number.
* AC-3: Given email delivery fails on every attempt, after the last bounded retry fails, the log entry for that appointment and the email channel has outcome failed, a non-empty failure reason, and a total attempt count equal to the configured retry bound.
* AC-3: Given email delivery has failed but retries remain, the log entry for that appointment and the email channel is not marked with outcome failed.
* AC-4: Given a delivery recorded as failed after the bounded retries, when a clinic staff member requests that appointment's booking record data, the response includes the failed delivery with its channel, failure reason and time.
* AC-4: Given a delivery that has failed but still has retries remaining, the appointment's booking record data served to staff contains no failed delivery for it.

## Checklist
- [ ] Tests exist for outcome sent, skipped and failed log entries per appointment and channel, and they pass.
- [ ] The failed outcome is shown to be recorded only after the last bounded automatic retry, with the total attempt count.
- [ ] The staff-facing appointment data is shown to include failed deliveries with channel, reason and time, and to exclude deliveries still being retried.
- [ ] Each of AC-1 to AC-4 has at least one passing test.

## Dependencies
* TASK-024
* TASK-025
* TASK-026
* TASK-027

## Impact
- **UI impact**: No
- **AI impact**: No

## Tasks

| Task ID | Title | Layer | Status |
|---|---|---|---|
| TASK-023 | Store reminder delivery attempt log entries per appointment and channel | database | passed |
| TASK-024 | Log sent and failed-after-retries reminder delivery outcomes per channel | backend | passed |
| TASK-025 | Log skipped reminder channels with outcome skipped and the skip reason | backend | passed |
| TASK-026 | Serve an appointment's failed reminder deliveries to clinic staff | backend | passed |
| TASK-027 | Show failed reminder deliveries in an appointment's booking records view | frontend | passed |
| TASK-028 | Verify logged reminder delivery outcomes and staff view of failures | backend | passed |

## Acceptance criteria

| Acceptance criterion | Implemented by | Verified by |
|---|---|---|
| AC-1 | TASK-023, TASK-024, TASK-028 | TASK-023, TASK-024, TASK-028 |
| AC-2 | TASK-023, TASK-025, TASK-028 | TASK-023, TASK-025, TASK-028 |
| AC-3 | TASK-023, TASK-024, TASK-028 | TASK-023, TASK-024, TASK-028 |
| AC-4 | TASK-026, TASK-027, TASK-028 | TASK-026, TASK-027, TASK-028 |

## Not verified

Every acceptance criterion is verified.

## Delivery order

1. TASK-023
2. TASK-024, TASK-025, TASK-026
3. TASK-027
4. TASK-028

## Interface contract

Tests start end to end, through the routes and screens below.

- Route: GET /api/appointments/{appointment_id}/failed-reminder-deliveries
- Function: `def get_delivery_attempts(appointment_id: int) -> list[DeliveryAttempt]` in backend/reminders/delivery_log.py
- Function: `def send_email_reminder(appointment_id: int) -> DeliveryAttempt` in backend/reminders/email_delivery.py
- Function: `def run_reminders() -> None` in backend/reminders/reminder_run.py
- Screen: /booking-records/appointments/:appointmentId (role=region[name='Failed reminder deliveries'], role=heading[name='Failed reminder deliveries'], text=No failed reminder deliveries, role=alert)

## Dropped

None.

## Unresolved ids

None.

## Likely duplicates (advisory)

None.
