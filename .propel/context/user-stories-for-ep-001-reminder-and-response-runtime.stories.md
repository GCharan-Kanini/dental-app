# User stories for EP-001: Reminder and response runtime platform

## US-012: Patient response page stays available 99.9% of each month

| Points | Epic | Requirements |
| --- | --- | --- |
| 5 | EP-001 | NFR-057, TR-054, TR-051 |

As a patient, I want to open the response page and confirm, cancel or reschedule my appointment at almost any time, so that I can answer a reminder when it suits me without the page being unavailable.

### Acceptance criteria

**AC-1**  
Given A calendar month has ended and no maintenance was announced for it  
When Availability of the patient response page and the reminder job is measured for that month  
Then Measured availability for each is at least 99.9% of the month

**AC-2**  
Given Maintenance was announced in advance for part of a calendar month  
When Monthly availability is calculated  
Then The announced maintenance time is excluded from the calculation and the 99.9% target is applied to the remaining time

**AC-3**  
Given The response service is running with more than one replica  
When One replica stops responding while a patient opens the response page  
Then The page still opens and the patient can confirm, cancel or reschedule through the remaining replicas

**AC-4**  
Given The reminder workers are running as containers and reminder volume rises  
When The load on the workers increases  
Then Additional reminder workers start and the reminder job keeps running without being interrupted

**AC-5**  
Given The reminder module and patient response handling are deployed  
When An operator reviews how they run  
Then The reminder workers and the patient response service run as containers on the container hosting platform, and the reminder module, response handling and background processing are part of the existing system's Python backend

### Edge cases

- Announced maintenance is excluded from the 99.9% monthly availability; unannounced downtime counts against it.
- The loss of a single response service replica must not make the response page unavailable.
- The target covers both the patient response page and the reminder job.
- A rise in reminder volume must be absorbed by adding reminder workers, not by slowing sending.

## US-013: Reminders keep sending on schedule during peak appointment volume

| Points | Epic | Requirements |
| --- | --- | --- |
| 5 | EP-001 | TR-054, TR-051, NFR-057 |

As a patient with an upcoming appointment, I want my reminder to arrive and my response page to open even when many reminders are being sent, so that I can confirm, cancel or reschedule my appointment without missing a reminder.

### Acceptance criteria

**AC-1**  
Given the reminder job is running with its normal number of reminder workers  
When the number of reminders due to send rises to peak volume  
Then additional reminder workers start, and the reminder worker count is higher than before the rise

**AC-2**  
Given the patient response service is running with more than one replica  
When one response service replica is stopped  
Then a patient opening a response link still sees the response page

**AC-3**  
Given a calendar month has ended with no announced maintenance  
When an operator reviews that month's availability for the response page and the reminder job  
Then each shows availability of at least 99.9% for the month

**AC-4**  
Given a calendar month included an announced maintenance window  
When the month's availability is calculated  
Then the time inside the announced maintenance window is left out of the 99.9% availability calculation

**AC-5**  
Given an appointment is due for an automatic reminder  
When the reminder job processes it  
Then the reminder is produced by the reminder module within the existing system's backend, and the patient's confirm, cancel and reschedule responses are handled by that same backend

### Edge cases

- Peak volume arrives while reminder workers are still starting up.
- Only one response service replica is left running when another fails.
- Announced maintenance falls partly inside a calendar month boundary.
- Availability falls below 99.9% in a month.

## US-014: Reminder and response records are kept encrypted with point-in-time backups

| Points | Epic | Requirements |
| --- | --- | --- |
| 3 | EP-001 | TR-053 |

As a clinic platform operator, I want appointment status changes, consent, contact details, delivery attempts, reminder uniqueness and response link records kept encrypted at rest with automated point-in-time backups, so that patient reminder and response data stays protected and can be restored after a failure.

### Acceptance criteria

**AC-1**  
Given a patient's appointment status changes, consent, contact details and a delivery attempt have been recorded  
When the operator inspects the stored reminder and response data  
Then each of these records is present and retrievable for that appointment

**AC-2**  
Given a reminder has been recorded as sent for an appointment and a response link has been issued  
When the operator inspects the stored records for that appointment  
Then exactly one reminder uniqueness record and the response link record are stored for it

**AC-3**  
Given reminder and response records are stored  
When the operator checks the storage encryption setting  
Then encryption at rest is shown as enabled for the store holding these records

**AC-4**  
Given reminder and response records are stored  
When the operator checks the backup configuration  
Then automated point-in-time backups are shown as enabled

**AC-5**  
Given automated point-in-time backups are enabled and records were written before a chosen moment  
When the operator restores the data to that moment  
Then the records written before that moment are present in the restored data

### Edge cases

- A write of a reminder or response record fails part way; no partial record is left stored.
- A second reminder record is attempted for an appointment that already has one; the uniqueness record prevents a duplicate.
- A restore is requested to a moment outside the available backup window; the restore is refused.

## US-015: Operators restore service within 4 hours losing at most 15 minutes

| Points | Epic | Requirements |
| --- | --- | --- |
| 5 | EP-001 | NFR-058, TR-053, TR-054 |

As a operator of the reminder and response service, I want to restore the response page and the reminder job after a failure from the most recent recovery point, so that patients can keep responding and receiving reminders with at most 15 minutes of data lost and no reminder sent twice.

### Acceptance criteria

**AC-1**  
Given the reminder and response data has been stored with automated point-in-time backups and a failure has made the response page and reminder job unavailable  
When the operator restores the data to the latest available recovery point  
Then every appointment status change, reminder and response recorded more than 15 minutes before the failure is present after the restore

**AC-2**  
Given a failure has made the response page and the reminder job unavailable  
When the operator completes the recovery  
Then the response page accepts patient responses and the reminder job sends due reminders no later than 4 hours after the failure began

**AC-3**  
Given a reminder for an appointment was sent before the failure and its uniqueness record is within the restored data  
When the reminder job runs again after recovery  
Then no second reminder is sent for that appointment

**AC-4**  
Given the response service runs as multiple replicas and one replica fails  
When a patient opens their response link  
Then the response page is served by a remaining replica and the patient's response is recorded

**AC-5**  
Given the reminder workers are restored after a failure with a backlog of due reminders  
When the reminder workers scale out to process the backlog  
Then no due reminder in the backlog is sent more than once

### Edge cases

- A failure occurs between a reminder being sent and its send being recorded, so the restored data may not show it as sent; the story must still not send it twice.
- Data written in the last 15 minutes before the failure may be lost and must be accepted as the maximum loss, not more.
- Recovery that would exceed 4 hours must be visible to the operator as a missed target.
- Patient responses submitted during the outage cannot be recorded until the response page is restored.
- Only some reminder workers or response replicas fail while others keep running.

Depends on: US-014

## US-016: Patients receive no duplicate reminders after service is restored

| Points | Epic | Requirements |
| --- | --- | --- |
| 3 | EP-001 | NFR-058, TR-053 |

As a patient with an upcoming appointment, I want to receive each appointment reminder only once, even when the reminder service recovers from a failure, so that I am not confused or annoyed by repeated reminders for the same appointment.

### Acceptance criteria

**AC-1**  
Given a reminder for an appointment was sent and recorded as sent before a failure, and the stored records were restored from a point-in-time backup  
When reminder sending resumes after the service is restored  
Then no second reminder is sent for that appointment and the delivery attempt log shows a single send for it

**AC-2**  
Given a reminder for an appointment was due but not yet recorded as sent when the failure occurred  
When reminder sending resumes after the service is restored  
Then exactly one reminder is sent for that appointment and one uniqueness record exists for it

**AC-3**  
Given the stored data has been restored from a point-in-time backup after a failure  
When an operator checks the restored records  
Then the appointment status changes, consent, contact details, delivery attempt log, reminder uniqueness and response link records are all present up to the restore point

**AC-4**  
Given the reminder records are stored  
When an operator checks the storage configuration  
Then encryption at rest and automated point-in-time backups are shown as enabled

### Edge cases

- A reminder sent in the up to 15 minutes of data lost before the restore point has no uniqueness record after recovery, so a duplicate could be sent
- A reminder whose send was in progress when the failure occurred
- Several reminder workers resuming at once after recovery and picking up the same appointment
- Sending resumes while the restore is still incomplete

Depends on: US-015

## US-017: Operators trace every reminder send, skip, failure and response by appointment

| Points | Epic | Requirements |
| --- | --- | --- |
| 3 | EP-001 | NFR-069, TR-063 |

As a operator, I want to follow each reminder send, skip, failed attempt and patient response by appointment id and outcome, and be alerted when sending stalls or fails too often, so that I can find and fix reminder problems quickly without exposing patients' contact details.

### Acceptance criteria

**AC-1**  
Given a reminder worker sends a reminder for an appointment  
When the send completes  
Then a structured log entry with the appointment id and the outcome sent is recorded and the send metric increases by one

**AC-2**  
Given a reminder worker decides not to send a reminder for an appointment  
When the reminder is skipped  
Then a structured log entry with the appointment id and the outcome skipped is recorded and the skip metric increases by one

**AC-3**  
Given a reminder delivery attempt for an appointment fails  
When the failure is recorded  
Then a structured log entry with the appointment id and the outcome failed is recorded and the failed attempt metric increases by one

**AC-4**  
Given a patient submits a response to a reminder  
When the response service accepts the response  
Then a structured log entry with the appointment id and the response outcome is recorded and the response metric increases by one

**AC-5**  
Given a send, skip, failed attempt or response is logged for a patient who has an email address and a mobile number on file  
When an operator searches the logs for that patient's email address and mobile number  
Then neither the email address nor the mobile number appears in any log entry

**AC-6**  
Given the polling job has completed on schedule until now  
When two consecutive polling intervals pass without the polling job completing  
Then an alert is sent to operators

**AC-7**  
Given reminder delivery attempts are being made within one hour  
When failed attempts exceed 5% of all delivery attempts in that hour  
Then an alert is sent to operators

### Edge cases

- Delivery failures at exactly 5% of attempts in an hour do not trigger the failure alert; only failures above 5% do.
- The polling job missing only one interval does not trigger the polling alert.
- A failed attempt whose error details include an email address or mobile number must still be logged without that contact detail.
- Each of several failed attempts for the same appointment is logged and counted separately.
- A hour with very few delivery attempts still applies the 5% failure threshold to that hour's attempts.

## US-018: Keep patient email addresses and mobile numbers out of logs

| Points | Epic | Requirements |
| --- | --- | --- |
| 2 | EP-001 | NFR-069, TR-063 |

As a operator, I want logs and metrics for reminder activity and patient responses that never contain patients' email addresses or mobile numbers, so that I can trace activity by appointment without exposing patients' contact details.

### Acceptance criteria

**AC-1**  
Given a patient with an email address on record has an appointment due a reminder  
When the reminder is sent by email  
Then the log entry for the send shows the appointment id and outcome and does not contain the patient's email address

**AC-2**  
Given a patient with a mobile number on record has an appointment due a reminder  
When the delivery attempt to the mobile number fails  
Then the log entry for the failed attempt shows the appointment id and outcome and does not contain the patient's mobile number

**AC-3**  
Given a patient has received a reminder for an appointment  
When the patient submits a response  
Then the log entry for the response shows the appointment id and outcome and contains no email address or mobile number

**AC-4**  
Given reminder sends, skips, failed attempts and responses have been recorded  
When an operator views the metrics for that activity  
Then no metric name or value contains an email address or mobile number

**AC-5**  
Given a reminder is skipped for an appointment  
When the skip is logged  
Then the log entry shows the appointment id and outcome and contains no email address or mobile number

### Edge cases

- A delivery failure reason that includes the recipient address or number must still be logged without the email address or mobile number.
- A patient with both an email address and a mobile number on record has neither value written to logs or metrics.
- A send, skip, failed attempt or response with no contact detail at all is still logged with its appointment id and outcome.

Depends on: US-017

## US-019: Operators are alerted when polling stalls or delivery failures spike

| Points | Epic | Requirements |
| --- | --- | --- |
| 5 | EP-001 | NFR-069, TR-063 |

As a platform operator, I want to be alerted when the polling job misses two intervals or when delivery failures exceed 5% of attempts in an hour, so that I can act before patients miss their appointment reminders.

### Acceptance criteria

**AC-1**  
Given the reminder polling job is running on its schedule  
When two consecutive polling intervals pass without the job completing  
Then an alert is raised to operators stating that polling has not completed for two intervals

**AC-2**  
Given the polling job has missed only one interval  
When the next polling run completes on time  
Then no polling alert is raised

**AC-3**  
Given reminder delivery attempts were made in the past hour  
When failed attempts exceed 5% of all attempts in that hour  
Then an alert is raised to operators showing the failure rate for that hour

**AC-4**  
Given reminder delivery attempts were made in the past hour  
When failed attempts are 5% or less of all attempts in that hour  
Then no delivery failure alert is raised

**AC-5**  
Given a polling or delivery failure alert is raised  
When an operator reads the alert  
Then the alert contains no email address or mobile number

### Edge cases

- The failure rate is exactly 5% of attempts in an hour, which is not above the threshold and raises no alert.
- An hour has no delivery attempts, so no failure rate can be computed.
- The polling job misses exactly one interval and then recovers.
- The polling job stays stalled beyond two intervals.
- Metrics come from multiple response service replicas and horizontally scaled reminder workers and must be combined for the hourly rate.

Depends on: US-017

## Stories

| Story ID | Title | Points | Status | Ready |
|---|---|---|---|---|
| US-012 | Patient response page stays available 99.9% of each month | 5 | passed | Yes |
| US-013 | Reminders keep sending on schedule during peak appointment volume | 5 | passed | Yes |
| US-014 | Reminder and response records are kept encrypted with point-in-time backups | 3 | passed | Yes |
| US-015 | Operators restore service within 4 hours losing at most 15 minutes | 5 | passed | Yes |
| US-016 | Patients receive no duplicate reminders after service is restored | 3 | passed | Yes |
| US-017 | Operators trace every reminder send, skip, failure and response by appointment | 3 | passed | Yes |
| US-018 | Keep patient email addresses and mobile numbers out of logs | 2 | passed | Yes |
| US-019 | Operators are alerted when polling stalls or delivery failures spike | 5 | passed | Yes |

## Coverage

| Requirement | Stories |
|---|---|
| TR-051 | US-012, US-013 |
| TR-053 | US-014, US-015, US-016 |
| TR-054 | US-012, US-013, US-015 |
| NFR-057 | US-012, US-013 |
| NFR-058 | US-015, US-016 |
| NFR-069 | US-017, US-018, US-019 |
| TR-063 | US-017, US-018, US-019 |

## Delivery order

1. US-012, US-013, US-014, US-017
2. US-015, US-018, US-019
3. US-016

## Not ready

Every story is ready.

## Dropped

None.

## Unresolved ids

None.

## Likely duplicates (advisory)

None.
