# User stories for EP-002: Existing system behaviour preserved

## US-020: Staff booking produces the same appointment as before

| Points | Epic | Requirements |
| --- | --- | --- |
| 3 | EP-002 | FR-068 |

As a reception staff member, I want to book an appointment and get the same outcome the clinic system gave before reminders and patient responses were added, so that the clinic keeps the booking behaviour it relies on today while gaining reminders.

### Acceptance criteria

**AC-1**  
Given a reception staff member books an appointment for a patient with a chosen date, time and details that the system accepted before reminders and patient responses were added  
When the staff member completes the booking  
Then the appointment is stored with the same date, time, patient and details as the booking produced before the feature

**AC-2**  
Given a reception staff member attempts a booking that the system refused before reminders and patient responses were added  
When the staff member submits the booking  
Then the booking is refused in the same way as before the feature and no appointment is stored

**AC-3**  
Given reminders and patient responses are enabled and a reception staff member books an appointment  
When the booking completes  
Then the stored appointment matches the appointment recorded for the same booking with reminders and patient responses not added

### Edge cases

- A booking the system refused before the feature is still refused and leaves no appointment stored.
- A booking made while reminders are active produces an appointment no different from one made before the feature existed.

## US-021: Staff edit an appointment and get the same result as before

| Points | Epic | Requirements |
| --- | --- | --- |
| 3 | EP-002 | FR-068 |

As a clinic reception staff member, I want to change an existing appointment and get the same result the system gave before reminders were added, so that I can keep managing the schedule the way I rely on today without surprises from the new feature.

### Acceptance criteria

**AC-1**  
Given a reception staff member is signed in and an existing appointment is booked for a patient  
When the staff member changes the appointment's date and time to a slot the system accepted for such an edit before the reminder feature  
Then the appointment shows the new date and time, the same outcome the system produced for that edit before reminders and patient responses were added

**AC-2**  
Given a reception staff member is signed in and an existing appointment is booked for a patient  
When the staff member makes an edit that the system rejected before the reminder feature  
Then the edit is refused with the same outcome as before, and the appointment keeps its original details

**AC-3**  
Given an appointment has a reminder scheduled or a patient response recorded  
When a reception staff member edits that appointment  
Then the edit produces the same appointment outcome the system produced for the same edit before reminders and patient responses were added

### Edge cases

- An appointment that already has a reminder sent or a patient response recorded is edited by staff
- A staff edit that breaks an existing booking rule must be rejected the same way as before
- A reminder send or response processing that fails during or after a staff edit must leave the appointment record unchanged

## US-022: Staff cancelling an appointment gives the same outcome as before

| Points | Epic | Requirements |
| --- | --- | --- |
| 2 | EP-002 | FR-068 |

As a clinic reception staff member, I want to cancel a patient's appointment and get the same result I got before reminders and patient responses were added, so that the clinic keeps relying on its existing cancellation process without any change in outcome.

### Acceptance criteria

**AC-1**  
Given a booked appointment exists that reception staff could cancel before reminders and patient responses were added  
When reception staff cancel that appointment  
Then the appointment shows the same cancelled status and details that the Dental Clinic Management System recorded for a staff cancellation before the feature

**AC-2**  
Given an appointment that the Dental Clinic Management System refused to let staff cancel before reminders and patient responses were added  
When reception staff try to cancel that appointment  
Then the cancellation is refused with the same result as before the feature and the appointment stays unchanged

**AC-3**  
Given a booked appointment for which a reminder has already been sent to the patient  
When reception staff cancel that appointment  
Then the appointment shows the same cancelled outcome a staff cancellation produced before reminders existed

### Edge cases

- Staff cancel an appointment that already has a reminder sent or a patient response recorded; the outcome must match the pre-feature outcome.
- Staff try to cancel an appointment the system refused to cancel before; the refusal must be unchanged.
- Sending a reminder or processing a patient response fails while staff cancel; the appointment and patient records must stay as the cancellation leaves them.

## US-023: Patient cancellation from a reminder follows the same booking rules

| Points | Epic | Requirements |
| --- | --- | --- |
| 3 | EP-002 | FR-069 |

As a patient, I want my cancellation from a reminder to be checked against the clinic's booking rules exactly as a staff cancellation is, so that the clinic's schedule stays consistent and I get the same result staff would get for that cancellation.

### Acceptance criteria

**AC-1**  
Given a patient has received a reminder for an appointment and cancelling that appointment would break a booking rule of the signed requirements  
When the patient cancels the appointment from the reminder  
Then the cancellation is rejected with the same outcome a staff cancellation breaking that rule receives

**AC-2**  
Given a patient's cancellation from a reminder has been rejected because it breaks a booking rule  
When staff view the appointment record  
Then the appointment is still booked with its original date, time and details unchanged

**AC-3**  
Given a patient has received a reminder for an appointment and cancelling it breaks no booking rule  
When the patient cancels the appointment from the reminder  
Then the cancellation is accepted, just as a staff cancellation of that appointment would be

### Edge cases

- A cancellation that breaks more than one booking rule is rejected the same way staff would be rejected for that change.
- A cancellation that breaks a booking rule leaves the appointment and patient records unchanged.
- Processing of the cancellation response fails to complete partway, leaving the appointment and patient records unchanged.

## US-024: Patient reschedule breaking a booking rule is rejected like staff changes

| Points | Epic | Requirements |
| --- | --- | --- |
| 3 | EP-002 | FR-069 |

As a patient, I want my reschedule from a reminder to be rejected when it breaks a booking rule, the same way a staff change would be, so that the clinic's booking rules apply equally to everyone and my booking stays valid.

### Acceptance criteria

**AC-1**  
Given a patient has received a reminder for a booked appointment, and a staff change to the same new time would be rejected because it breaks a booking rule of the signed requirements  
When the patient reschedules the appointment to that new time from the reminder  
Then the reschedule is rejected with the same outcome a staff change breaking that booking rule receives

**AC-2**  
Given a patient's reschedule from a reminder has been rejected because it breaks a booking rule  
When staff view the patient's appointment  
Then the appointment shows its original date and time, unchanged by the rejected reschedule

**AC-3**  
Given a patient has received a reminder for a booked appointment, and the requested new time breaks no booking rule of the signed requirements  
When the patient reschedules the appointment to that new time from the reminder  
Then the reschedule is not rejected by the booking rule check

### Edge cases

- A reschedule that breaks more than one booking rule is rejected as a staff change breaking those rules would be.
- Processing of the reschedule fails partway through, and the appointment and patient records stay unchanged.
- A rejected reschedule leaves the original appointment in place rather than cancelling it.

## US-025: Appointment and patient records stay unchanged when a reminder fails to send

| Points | Epic | Requirements |
| --- | --- | --- |
| 3 | EP-002 | FR-070 |

As a clinic receptionist, I want the clinic's appointment and patient records to stay exactly as they were when sending a reminder fails to complete, so that I can keep relying on the bookings and patient details I work with, even when a reminder goes wrong.

### Acceptance criteria

**AC-1**  
Given a booked appointment for a patient is due a reminder  
When sending the reminder for that appointment fails to complete  
Then the appointment shows the same date, time, status and details as before the send was attempted

**AC-2**  
Given a patient with an upcoming appointment is due a reminder  
When sending the reminder to that patient fails to complete  
Then the patient's record shows the same details as before the send was attempted

**AC-3**  
Given several appointments are due reminders and sending fails to complete for one of them  
When the receptionist opens the appointments after the failed send  
Then every appointment, including the one whose reminder failed, shows the same details it had before the reminders were sent

### Edge cases

- The send fails partway through, after it has started but before it completes; records must still be unchanged.
- The send fails for one appointment while others in the same run succeed; only the failure must leave its records untouched.
- The appointment belongs to a patient with more than one booking; none of that patient's other appointments change.

## US-026: Clinic records stay unchanged when a patient response fails to process

| Points | Epic | Requirements |
| --- | --- | --- |
| 3 | EP-002 | FR-070 |

As a clinic receptionist, I want appointment and patient records to stay exactly as they were when a patient's response fails to process, so that the clinic can keep relying on its booking records without finding partial or wrong changes.

### Acceptance criteria

**AC-1**  
Given a patient has a booked appointment and sends a response to its reminder  
When processing the patient's response fails to complete  
Then the appointment shows the same date, time, status and details as before the response

**AC-2**  
Given a patient with stored patient details sends a response to an appointment reminder  
When processing the patient's response fails to complete  
Then the patient's record shows the same details as before the response

**AC-3**  
Given a patient sends a cancellation or reschedule response for a booked appointment  
When processing that response fails partway through  
Then no part of the requested cancellation or reschedule is applied to the appointment

### Edge cases

- Processing fails after part of the patient's requested change was started: no part of the change remains on the appointment or patient record.
- Processing of a cancellation response fails: the appointment stays booked as it was.
- Processing of a reschedule response fails: the appointment keeps its original date and time.

## US-027: Existing clinic records and booking stay intact after the reminder release

| Points | Epic | Requirements |
| --- | --- | --- |
| 8 | EP-002 | NFR-062, NFR-070, TR-050, TR-062, TR-064 |

As a clinic administrator, I want the reminder and patient response release to go live without changing our existing appointments, patients or booking behaviour, so that the clinic gains reminders without losing or altering any booking functionality it relies on today.

### Acceptance criteria

**AC-1**  
Given the clinic has existing appointment and patient records before the reminder and response release  
When the release is deployed and its schema changes are applied  
Then every existing appointment and patient record holds the same values as before the deployment

**AC-2**  
Given a release of the reminder and response modules adds schema changes  
When the deployment runs  
Then the schema changes are applied as versioned migrations that only add to the existing schema and remove or alter no existing data

**AC-3**  
Given the reminder and patient response modules are added to the existing Dental Clinic Management System  
When the release is reviewed against the existing module interfaces  
Then the reminder and response modules are separate modules and no existing module interface has changed

**AC-4**  
Given the reminder or response module needs to create, change or cancel a booking  
When it performs that booking action  
Then the action goes through the existing booking logic's current interfaces and follows the same booking rules as staff actions

**AC-5**  
Given a new build of the reminder and response modules is ready  
When the automated pipeline runs before deployment  
Then the build is deployed only if its unit tests reach at least 80% line coverage of the new code

**AC-6**  
Given a new build of the reminder and response modules is ready  
When the regression tests of the existing staff booking, editing and cancelling actions fail  
Then the pipeline stops and the build is not deployed

**AC-7**  
Given an appointment has had a patient response processed after the release  
When the appointment record is compared with its state before the release  
Then only the status change made by the patient response differs and all other fields are unchanged

### Edge cases

- A migration fails partway through a deployment: existing appointment and patient records must remain unchanged.
- Unit test line coverage of the new code falls below 80%: the build must not be deployed.
- A regression test of an existing staff booking action fails: the build must not be deployed.
- A patient response changes an appointment status: that status change is the only permitted change to existing records.
- Sending a reminder or processing a response fails to complete: appointment and patient records stay unchanged.

Depends on: US-020, US-021, US-022

## Stories

| Story ID | Title | Points | Status | Ready |
|---|---|---|---|---|
| US-020 | Staff booking produces the same appointment as before | 3 | passed | Yes |
| US-021 | Staff edit an appointment and get the same result as before | 3 | passed | Yes |
| US-022 | Staff cancelling an appointment gives the same outcome as before | 2 | passed | Yes |
| US-023 | Patient cancellation from a reminder follows the same booking rules | 3 | passed | Yes |
| US-024 | Patient reschedule breaking a booking rule is rejected like staff changes | 3 | passed | Yes |
| US-025 | Appointment and patient records stay unchanged when a reminder fails to send | 3 | passed | Yes |
| US-026 | Clinic records stay unchanged when a patient response fails to process | 3 | passed | Yes |
| US-027 | Existing clinic records and booking stay intact after the reminder release | 8 | passed | Yes |

## Coverage

| Requirement | Stories |
|---|---|
| FR-068 | US-020, US-021, US-022 |
| FR-069 | US-023, US-024 |
| FR-070 | US-025, US-026 |
| NFR-062 | US-027 |
| NFR-070 | US-027 |
| TR-050 | US-027 |
| TR-062 | US-027 |
| TR-064 | US-027 |

## Delivery order

1. US-020, US-021, US-022, US-023, US-024, US-025, US-026
2. US-027

## Not ready

Every story is ready.

## Dropped

None.

## Unresolved ids

None.

## Likely duplicates (advisory)

- US-025 and US-026
