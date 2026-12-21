# Development tasks for US-005: Skip reminder channels with missing or unusable contact details

# Task - TASK-029

## Task ID
* TASK-029

## Task Title
* Store per-channel reminder skip records with reasons against appointments

## Overview
* Adds stored data so each appointment can hold at most one skip record per reminder channel, email or SMS, with a reason of missing or unusable contact detail. This lets the clinic see why a patient was not reminded on a channel, as DR-037 requires, while appointments reminded on every channel hold no skip record.

## Requirement Reference
### User Story
* US-005

### Parent Epic
* EP-DATA

### Acceptance Criteria Implemented
* AC-1: Given a patient with a booked appointment has an email address and a mobile number on file and has given consent for email and SMS, When the reminder for that appointment is sent, Then a reminder is sent on both email and SMS, and no skip is recorded against the appointment
* AC-2: Given a patient with a booked appointment has given consent for email but has no email address on file, When the reminder for that appointment is due, Then no email reminder is sent, and the appointment shows the email channel as skipped with the reason that the email address is missing
* AC-3: Given a patient with a booked appointment has given consent for SMS but the mobile number on file is unusable, When the reminder for that appointment is due, Then no SMS reminder is sent, and the appointment shows the SMS channel as skipped with the reason that the mobile number is unusable
* AC-4: Given a patient with a booked appointment has given consent for email and SMS, has a usable email address and has no mobile number on file, When the reminder for that appointment is due, Then the email reminder is sent, and only the SMS channel is recorded as skipped with the reason that the mobile number is missing

## Layer
* database

## Technology Stack
* PostgreSQL

## Implementation Plan
1. Define a stored structure for reminder skips that links each skip to one appointment and records the channel, limited to email or SMS, and the reason, limited to missing or unusable, with the time the skip was recorded.
2. Enforce that an appointment holds at most one skip per channel and that a skip cannot exist without its appointment, removing skips when the appointment is removed.
3. Add a lookup by appointment so the skips recorded against an appointment can be read per channel, and confirm an appointment with no skips returns none.
4. Apply the change as a reversible schema migration and verify it applies and rolls back cleanly on an existing database.

## Validation Strategy
* AC-1: For an appointment reminded on both email and SMS, reading its skip records returns none.
* AC-2: After recording an email skip with reason missing for an appointment, reading its skips returns exactly one record with channel email and reason missing.
* AC-3: After recording an SMS skip with reason unusable for an appointment, reading its skips returns exactly one record with channel SMS and reason unusable.
* AC-4: After recording only an SMS skip with reason missing, the appointment's skips hold one SMS record with reason missing and no email record; a second skip for the same channel is refused.

## Checklist
- [ ] Each appointment can hold one skip record per channel with a reason of missing or unusable.
- [ ] Channels and reasons outside the allowed values are refused by the database.
- [ ] Skips are readable per appointment, and appointments with no skips return none.
- [ ] The migration applies and rolls back cleanly.

## Dependencies
* N/A

## Impact
- **UI impact**: No
- **AI impact**: No

# Task - TASK-030

## Task ID
* TASK-030

## Task Title
* Classify patient email and mobile as usable, missing or unusable

## Overview
* Adds backend logic that reports, for each of a patient's email address and mobile number, whether it is usable, missing or unusable, with the reason. Reminder sending uses this result to skip a channel and record why, so receptionists can see and correct bad contact details.

## Requirement Reference
### User Story
* US-005

### Parent Epic
* EP-DATA

### Acceptance Criteria Implemented
* AC-2: Given a patient with a booked appointment has given consent for email but has no email address on file, When the reminder for that appointment is due, Then no email reminder is sent, and the appointment shows the email channel as skipped with the reason that the email address is missing
* AC-3: Given a patient with a booked appointment has given consent for SMS but the mobile number on file is unusable, When the reminder for that appointment is due, Then no SMS reminder is sent, and the appointment shows the SMS channel as skipped with the reason that the mobile number is unusable
* AC-4: Given a patient with a booked appointment has given consent for email and SMS, has a usable email address and has no mobile number on file, When the reminder for that appointment is due, Then the email reminder is sent, and only the SMS channel is recorded as skipped with the reason that the mobile number is missing

## Layer
* backend

## Technology Stack
* Python

## Implementation Plan
1. Define the three outcomes for a contact detail (usable, missing, unusable) and the skip reason text for each channel: email address missing, email address unusable, mobile number missing, mobile number unusable.
2. Implement the missing check: an email address or mobile number that is absent or empty on the patient's record is classified as missing.
3. Implement the unusable check as a separately configurable rule applied to present values, using the owner's decided rule for what makes an email address or mobile number unusable rather than an assumed format rule.
4. Provide one backend operation that, for a patient, returns the classification and reason for the email channel and the SMS channel independently, so one channel's result never affects the other.
5. Cover the classification with automated tests for each outcome on each channel, including a patient with a usable email and no mobile number.

## Validation Strategy
* AC-2: For a patient with no email address on file, classifying the email channel returns missing with the reason that the email address is missing, so the email reminder is skipped.
* AC-3: For a patient whose mobile number on file fails the owner's unusable rule, classifying the SMS channel returns unusable with the reason that the mobile number is unusable, so the SMS reminder is skipped.
* AC-4: For a patient with a usable email address and no mobile number, classifying returns usable for the email channel with no skip reason, and missing for the SMS channel with the reason that the mobile number is missing.

## Checklist
- [ ] Each of email address and mobile number is classified as usable, missing or unusable, with a reason for missing and unusable.
- [ ] The two channels are classified independently of each other.
- [ ] The unusable rule follows the owner's decision and is not hard coded to an assumed format.
- [ ] Automated tests pass for missing, unusable and usable outcomes on both channels.

## Dependencies
* N/A

## Impact
- **UI impact**: No
- **AI impact**: No

# Task - TASK-031

## Task ID
* TASK-031

## Task Title
* Send or skip each consented reminder channel independently and record skips

## Overview
* This task changes the reminder send so that email and SMS are decided separately for each appointment. A channel is sent when its contact detail is usable. A channel is skipped, with its reason recorded against the appointment, when the detail is missing or unusable. This lets receptionists see why a patient was not reminded on a channel and correct their details.

## Requirement Reference
### User Story
* US-005

### Parent Epic
* EP-DATA

### Acceptance Criteria Implemented
* AC-1: Given a patient with a booked appointment has an email address and a mobile number on file and has given consent for email and SMS, When the reminder for that appointment is sent, Then a reminder is sent on both email and SMS, and no skip is recorded against the appointment
* AC-2: Given a patient with a booked appointment has given consent for email but has no email address on file, When the reminder for that appointment is due, Then no email reminder is sent, and the appointment shows the email channel as skipped with the reason that the email address is missing
* AC-3: Given a patient with a booked appointment has given consent for SMS but the mobile number on file is unusable, When the reminder for that appointment is due, Then no SMS reminder is sent, and the appointment shows the SMS channel as skipped with the reason that the mobile number is unusable
* AC-4: Given a patient with a booked appointment has given consent for email and SMS, has a usable email address and has no mobile number on file, When the reminder for that appointment is due, Then the email reminder is sent, and only the SMS channel is recorded as skipped with the reason that the mobile number is missing

## Layer
* backend

## Technology Stack
* Python

## Implementation Plan
1. When a reminder for a booked appointment is due, read the patient's consent for email and SMS and consider only the channels the patient has consented to.
2. For each consented channel, get the classification of its contact detail as usable, missing or unusable from the existing contact classification.
3. Send the reminder on each consented channel whose contact detail is usable. Decide each channel on its own, so a problem on one channel does not stop the other.
4. For each consented channel whose detail is missing or unusable, send nothing and record a skip against the appointment with that channel and the reason, using the existing skip records.
5. Make sure that no skip is recorded for a channel that was sent, and that a channel without consent is neither sent nor recorded as skipped.

## Validation Strategy
* AC-1: A patient consents to email and SMS and has a usable email address and mobile number. When the reminder is sent, one email reminder and one SMS reminder are sent, and no skip record exists for the appointment.
* AC-2: A patient consents to email but has no email address on file. When the reminder is due, no email reminder is sent, and the appointment holds an email skip record with the reason that the email address is missing.
* AC-3: A patient consents to SMS and the mobile number on file is unusable. When the reminder is due, no SMS reminder is sent, and the appointment holds an SMS skip record with the reason that the mobile number is unusable.
* AC-4: A patient consents to email and SMS, has a usable email address and has no mobile number on file. When the reminder is due, the email reminder is sent, and the appointment holds exactly one skip record: for SMS, with the reason that the mobile number is missing.

## Checklist
- [ ] Each consented channel is sent or skipped independently of the other.
- [ ] Every skipped channel has a skip record against the appointment that names the channel and the reason, missing or unusable.
- [ ] Channels that were sent have no skip record.
- [ ] Channels without consent are never sent.
- [ ] Tests for AC-1 to AC-4 pass.

## Dependencies
* TASK-029
* TASK-030

## Impact
- **UI impact**: No
- **AI impact**: No

# Task - TASK-032

## Task ID
* TASK-032

## Task Title
* Test reminder send and skip outcomes for each contact channel

## Overview
* Adds automated backend tests for the per-channel send-or-skip behaviour that TASK-031 delivers. The tests confirm that reminders go out only on channels with usable contact details, and that each skipped channel is recorded against the appointment with its reason. This lets receptionists trust why a patient was not reminded on a channel.

## Requirement Reference
### User Story
* US-005

### Parent Epic
* EP-DATA

### Acceptance Criteria Implemented
* AC-1: Given a patient with a booked appointment has an email address and a mobile number on file and has given consent for email and SMS, When the reminder for that appointment is sent, Then a reminder is sent on both email and SMS, and no skip is recorded against the appointment
* AC-2: Given a patient with a booked appointment has given consent for email but has no email address on file, When the reminder for that appointment is due, Then no email reminder is sent, and the appointment shows the email channel as skipped with the reason that the email address is missing
* AC-3: Given a patient with a booked appointment has given consent for SMS but the mobile number on file is unusable, When the reminder for that appointment is due, Then no SMS reminder is sent, and the appointment shows the SMS channel as skipped with the reason that the mobile number is unusable
* AC-4: Given a patient with a booked appointment has given consent for email and SMS, has a usable email address and has no mobile number on file, When the reminder for that appointment is due, Then the email reminder is sent, and only the SMS channel is recorded as skipped with the reason that the mobile number is missing

## Layer
* backend

## Technology Stack
* Python

## Implementation Plan
1. Set up test patients with booked appointments and consent for the channels each criterion describes. Their contact details are complete, missing an email address, holding an unusable mobile number, or missing a mobile number.
2. Write a test that triggers the reminder for a patient with both contacts and asserts two things: email and SMS reminders are both sent, and no skip is recorded against the appointment.
3. Write a test that triggers the due reminder for a patient with email consent and no email address. It asserts that no email is sent and that the email skip is recorded with the reason that the address is missing.
4. Write a test that triggers the due reminder for a patient with SMS consent and an unusable mobile number. It asserts that no SMS is sent and that the SMS skip is recorded with the reason that the number is unusable.
5. Write a test that triggers the due reminder for a patient with a usable email address and no mobile number. It asserts that the email reminder is sent and that only an SMS skip is recorded, with the reason that the number is missing.
6. Run the tests in the automated test suite and confirm they all pass.

## Validation Strategy
* AC-1: A patient has an email address, a mobile number and consent for both channels. When the reminder is sent, one email reminder and one SMS reminder are sent, and the appointment holds no skip record.
* AC-2: A patient has email consent but no email address. When the reminder is due, no email reminder is sent, and the appointment shows the email channel as skipped with the reason that the email address is missing.
* AC-3: A patient has SMS consent and an unusable mobile number. When the reminder is due, no SMS reminder is sent, and the appointment shows the SMS channel as skipped with the reason that the mobile number is unusable.
* AC-4: A patient has consent for both channels, a usable email address and no mobile number. When the reminder is due, the email reminder is sent, and the appointment holds exactly one skip record: the SMS channel, with the reason that the mobile number is missing.

## Checklist
- [ ] Each of AC-1 to AC-4 has an automated test that asserts its outcome.
- [ ] Every test passes against the send-or-skip behaviour from TASK-031.
- [ ] The tests check both what was sent and the skip records held against the appointment, including the skip reason.

## Dependencies
* TASK-031

## Impact
- **UI impact**: No
- **AI impact**: No

## Tasks

| Task ID | Title | Layer | Status |
|---|---|---|---|
| TASK-029 | Store per-channel reminder skip records with reasons against appointments | database | passed |
| TASK-030 | Classify patient email and mobile as usable, missing or unusable | backend | passed |
| TASK-031 | Send or skip each consented reminder channel independently and record skips | backend | passed |
| TASK-032 | Test reminder send and skip outcomes for each contact channel | backend | passed |

## Acceptance criteria

| Acceptance criterion | Implemented by | Verified by |
|---|---|---|
| AC-1 | TASK-029, TASK-031, TASK-032 | TASK-029, TASK-031, TASK-032 |
| AC-2 | TASK-029, TASK-030, TASK-031, TASK-032 | TASK-029, TASK-030, TASK-031, TASK-032 |
| AC-3 | TASK-029, TASK-030, TASK-031, TASK-032 | TASK-029, TASK-030, TASK-031, TASK-032 |
| AC-4 | TASK-029, TASK-030, TASK-031, TASK-032 | TASK-029, TASK-030, TASK-031, TASK-032 |

## Not verified

Every acceptance criterion is verified.

## Delivery order

1. TASK-029, TASK-030
2. TASK-031
3. TASK-032

## Interface contract

Tests start from the exported functions below.

- Function: `def send_appointment_reminder(appointment_id: int) -> ReminderSendResult` in backend/reminders/send.py
- Function: `def get_reminder_skips(appointment_id: int) -> list[ReminderSkip]` in backend/reminders/skips.py
- Function: `def classify_contact_details(patient: Patient) -> ContactClassification` in backend/reminders/contact_classification.py

## Dropped

None.

## Unresolved ids

None.

## Likely duplicates (advisory)

None.
