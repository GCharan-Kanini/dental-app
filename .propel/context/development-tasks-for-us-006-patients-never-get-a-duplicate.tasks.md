# Development tasks for US-006: Patients never get a duplicate reminder on a channel

# Task - TASK-033

## Task ID
* TASK-033

## Task Title
* Enforce one stored reminder per appointment and channel

## Overview
* Adds a uniqueness constraint to stored reminders, keyed on appointment and channel, so the store accepts at most one reminder for each appointment on each consented channel. This stops a repeated or concurrent polling run from recording a second reminder, while reminders for different appointments of the same patient stay independent.

## Requirement Reference
### User Story
* US-006

### Parent Epic
* EP-DATA

### Acceptance Criteria Implemented
* AC-1: Given a patient's appointment already has a reminder sent on the email channel, When the reminder polling job runs again for that appointment, Then no second email reminder is sent for that appointment, and the patient has received exactly one email reminder for it
* AC-3: Given two polling runs process the same appointment and consented channel at the same time, When both runs try to record a reminder for that appointment and channel, Then the store accepts only one reminder for that appointment and channel, and the patient receives one reminder on that channel
* AC-4: Given a patient has two different appointments and consented to SMS, When the reminder polling job runs for both appointments, Then one SMS reminder is sent for each appointment, two in total

## Layer
* database

## Technology Stack
* PostgreSQL

## Implementation Plan
1. Review the stored reminder data and find any existing duplicate reminders for the same appointment and channel, then resolve them so that each appointment and channel pair keeps exactly one reminder.
2. Add a uniqueness constraint over the appointment and channel of a stored reminder, through a schema migration, so the store refuses a second reminder for the same pair.
3. Make sure the constraint covers only the appointment and channel pair and not the patient, so reminders for different appointments of the same patient are each accepted.
4. Make sure that when two inserts for the same appointment and channel race, the store commits one and refuses the other with a uniqueness violation, not a partial or duplicate record.
5. Write database tests for a repeated insert, concurrent inserts, and inserts for two different appointments of one patient.

## Validation Strategy
* AC-1: Given an appointment that already has a stored email reminder, inserting a second email reminder for that appointment is refused with a uniqueness violation, and the store still holds exactly one email reminder for it.
* AC-3: Given two concurrent transactions that each insert a reminder for the same appointment and the same channel, exactly one commits and the other is refused with a uniqueness violation, leaving one stored reminder for that appointment and channel.
* AC-4: Given one patient with two different appointments, inserting one SMS reminder for each appointment succeeds for both, and the store holds two SMS reminders in total, one per appointment.

## Checklist
- [ ] The store refuses any second reminder for the same appointment and channel.
- [ ] Concurrent inserts for the same appointment and channel leave exactly one stored reminder.
- [ ] Reminders for different appointments of the same patient are stored independently.
- [ ] No duplicate appointment and channel pairs remain in the existing reminder data.
- [ ] Database tests for repeated, concurrent and multi-appointment inserts pass.

## Dependencies
* N/A

## Impact
- **UI impact**: No
- **AI impact**: No

# Task - TASK-034

## Task ID
* TASK-034

## Task Title
* Make the reminder polling job send once per appointment and channel

## Overview
* Change the reminder polling job so that, for each appointment, it checks which consented channels already have a reminder and sends only on channels that have none. This stops a repeated run from sending a duplicate reminder. Each appointment is handled independently, and the job relies on the stored uniqueness rule from the earlier task.

## Requirement Reference
### User Story
* US-006

### Parent Epic
* EP-DATA

### Acceptance Criteria Implemented
* AC-1: Given a patient's appointment already has a reminder sent on the email channel, When the reminder polling job runs again for that appointment, Then no second email reminder is sent for that appointment, and the patient has received exactly one email reminder for it
* AC-2: Given a patient has consented to both email and SMS for an appointment and an email reminder has already been sent, When the reminder polling job runs and the SMS reminder for that appointment has not yet been sent, Then exactly one SMS reminder is sent for that appointment, and the email reminder is not sent again
* AC-4: Given a patient has two different appointments and consented to SMS, When the reminder polling job runs for both appointments, Then one SMS reminder is sent for each appointment, two in total

## Layer
* backend

## Technology Stack
* Python

## Implementation Plan
1. For each appointment the polling job picks up, read the patient's consented channels and the reminders already recorded for that appointment.
2. Work out the consented channels that have no recorded reminder for that appointment, and skip channels that already have one.
3. Send exactly one reminder on each remaining channel and record it against the appointment and channel. If the store refuses a duplicate record, treat that channel as already sent and do not send.
4. Process each appointment separately, so that a reminder recorded for one appointment never suppresses a reminder for another appointment of the same patient.

## Validation Strategy
* AC-1: With an email reminder already recorded for an appointment, running the polling job again sends no email for that appointment, and the patient has exactly one email reminder recorded for it.
* AC-2: With email and SMS both consented and only the email reminder recorded, a polling run sends exactly one SMS reminder for the appointment and sends no further email.
* AC-4: With a patient who consented to SMS and has two appointments without reminders, a polling run sends one SMS for each appointment, two in total.

## Checklist
- [ ] A repeated polling run never sends a second reminder on a channel that already has one for the same appointment.
- [ ] A consented channel without a reminder receives exactly one reminder.
- [ ] Reminders for different appointments of the same patient are sent independently.
- [ ] A duplicate refused by the store results in no send.

## Dependencies
* TASK-033

## Impact
- **UI impact**: No
- **AI impact**: No

# Task - TASK-035

## Task ID
* TASK-035

## Task Title
* Skip reminder send when a concurrent run already claimed it

## Overview
* Change the polling job so it records its reminder claim for an appointment and consented channel before sending anything. When the store rejects that claim as a duplicate caused by an overlapping run, the job skips the send. This makes the uniqueness rule of DR-040 hold under concurrent runs, so the patient gets one reminder per channel.

## Requirement Reference
### User Story
* US-006

### Parent Epic
* EP-DATA

### Acceptance Criteria Implemented
* AC-3: Given two polling runs process the same appointment and consented channel at the same time, When both runs try to record a reminder for that appointment and channel, Then the store accepts only one reminder for that appointment and channel, and the patient receives one reminder on that channel

## Layer
* backend

## Technology Stack
* Python

## Implementation Plan
1. Reorder the per-channel flow in the polling job so the reminder claim is recorded in the store first and the send happens only after the claim is accepted.
2. Recognise the store's duplicate rejection on the claim as the signal that another run already owns this appointment and channel, and treat it as a normal outcome rather than a failure.
3. On a duplicate rejection, skip the send for that appointment and channel, leave the other run's stored reminder untouched, and continue with the remaining appointments and channels.
4. Log each skipped duplicate with the appointment and channel so overlapping runs can be traced, without including patient contact details.
5. Keep unexpected store errors separate from duplicate rejections so they still surface and do not cause a send or a silent skip.

## Validation Strategy
* AC-3: Given one appointment with one consented channel, when two polling runs execute at the same time, exactly one reminder record exists for that appointment and channel and the sending service receives exactly one message for that channel.
* AC-3: When the store rejects a claim as a duplicate, the job makes no send call for that appointment and channel, does not raise an error, and still processes the next appointment in the same run.
* AC-3: When the store fails with an error that is not a duplicate rejection, the job sends nothing for that appointment and channel and reports the error.

## Checklist
- [ ] The claim is recorded before any send for each appointment and consented channel.
- [ ] A duplicate rejection from an overlapping run results in no send and no failure.
- [ ] Concurrent runs on the same appointment and channel produce one stored reminder and one patient message.
- [ ] Other appointments and channels in the run are unaffected by a skipped duplicate.
- [ ] Non-duplicate store errors are not hidden.

## Dependencies
* TASK-033
* TASK-034

## Impact
- **UI impact**: No
- **AI impact**: No

# Task - TASK-036

## Task ID
* TASK-036

## Task Title
* Test that each appointment and channel gets exactly one reminder

## Overview
* Adds backend tests that prove the reminder polling job sends and stores at most one reminder per appointment per consented channel. The tests cover repeated runs, a second consented channel, concurrent runs and separate appointments, so that duplicate reminders are caught before release.

## Requirement Reference
### User Story
* US-006

### Parent Epic
* EP-DATA

### Acceptance Criteria Implemented
* AC-1: Given a patient's appointment already has a reminder sent on the email channel, When the reminder polling job runs again for that appointment, Then no second email reminder is sent for that appointment, and the patient has received exactly one email reminder for it
* AC-2: Given a patient has consented to both email and SMS for an appointment and an email reminder has already been sent, When the reminder polling job runs and the SMS reminder for that appointment has not yet been sent, Then exactly one SMS reminder is sent for that appointment, and the email reminder is not sent again
* AC-3: Given two polling runs process the same appointment and consented channel at the same time, When both runs try to record a reminder for that appointment and channel, Then the store accepts only one reminder for that appointment and channel, and the patient receives one reminder on that channel
* AC-4: Given a patient has two different appointments and consented to SMS, When the reminder polling job runs for both appointments, Then one SMS reminder is sent for each appointment, two in total

## Layer
* backend

## Technology Stack
* Python

## Implementation Plan
1. Prepare test data: patients with appointments, consent to email, SMS or both, and existing sent-reminder records where each criterion needs them, with outbound sending replaced by a recorder that counts messages per channel.
2. Test repeated polling: run the polling job again for an appointment whose email reminder is already sent, and assert that no further email is recorded and that one email reminder is stored.
3. Test the second channel: for an appointment with both consents and only email sent, run the job and assert one SMS is sent and stored and no further email is sent.
4. Test concurrency: start two polling runs at the same time against the same appointment and channel, and assert that the store holds one reminder record and the recorder holds one message.
5. Test separate appointments: for one patient with two appointments and SMS consent, run the job and assert one SMS per appointment, two in total, and two stored records.

## Validation Strategy
* AC-1: Given an appointment with an email reminder already sent, after the polling job runs again the email send count for that appointment is still one and exactly one email reminder record is stored for it.
* AC-2: Given an appointment with email and SMS consent and only email sent, after the polling job runs exactly one SMS is sent and stored for that appointment and the email send count stays at one.
* AC-3: When two polling runs process the same appointment and channel at the same time, the store holds exactly one reminder record for that pair and exactly one message is sent on that channel.
* AC-4: Given one patient with two appointments and SMS consent, after the polling job runs one SMS is sent for each appointment, two in total, with one stored record per appointment.

## Checklist
- [ ] Each of AC-1 to AC-4 has at least one automated backend test.
- [ ] The tests assert exact counts of reminders sent and stored per appointment and channel.
- [ ] The concurrency test runs two polling runs at the same time and passes reliably.
- [ ] All tests pass against the uniqueness enforcement and send-once behaviour from the dependency tasks.

## Dependencies
* TASK-033
* TASK-034
* TASK-035

## Impact
- **UI impact**: No
- **AI impact**: No

## Tasks

| Task ID | Title | Layer | Status |
|---|---|---|---|
| TASK-033 | Enforce one stored reminder per appointment and channel | database | passed |
| TASK-034 | Make the reminder polling job send once per appointment and channel | backend | passed |
| TASK-035 | Skip reminder send when a concurrent run already claimed it | backend | passed |
| TASK-036 | Test that each appointment and channel gets exactly one reminder | backend | passed |

## Acceptance criteria

| Acceptance criterion | Implemented by | Verified by |
|---|---|---|
| AC-1 | TASK-033, TASK-034, TASK-036 | TASK-033, TASK-034, TASK-036 |
| AC-2 | TASK-034, TASK-036 | TASK-034, TASK-036 |
| AC-3 | TASK-033, TASK-035, TASK-036 | TASK-033, TASK-035, TASK-036 |
| AC-4 | TASK-033, TASK-034, TASK-036 | TASK-033, TASK-034, TASK-036 |

## Not verified

Every acceptance criterion is verified.

## Delivery order

1. TASK-033
2. TASK-034
3. TASK-035
4. TASK-036

## Interface contract

None. The tasks name no public surface, so no coding lane can start from them.

## Dropped

None.

## Unresolved ids

None.

## Likely duplicates (advisory)

None.
