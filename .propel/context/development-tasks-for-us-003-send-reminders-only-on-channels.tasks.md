# Development tasks for US-003: Send reminders only on channels where the patient gave consent

# Task - TASK-013

## Task ID
* TASK-013

## Task Title
* Store patient consent per channel with state and recorded time

## Overview
* Adds stored consent records in PostgreSQL holding the patient, the channel (email or SMS), the consent state and the time it was recorded. Earlier records are kept rather than overwritten, so the consent state in force at any given time, such as a reminder send time, can be found and reminders go only on consented channels.

## Requirement Reference
### User Story
* US-003

### Parent Epic
* EP-DATA

### Acceptance Criteria Implemented
* AC-1: Given a patient with an appointment, When the patient's consent for the email channel is recorded, Then the stored consent shows the patient, the email channel, the consent state and the time it was recorded
* AC-3: Given a patient whose consent for SMS was given earlier and then recorded as not given before the reminder send time, When a reminder is sent for the patient's appointment, Then no reminder is sent by SMS

## Layer
* database

## Technology Stack
* PostgreSQL

## Implementation Plan
1. Define the consent record structure holding a reference to the patient, the channel limited to email or SMS, the consent state of given or not given, and the time the consent was recorded, all required.
2. Enforce that the patient reference points to an existing patient and that only the email and SMS channels and the two consent states are accepted.
3. Make consent records append-only so recording a new consent state adds a record and keeps every earlier record for the same patient and channel.
4. Add an index on patient, channel and recorded time so the latest record at or before a given time can be found efficiently.
5. Provide a stored query that returns, for a patient and a channel, the consent state of the latest record recorded at or before a given time, returning not given when no such record exists.
6. Write the schema change as a versioned migration that can be applied to and rolled back from the database.

## Validation Strategy
* AC-1: Given a patient with an appointment, after recording email consent as given, the stored consent record holds that patient, the email channel, the state given and the recorded time.
* AC-1: Storing a consent record with a channel other than email or SMS, or with no recorded time, is refused and no record is stored.
* AC-3: Given SMS consent recorded as given and later recorded as not given before a send time, the consent-at-time query for that patient, SMS and that send time returns not given, and both records remain stored.
* AC-3: For a patient with no SMS consent record recorded at or before the send time, the consent-at-time query for SMS returns not given.

## Checklist
- [ ] Consent records hold patient, channel, consent state and recorded time, with only email and SMS channels accepted.
- [ ] Recording a new consent state keeps all earlier records for that patient and channel.
- [ ] The consent state in force for a patient and channel at any given time can be retrieved, defaulting to not given when nothing was recorded.
- [ ] The migration applies and rolls back cleanly.

## Dependencies
* N/A

## Impact
- **UI impact**: No
- **AI impact**: No

# Task - TASK-014

## Task ID
* TASK-014

## Task Title
* Record a patient's consent for one channel with state and time

## Overview
* This task builds the backend behaviour that records a patient's consent for a single channel, such as email, with its consent state and the time it was recorded. It writes to the consent storage delivered by TASK-013. Reminder sending can later rely on this record, so patients are contacted only on channels they agreed to.

## Requirement Reference
### User Story
* US-003

### Parent Epic
* EP-DATA

### Acceptance Criteria Implemented
* AC-1: Given a patient with an appointment, When the patient's consent for the email channel is recorded, Then the stored consent shows the patient, the email channel, the consent state and the time it was recorded

## Layer
* backend

## Technology Stack
* Python

## Implementation Plan
1. Define the backend consent recording behaviour. It accepts a patient, a channel limited to email or SMS, and a consent state.
2. Check that the patient exists and has an appointment, and that the channel is one of the supported channels. Refuse the recording otherwise.
3. Capture the time of recording when the consent is recorded, rather than taking it from the caller.
4. Write the consent record through the per-channel consent storage from TASK-013. The record holds the patient, the channel, the consent state and the recorded time.
5. Return the stored consent record so the caller can confirm what was recorded. Leave the way other parts invoke this behaviour open, as the owner deferred it.

## Validation Strategy
* AC-1: Given a patient with an appointment, when consent for the email channel is recorded as given, the stored consent record shows that patient, the email channel, the given state, and a recorded time equal to the moment of recording.
* AC-1: Given a patient with an appointment, when consent for the email channel is recorded, no consent record is created or changed for the SMS channel.

## Checklist
- [ ] A patient's consent for one channel can be recorded in the backend with its state and recorded time.
- [ ] The stored record holds the patient, the channel, the consent state and the time of recording.
- [ ] Recording consent for one channel does not affect the patient's consent on another channel.
- [ ] Tests for AC-1 pass.

## Dependencies
* TASK-013

## Impact
- **UI impact**: No
- **AI impact**: No

# Task - TASK-015

## Task ID
* TASK-015

## Task Title
* Choose reminder channels from consent recorded at send time

## Overview
* Builds the backend rule that decides which channels an appointment reminder may use for a patient. For each channel it reads the consent stored by the earlier consent task and returns only channels whose latest consent recorded before the send time is given. This means patients are contacted only in the ways they agreed to.

## Requirement Reference
### User Story
* US-003

### Parent Epic
* EP-DATA

### Acceptance Criteria Implemented
* AC-2: Given a patient whose consent is recorded as given for email and not given for SMS, When a reminder is sent for the patient's appointment, Then a reminder is sent by email and no reminder is sent by SMS
* AC-3: Given a patient whose consent for SMS was given earlier and then recorded as not given before the reminder send time, When a reminder is sent for the patient's appointment, Then no reminder is sent by SMS
* AC-4: Given a patient with no consent recorded for either channel, When a reminder is sent for the patient's appointment, Then no reminder is sent on any channel

## Layer
* backend

## Technology Stack
* Python

## Implementation Plan
1. Define the channel decision for a reminder. It takes a patient and a send time and returns the set of permitted channels, drawn from email and SMS.
2. For each channel, read the patient's stored consent records and select the latest one recorded at or before the send time. Ignore records made after the send time.
3. Include a channel only when that latest record says consent is given. Exclude the channel when the latest record says not given or when no record exists.
4. Make the reminder flow use this decision, so a reminder is sent only on the returned channels and not at all when none are returned.
5. Add automated tests covering consent given on one channel only, consent withdrawn before the send time, and no consent recorded.

## Validation Strategy
* AC-2: Given email consent recorded as given and SMS consent recorded as not given, the channel decision at send time returns email only. The reminder is sent by email and no SMS reminder is sent.
* AC-3: Given SMS consent recorded as given and later recorded as not given before the send time, the channel decision at send time does not include SMS. No SMS reminder is sent.
* AC-4: Given a patient with no consent records for email or SMS, the channel decision at send time returns no channels. No reminder is sent on any channel.

## Checklist
- [ ] Reminder channels are chosen only from consent recorded at or before the send time.
- [ ] A channel whose latest consent is not given, or that has no consent record, is never used for a reminder.
- [ ] Tests for AC-2, AC-3 and AC-4 pass.

## Dependencies
* TASK-013

## Impact
- **UI impact**: No
- **AI impact**: No

# Task - TASK-016

## Task ID
* TASK-016

## Task Title
* Verify consent recording and consent-based reminder channel selection with backend tests

## Overview
* Adds backend tests that show recorded consent holds the patient, channel, state and time of recording. The tests also show that reminder channels follow the consent recorded at send time. They build on the consent recording and channel selection work delivered earlier, so patients are contacted only on channels they agreed to.

## Requirement Reference
### User Story
* US-003

### Parent Epic
* EP-DATA

### Acceptance Criteria Implemented
* AC-1: Given a patient with an appointment, When the patient's consent for the email channel is recorded, Then the stored consent shows the patient, the email channel, the consent state and the time it was recorded
* AC-2: Given a patient whose consent is recorded as given for email and not given for SMS, When a reminder is sent for the patient's appointment, Then a reminder is sent by email and no reminder is sent by SMS
* AC-3: Given a patient whose consent for SMS was given earlier and then recorded as not given before the reminder send time, When a reminder is sent for the patient's appointment, Then no reminder is sent by SMS
* AC-4: Given a patient with no consent recorded for either channel, When a reminder is sent for the patient's appointment, Then no reminder is sent on any channel

## Layer
* backend

## Technology Stack
* Python

## Implementation Plan
1. Prepare test data: a patient with an appointment, and consent states for email and SMS that each test can set.
2. Write a test that records email consent for the patient and reads the stored consent back, checking patient, channel, state and recorded time.
3. Write a test where email consent is given and SMS consent is not given, then send a reminder and capture which channels were used.
4. Write a test where SMS consent is given, then recorded as not given before the send time, then send a reminder and capture the channels used.
5. Write a test where the patient has no consent recorded for either channel, then send a reminder and capture the channels used.
6. Run the tests together and confirm each fails if the consent check at send time is removed.

## Validation Strategy
* AC-1: After recording email consent for a patient with an appointment, the stored consent holds that patient, the email channel, the recorded consent state and a recording time.
* AC-2: With consent given for email and not given for SMS, sending a reminder for the appointment produces one email reminder and no SMS reminder.
* AC-3: With SMS consent given and then recorded as not given before the send time, sending a reminder produces no SMS reminder.
* AC-4: With no consent recorded for either channel, sending a reminder produces no reminder on any channel.

## Checklist
- [ ] Tests exist for all four criteria AC-1 to AC-4.
- [ ] Each test asserts an observable result: stored consent fields or channels used.
- [ ] The tests pass against the consent recording and channel selection work.
- [ ] The tests do not depend on each other or on shared state.

## Dependencies
* TASK-014
* TASK-015

## Impact
- **UI impact**: No
- **AI impact**: No

## Tasks

| Task ID | Title | Layer | Status |
|---|---|---|---|
| TASK-013 | Store patient consent per channel with state and recorded time | database | passed |
| TASK-014 | Record a patient's consent for one channel with state and time | backend | passed |
| TASK-015 | Choose reminder channels from consent recorded at send time | backend | passed |
| TASK-016 | Verify consent recording and consent-based reminder channel selection with backend tests | backend | passed |

## Acceptance criteria

| Acceptance criterion | Implemented by | Verified by |
|---|---|---|
| AC-1 | TASK-013, TASK-014, TASK-016 | TASK-013, TASK-014, TASK-016 |
| AC-2 | TASK-015, TASK-016 | TASK-015, TASK-016 |
| AC-3 | TASK-013, TASK-015, TASK-016 | TASK-013, TASK-015, TASK-016 |
| AC-4 | TASK-015, TASK-016 | TASK-015, TASK-016 |

## Not verified

Every acceptance criterion is verified.

## Delivery order

1. TASK-013
2. TASK-014, TASK-015
3. TASK-016

## Interface contract

Tests start from the exported functions below.

- Function: `def record_consent(patient_id: str, channel: str, state: str) -> ConsentRecord` in src/consent/recording.py
- Function: `def get_permitted_reminder_channels(patient_id: str, send_time: datetime) -> set[str]` in src/reminders/channels.py

## Dropped

None.

## Unresolved ids

None.

## Likely duplicates (advisory)

None.
