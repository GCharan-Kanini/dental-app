# User stories for EP-004: Automated appointment reminders

## US-035: Patient receives an automatic email reminder of an upcoming appointment

| Points | Epic | Requirements |
| --- | --- | --- |
| 5 | EP-004 | FR-052, UC-017, TR-056 |

As a patient with an upcoming appointment, I want to receive an email reminder of my appointment without the clinic having to send it, so that I know the date, time and clinic of my appointment and do not miss it.

### Acceptance criteria

**AC-1**  
Given a patient has an upcoming appointment that is due a reminder and a usable email address on file  
When the reminder is processed  
Then the patient is sent an email reminder of that appointment and no clinic staff member took any action to send it

**AC-2**  
Given a patient is sent an email reminder of an upcoming appointment  
When the patient opens the email  
Then the email shows the appointment date, time, clinic and a signed response link, and contains no other patient or appointment details

**AC-3**  
Given an email reminder is handed to the email service  
When the message is transmitted  
Then the connection to the email service uses TLS 1.2 or later, and a transmission over an older protocol is refused

**AC-4**  
Given an email reminder has been sent for an appointment  
When the email service returns its delivery result  
Then the delivery attempt log holds an entry for that attempt with the service's delivery result

**AC-5**  
Given an email reminder for an appointment has been delivered  
When clinic staff view the appointment's reminder record  
Then the appointment shows that the email reminder was sent

### Edge cases

- The patient's email address is missing or invalid: the email reminder is skipped and the reason is recorded against the appointment.
- Email delivery fails: the failure is recorded so staff can see the patient was not reminded by email.
- The email service cannot connect over TLS 1.2 or later: the reminder is not sent over a weaker connection.
- The appointment details hold more than the date, time and clinic: the email still carries only the date, time, clinic and signed response link.

## US-036: Patient receives an automatic SMS reminder of an upcoming appointment

| Points | Epic | Requirements |
| --- | --- | --- |
| 3 | EP-004 | FR-053, UC-017, TR-057 |

As a patient with an upcoming appointment, I want to receive an SMS reminder of my appointment without the clinic having to send it by hand, so that I know the date, time and clinic of my appointment and can respond through the link.

### Acceptance criteria

**AC-1**  
Given a patient has an upcoming appointment that is due a reminder and a valid mobile number on file  
When the reminder process runs  
Then the patient receives an SMS reminder for that appointment with no clinic staff action

**AC-2**  
Given an SMS reminder is sent for an upcoming appointment  
When the patient reads the message  
Then the message shows the appointment date, time, clinic and a signed response link, and no other patient or appointment detail

**AC-3**  
Given an SMS reminder is handed to the SMS service  
When the message is transmitted  
Then the connection to the SMS service uses TLS 1.2 or later, and a connection offering only an older version is refused

**AC-4**  
Given an SMS reminder attempt has been made for an appointment  
When the SMS service returns its delivery result  
Then the delivery attempt log holds that result for the attempt, recorded against the appointment

**AC-5**  
Given an SMS reminder has been delivered for an appointment  
When clinic staff view the appointment's reminder record  
Then the SMS channel is shown as sent for that appointment

### Edge cases

- The patient's mobile number is missing or invalid: the SMS reminder is skipped and the reason recorded, while the email reminder still goes ahead.
- SMS delivery fails: the failure is recorded so staff can see the patient was not reminded by SMS.
- The email reminder fails or is skipped: the SMS reminder is still sent.
- The appointment details include more than date, time and clinic: only those, plus the signed response link, go into the message.

Depends on: US-035

## US-037: Reminders reach patients on time at the set lead time

| Points | Epic | Requirements |
| --- | --- | --- |
| 5 | EP-004 | NFR-053, TR-055 |

As a patient with an upcoming appointment, I want each reminder to be found and sent close to the lead time the clinic owner has set, so that I am reminded of my appointment at the expected time without clinic staff sending it by hand.

### Acceptance criteria

**AC-1**  
Given the owner has set a reminder lead time and an appointment has just reached that lead time  
When 15 minutes pass  
Then the reminder search has run at least once during those 15 minutes

**AC-2**  
Given an appointment reaches the owner-set lead time and the patient has recorded consent and a usable email address  
When the reminder becomes due  
Then the email reminder is handed to the email service no later than 15 minutes after its due time

**AC-3**  
Given an appointment reaches the owner-set lead time and the patient has recorded consent and a usable mobile number  
When the reminder becomes due  
Then the SMS reminder is handed to the SMS service no later than 15 minutes after its due time

**AC-4**  
Given an appointment starts later than the owner-set lead time from now  
When the reminder search runs  
Then no reminder is handed to the email or SMS service for that appointment

**AC-5**  
Given the owner changes the reminder lead time  
When the next reminder search runs  
Then appointments are selected for reminders using the new lead time

### Edge cases

- An appointment that becomes due between two searches is still handed over within 15 minutes of its due time.
- A channel without recorded consent or without usable contact details is not handed to the email or SMS service.
- A reminder already claimed for an appointment and channel is not handed over again by a later search or a parallel search.
- An appointment exactly at the lead-time boundary is selected in the search that runs at or after its due time.

Depends on: US-035, US-036

## US-038: Reminders go only on channels the patient consented to

| Points | Epic | Requirements |
| --- | --- | --- |
| 3 | EP-004 | NFR-068 |

As a patient, I want to get appointment reminders only on the email or SMS channels I have consented to, so that my contact details are used only as I agreed, in line with HIPAA and GDPR.

### Acceptance criteria

**AC-1**  
Given a patient with an upcoming appointment has recorded consent for email but no recorded consent for SMS  
When the appointment's reminders come due  
Then an email reminder is sent and no SMS reminder is sent for that appointment

**AC-2**  
Given a patient with an upcoming appointment has recorded consent for SMS but no recorded consent for email  
When the appointment's reminders come due  
Then an SMS reminder is sent and no email reminder is sent for that appointment

**AC-3**  
Given a patient with an upcoming appointment has no recorded consent for either email or SMS  
When the appointment's reminders come due  
Then no reminder is sent on any channel for that appointment

**AC-4**  
Given a patient's consent record and contact record were created less than 6 years ago  
When a clinic staff member looks up that patient's consent and contact records  
Then both records are still held and can be retrieved

### Edge cases

- The patient has a usable email address or mobile number but no recorded consent for that channel, so no reminder goes on that channel.
- Consent is recorded for one channel only, so the reminder goes on that channel alone.
- A consent or contact record is close to the 6-year retention limit and must still be retrievable until the full period has passed.

Depends on: US-035, US-036

## US-039: Clinic staff see why a reminder was skipped for an appointment

| Points | Epic | Requirements |
| --- | --- | --- |
| 3 | EP-004 | FR-054, FR-055 |

As a clinic staff member, I want a reminder to be skipped with its reason recorded against the appointment when the patient has no usable email address or mobile number, so that I can see why a patient was not reminded on that channel and correct their contact details.

### Acceptance criteria

**AC-1**  
Given an appointment whose patient has no usable email address on file and whose email reminder is due  
When the reminder run processes the due email reminder  
Then no email reminder is sent and the appointment shows the email reminder as skipped with the reason that no usable email address was on file

**AC-2**  
Given an appointment whose patient has no usable mobile number on file and whose SMS reminder is due  
When the reminder run processes the due SMS reminder  
Then no SMS reminder is sent and the appointment shows the SMS reminder as skipped with the reason that no usable mobile number was on file

**AC-3**  
Given an appointment whose patient has no usable email address but a usable mobile number, with both reminders due and both channels consented  
When the reminder run processes the due reminders  
Then the SMS reminder is sent and only the email reminder is recorded as skipped against the appointment

**AC-4**  
Given an appointment whose patient has a usable email address but no usable mobile number, with both reminders due and both channels consented  
When the reminder run processes the due reminders  
Then the email reminder is sent and only the SMS reminder is recorded as skipped against the appointment

### Edge cases

- The patient has neither a usable email address nor a usable mobile number, so both reminders are skipped and each has its own reason recorded
- The patient has an email address or mobile number on file that is not usable, which is treated the same as having none
- A skipped reminder is recorded once against the appointment and not recorded again on later polling runs

Depends on: US-035, US-036

## US-040: Failed reminder deliveries are retried and recorded for clinic staff

| Points | Epic | Requirements |
| --- | --- | --- |
| 5 | EP-004 | NFR-059, TR-059 |

As a clinic receptionist, I want failed email and SMS reminder deliveries to be retried automatically and, if they still fail, recorded as failed against the appointment, so that a temporary delivery problem still reaches the patient and I can see which patients did not get their reminder.

### Acceptance criteria

**AC-1**  
Given an email reminder for an appointment whose first delivery attempt failed  
When the retry is attempted after a delay and succeeds  
Then the reminder is delivered to the patient and the delivery attempt log shows both the failed and the successful attempt

**AC-2**  
Given an SMS reminder whose delivery has failed and been retried once  
When the next retry is scheduled  
Then the delay before it is longer than the delay before the previous retry

**AC-3**  
Given a reminder delivery that keeps failing  
When the third retry fails  
Then no further retry is attempted for that reminder

**AC-4**  
Given a reminder delivery whose last retry has failed  
When clinic staff view the appointment  
Then the reminder delivery for that channel is shown as failed

**AC-5**  
Given a reminder delivery that has been attempted several times  
When the delivery attempt log is reviewed  
Then every attempt, including the first, appears in the log against the appointment

### Edge cases

- The first delivery attempt succeeds, so no retry is made
- A retry succeeds on the third and final retry, so the delivery is not recorded as failed
- Email delivery fails while SMS delivery for the same appointment succeeds; only the email delivery is retried and recorded as failed
- A retry must not produce a second delivered reminder for the same appointment and channel

Depends on: US-035, US-036

## US-041: Clinic staff see which reminders failed after the last attempt

| Points | Epic | Requirements |
| --- | --- | --- |
| 3 | EP-004 | FR-056, FR-057 |

As a clinic staff member, I want to see against an appointment when its email or SMS reminder could not be delivered, so that I know the patient was not reminded on that channel.

### Acceptance criteria

**AC-1**  
Given an appointment whose email reminder has reached its last delivery attempt  
When that last email delivery attempt fails  
Then the appointment shows a failed email reminder, telling clinic staff the patient was not reminded by email

**AC-2**  
Given an appointment whose SMS reminder has reached its last delivery attempt  
When that last SMS delivery attempt fails  
Then the appointment shows a failed SMS reminder, telling clinic staff the patient was not reminded by SMS

**AC-3**  
Given an appointment whose email reminder failed on its last attempt and whose SMS reminder was delivered  
When a clinic staff member views the appointment  
Then the appointment shows the email reminder as failed and does not show the SMS reminder as failed

### Edge cases

- Email and SMS deliveries for the same appointment both fail, so a failure is recorded for each channel separately.
- A delivery attempt fails but retries remain, so the appointment is not yet recorded as failed.
- The failure is recorded only once per channel for an appointment, even across polling runs, restarts and parallel workers.

Depends on: US-040

## US-042: Patient never receives a duplicate reminder for one appointment

| Points | Epic | Requirements |
| --- | --- | --- |
| 5 | EP-004 | NFR-060 |

As a patient with an upcoming appointment, I want to receive no more than one reminder per appointment on each channel I consented to, so that I am not confused or annoyed by repeated messages about the same appointment.

### Acceptance criteria

**AC-1**  
Given a patient's appointment whose email reminder was already handed to the email service in an earlier polling run  
When the next polling run processes due reminders  
Then no second email reminder is sent for that appointment

**AC-2**  
Given a polling run that stops after an appointment's SMS reminder was handed to the SMS service  
When the reminder process restarts and runs again  
Then the patient has exactly one SMS reminder recorded for that appointment

**AC-3**  
Given two workers processing due reminders at the same time and both picking up the same appointment's email reminder  
When both workers try to send that reminder  
Then exactly one email reminder is sent for that appointment

**AC-4**  
Given a patient consented to both email and SMS and the email reminder for an appointment has been sent  
When the SMS reminder for the same appointment comes due  
Then one SMS reminder is sent, so the patient has one reminder on each consented channel

### Edge cases

- A restart happens after a reminder is handed to the delivery service but before the polling run finishes
- Two or more parallel workers select the same due reminder at the same moment
- A delivery retry for a failed reminder must not count as or create a second reminder
- A channel without recorded consent receives no reminder at all

Depends on: US-037

## US-043: Reminders keep up at twice the clinic's peak appointment volume

| Points | Epic | Requirements |
| --- | --- | --- |
| 5 | EP-004 | NFR-056 |

As a clinic manager, I want every reminder due in a polling run to be sent within that run even on our busiest days, so that patients still hear about their appointments on time and booking stays responsive for staff and patients.

### Acceptance criteria

**AC-1**  
Given a polling run in which the number of due reminders equals twice the clinic's highest daily appointment volume  
When the polling run executes  
Then every reminder due in that run has been handed to the email or SMS service before the run ends, and none is carried over to the next run

**AC-2**  
Given booking functions with a measured response time under normal load  
When a polling run sends reminders at twice the clinic's highest daily appointment volume while bookings are made  
Then the booking functions respond no slower than their measured response time under normal load

**AC-3**  
Given a polling run at twice the clinic's highest daily appointment volume that includes reminders already sent on a channel  
When the polling run executes  
Then no appointment receives more than one reminder per consented channel

### Edge cases

- Due reminders exceed twice the highest daily volume: the run's outcome for reminders that are not sent in time is not stated by the requirement and needs owner confirmation.
- Reminder sending runs during peak booking hours and must not slow booking.
- Several workers process the same run in parallel at peak volume and must not send duplicate reminders.

Depends on: US-037

## Stories

| Story ID | Title | Points | Status | Ready |
|---|---|---|---|---|
| US-035 | Patient receives an automatic email reminder of an upcoming appointment | 5 | passed | Yes |
| US-036 | Patient receives an automatic SMS reminder of an upcoming appointment | 3 | passed | Yes |
| US-037 | Reminders reach patients on time at the set lead time | 5 | passed | Yes |
| US-038 | Reminders go only on channels the patient consented to | 3 | passed | Yes |
| US-039 | Clinic staff see why a reminder was skipped for an appointment | 3 | passed | Yes |
| US-040 | Failed reminder deliveries are retried and recorded for clinic staff | 5 | passed | Yes |
| US-041 | Clinic staff see which reminders failed after the last attempt | 3 | passed | Yes |
| US-042 | Patient never receives a duplicate reminder for one appointment | 5 | passed | Yes |
| US-043 | Reminders keep up at twice the clinic's peak appointment volume | 5 | passed | Yes |

## Coverage

| Requirement | Stories |
|---|---|
| FR-052 | US-035 |
| FR-053 | US-036 |
| FR-054 | US-039 |
| FR-055 | US-039 |
| FR-056 | US-041 |
| FR-057 | US-041 |
| UC-017 | US-035, US-036 |
| NFR-053 | US-037 |
| NFR-056 | US-043 |
| NFR-059 | US-040 |
| NFR-060 | US-042 |
| NFR-068 | US-038 |
| TR-055 | US-037 |
| TR-056 | US-035 |
| TR-057 | US-036 |
| TR-059 | US-040 |

## Delivery order

1. US-035
2. US-036
3. US-037, US-038, US-039, US-040
4. US-041, US-042, US-043

## Not ready

Every story is ready.

## Dropped

None.

## Unresolved ids

None.

## Likely duplicates (advisory)

- US-035 and US-036
