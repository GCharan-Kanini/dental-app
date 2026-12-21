# User stories for EP-DATA: Data foundation for appointment reminders and patient responses

## US-001: Staff see appointment status changes made from reminder responses

| Points | Epic | Requirements |
| --- | --- | --- |
| 3 | EP-DATA | DR-035 |

As a clinic staff member, I want each appointment kept with its patient, time slot and status, and every status change from a reminder response shown in the booking records I already use, so that I always know whether an appointment is booked, confirmed, cancelled or moved without checking anywhere else.

### Acceptance criteria

**AC-1**  
Given an appointment has been booked for a patient in a time slot  
When a clinic staff member opens that appointment in the existing booking records  
Then the record shows the patient, the time slot and the status booked

**AC-2**  
Given a booked appointment has a reminder sent to the patient  
When the patient confirms the appointment through the reminder response  
Then the existing booking records show the appointment's status as confirmed

**AC-3**  
Given a booked appointment has a reminder sent to the patient  
When the patient cancels the appointment through the reminder response  
Then the existing booking records show the appointment's status as cancelled

**AC-4**  
Given a booked appointment has a reminder sent to the patient  
When the patient moves the appointment to another time slot through the reminder response  
Then the existing booking records show the appointment's status as moved

**AC-5**  
Given an appointment's status has been changed from a reminder response  
When a clinic staff member views the booking records  
Then the change is visible without the staff member using any screen or record other than the existing booking records

### Edge cases

- A status value other than booked, confirmed, cancelled or moved is not stored for an appointment.
- An appointment record that existed before reminders were introduced still shows its patient, time slot and status unchanged.
- Every status change from a reminder response reaches the booking records; none is held only outside the records staff use.

## US-002: Each time slot holds one appointment and reschedules move atomically

| Points | Epic | Requirements |
| --- | --- | --- |
| 5 | EP-DATA | DR-042 |

As a patient, I want my booked or rescheduled time slot to be mine alone, and a failed reschedule to leave my original appointment in place, so that I never arrive to find my slot double-booked or my appointment lost.

### Acceptance criteria

**AC-1**  
Given a time slot is already held by a booked appointment  
When a second appointment is booked into the same time slot  
Then the second booking is refused and the slot remains held by the first appointment only

**AC-2**  
Given a patient's appointment holds a time slot  
When the appointment is cancelled  
Then the appointment status shows cancelled and the time slot can be booked by another appointment

**AC-3**  
Given a patient's appointment holds an original slot and the requested new slot is free  
When the patient reschedules to the new slot  
Then the appointment holds the new slot with status moved, and the original slot can be booked by another appointment

**AC-4**  
Given a patient's appointment holds an original slot and the requested new slot is already held by another appointment  
When the patient tries to reschedule to that slot  
Then the reschedule is refused and the appointment keeps its original slot and status

**AC-5**  
Given a patient's appointment holds an original slot and the requested reschedule breaks a booking rule  
When the patient tries to reschedule  
Then the reschedule is refused and the appointment keeps its original slot and status

### Edge cases

- Two reschedule or booking attempts compete for the same free slot at the same moment: only one claims it, and the other leaves its appointment unchanged.
- A reschedule that fails partway never leaves the appointment holding both slots or neither slot.
- Rescheduling into a slot released by a cancellation succeeds once the release has happened.
- A failed slot claim or a broken booking rule leaves the original appointment unchanged.

Depends on: US-001

## US-003: Send reminders only on channels where the patient gave consent

| Points | Epic | Requirements |
| --- | --- | --- |
| 3 | EP-DATA | DR-036 |

As a patient, I want my consent recorded separately for email and SMS, and reminders sent only on channels I consented to, so that I am contacted only in the ways I agreed to.

### Acceptance criteria

**AC-1**  
Given a patient with an appointment  
When the patient's consent for the email channel is recorded  
Then the stored consent shows the patient, the email channel, the consent state and the time it was recorded

**AC-2**  
Given a patient whose consent is recorded as given for email and not given for SMS  
When a reminder is sent for the patient's appointment  
Then a reminder is sent by email and no reminder is sent by SMS

**AC-3**  
Given a patient whose consent for SMS was given earlier and then recorded as not given before the reminder send time  
When a reminder is sent for the patient's appointment  
Then no reminder is sent by SMS

**AC-4**  
Given a patient with no consent recorded for either channel  
When a reminder is sent for the patient's appointment  
Then no reminder is sent on any channel

### Edge cases

- Consent changes between booking and the reminder send time; the state recorded at send time decides.
- A patient has no consent record for a channel; that channel is not used.
- Consent is given on one channel only; the reminder goes out on that channel alone.

## US-004: Staff see every reminder delivery attempt and each failed delivery

| Points | Epic | Requirements |
| --- | --- | --- |
| 5 | EP-DATA | DR-039 |

As a clinic staff member, I want to see a logged outcome for every reminder sent for an appointment on each channel, including deliveries that failed after the automatic retries, so that I can tell which patients were reminded and follow up on any reminder that did not reach them.

### Acceptance criteria

**AC-1**  
Given an appointment whose patient has given email consent and has a usable email address  
When a reminder for that appointment is sent by email  
Then a delivery attempt log entry exists against that appointment and the email channel, with outcome sent, the attempt count and the time

**AC-2**  
Given an appointment whose patient has given SMS consent but has no mobile number recorded  
When the reminder run reaches that appointment's SMS channel  
Then a delivery attempt log entry exists against that appointment and the SMS channel with outcome skipped and the skip reason recorded

**AC-3**  
Given an appointment whose email reminder delivery keeps failing  
When the delivery still fails after the last bounded automatic retry  
Then the delivery attempt log entry for that appointment and the email channel shows outcome failed, the failure reason and the total attempt count

**AC-4**  
Given a reminder delivery has been recorded as failed after the bounded automatic retries  
When a clinic staff member views that appointment in the existing booking records  
Then the failed delivery is shown with its channel, failure reason and time

### Edge cases

- A delivery that fails once and then succeeds on an automatic retry is logged as sent with the attempt count including the retries.
- A channel whose address or number is present but unusable is logged as skipped with the skip reason.
- An appointment with reminders on both email and SMS gets a separate log entry for each channel.
- A delivery is not shown to staff as failed while automatic retries remain.

Depends on: US-003

## US-005: Skip reminder channels with missing or unusable contact details

| Points | Epic | Requirements |
| --- | --- | --- |
| 2 | EP-DATA | DR-037 |

As a clinic receptionist, I want reminders to be skipped on any channel where the patient's email address or mobile number is missing or unusable, with the reason recorded against the appointment, so that I can see why a patient was not reminded on that channel and correct their contact details.

### Acceptance criteria

**AC-1**  
Given a patient with a booked appointment has an email address and a mobile number on file and has given consent for email and SMS  
When the reminder for that appointment is sent  
Then a reminder is sent on both email and SMS, and no skip is recorded against the appointment

**AC-2**  
Given a patient with a booked appointment has given consent for email but has no email address on file  
When the reminder for that appointment is due  
Then no email reminder is sent, and the appointment shows the email channel as skipped with the reason that the email address is missing

**AC-3**  
Given a patient with a booked appointment has given consent for SMS but the mobile number on file is unusable  
When the reminder for that appointment is due  
Then no SMS reminder is sent, and the appointment shows the SMS channel as skipped with the reason that the mobile number is unusable

**AC-4**  
Given a patient with a booked appointment has given consent for email and SMS, has a usable email address and has no mobile number on file  
When the reminder for that appointment is due  
Then the email reminder is sent, and only the SMS channel is recorded as skipped with the reason that the mobile number is missing

### Edge cases

- Both the email address and the mobile number are missing or unusable: both channels are skipped and each skip reason is recorded against the appointment.
- A contact detail is present but unusable rather than missing: the channel is still skipped and the recorded reason states it is unusable.
- A channel without given consent is not sent, whatever its contact details are.

Depends on: US-004

## US-006: Patients never get a duplicate reminder on a channel

| Points | Epic | Requirements |
| --- | --- | --- |
| 3 | EP-DATA | DR-040 |

As a patient with an upcoming appointment, I want to receive at most one reminder for my appointment on each channel I consented to, so that I am not confused or bothered by repeated reminders for the same appointment.

### Acceptance criteria

**AC-1**  
Given a patient's appointment already has a reminder sent on the email channel  
When the reminder polling job runs again for that appointment  
Then no second email reminder is sent for that appointment, and the patient has received exactly one email reminder for it

**AC-2**  
Given a patient has consented to both email and SMS for an appointment and an email reminder has already been sent  
When the reminder polling job runs and the SMS reminder for that appointment has not yet been sent  
Then exactly one SMS reminder is sent for that appointment, and the email reminder is not sent again

**AC-3**  
Given two polling runs process the same appointment and consented channel at the same time  
When both runs try to record a reminder for that appointment and channel  
Then the store accepts only one reminder for that appointment and channel, and the patient receives one reminder on that channel

**AC-4**  
Given a patient has two different appointments and consented to SMS  
When the reminder polling job runs for both appointments  
Then one SMS reminder is sent for each appointment, two in total

### Edge cases

- The polling job runs repeatedly for the same appointment and channel: no second reminder is sent.
- Two polling runs overlap and try to record a reminder for the same appointment and channel at once: only one is accepted.
- A reminder already exists on one channel while another consented channel has none: the other channel still gets its single reminder.
- The same patient has several appointments: the limit applies per appointment, not per patient.

Depends on: US-004

## US-007: Response links work once and only for their own appointment

| Points | Epic | Requirements |
| --- | --- | --- |
| 5 | EP-DATA | DR-041 |

As a patient, I want the response link in my reminder to act only on my appointment and only once, so that my appointment cannot be changed by a reused, forged or wrong link.

### Acceptance criteria

**AC-1**  
Given a reminder has been sent to a patient for an appointment with a signed response link  
When the patient's response arrives through that link  
Then the stored link record shows the reminder and appointment it was sent for, and the response is accepted for that appointment

**AC-2**  
Given a response link has already been used once to respond to its appointment  
When a second response arrives through the same link  
Then the response is rejected and the appointment's status and time slot are the same as before the second response

**AC-3**  
Given no signed response link with the given value has been stored  
When a response arrives through that unknown link  
Then the response is rejected and no appointment's status or time slot changes

**AC-4**  
Given a stored response link is tied to one appointment  
When a response arrives through that link for a different appointment  
Then the response is rejected and neither appointment's status or time slot changes

### Edge cases

- The same link is submitted twice in quick succession; only the first is accepted.
- A link whose value matches no stored link is rejected with no appointment change.
- A link is presented against an appointment other than the one it was sent for and is rejected.
- A rejected response leaves every appointment unchanged.

Depends on: US-001

## US-008: Patient data is protected in transit and at rest

| Points | Epic | Requirements |
| --- | --- | --- |
| 5 | EP-DATA | NFR-066 |

As a clinic patient, I want my appointment, consent and contact details encrypted whenever they are sent or stored, so that my personal and health information cannot be read by anyone who intercepts or obtains it.

### Acceptance criteria

**AC-1**  
Given a patient opens the response page from a reminder  
When the page connection is established  
Then the connection uses TLS 1.2 or later

**AC-2**  
Given the system reads or writes appointment, consent or contact data  
When it connects to the database  
Then the connection uses TLS 1.2 or later

**AC-3**  
Given a reminder is due on a consented channel  
When the system hands the reminder to the email or SMS service  
Then the connection to that service uses TLS 1.2 or later

**AC-4**  
Given a client offers only TLS 1.1 or an older protocol  
When it tries to connect to the response page  
Then the connection is refused and no page content is returned

**AC-5**  
Given appointment, consent and contact records are stored  
When a tester inspects the storage encryption setting for that data  
Then the stored data is shown as encrypted at rest with AES-256

### Edge cases

- A client or service that supports only TLS versions older than 1.2 is refused rather than connected without encryption.
- Consent records and patient email addresses and mobile numbers are encrypted at rest as well as appointment records.
- Traffic to every named destination, the response page, the database, the email service and the SMS service, is covered with no unencrypted path.

## US-009: Consent, contact, delivery log and link records kept for required periods

| Points | Epic | Requirements |
| --- | --- | --- |
| 3 | EP-DATA | DR-038, DR-043 |

As a clinic staff member, I want patient consent and contact records kept for 6 years, and reminder delivery logs and response links kept as long as their appointment, so that the clinic meets HIPAA and GDPR retention obligations and every appointment's reminder history stays complete.

### Acceptance criteria

**AC-1**  
Given a patient's consent record for a channel was recorded 5 years and 11 months ago  
When a retention check runs on the consent records  
Then the consent record is still stored with its state and recorded time

**AC-2**  
Given a patient's email address and mobile number were recorded 5 years and 11 months ago  
When a retention check runs on the contact records  
Then the email address and mobile number are still stored for that patient

**AC-3**  
Given an appointment record that is still kept in the existing system has delivery attempt log entries  
When clinic staff view that appointment's reminder delivery history  
Then every delivery attempt log entry for that appointment is shown

**AC-4**  
Given an appointment record that is still kept in the existing system has a response link sent for its reminder  
When a retention check runs on the response link records  
Then the response link record tied to that appointment and reminder is still stored

### Edge cases

- A consent or contact record reaches exactly 6 years after it was recorded.
- A patient's consent changed several times; every consent record must be kept for its full 6-year period.
- An appointment record stops being kept in the existing system while its delivery log entries or response link records still exist.
- A response link has already been used; its record must still be kept as long as its appointment record is kept.
- A delivery was recorded as failed after the bounded retries; its log entry must still be kept as long as its appointment record is kept.

Depends on: US-003, US-004, US-007

## US-010: Recover clinic reminder data after a failure

| Points | Epic | Requirements |
| --- | --- | --- |
| 3 | EP-DATA | DR-044 |

As a clinic administrator, I want appointment, consent, contact, delivery log and response link data to be backed up automatically and restorable to a chosen point in time, so that the clinic can resume sending reminders and handling patient responses with at most 15 minutes of data lost after a failure.

### Acceptance criteria

**AC-1**  
Given The system is running with appointment, consent, contact, delivery log and response link data stored  
When A backup coverage check is made of the data sets in scope  
Then Each of the five data sets (appointment, consent, contact, delivery log, response link) is shown to be included in the automated backups

**AC-2**  
Given Automated backups have been running for more than 7 days  
When The list of available backups is inspected  
Then Backups from at least the last 7 days are available to restore from

**AC-3**  
Given A record in scope was changed at a known time and the data is then lost or damaged  
When A point-in-time restore is run to a moment shortly after that change  
Then The restored data contains the change, and the restore point is no more than 15 minutes older than the failure

**AC-4**  
Given A failure has made the live data unusable and a restore has been started  
When The restore is completed and the data is checked  
Then The appointment, consent, contact, delivery log and response link data is available again within 4 hours of the start of recovery

**AC-5**  
Given Data has been restored to an earlier point in time  
When Staff open the existing appointment booking records  
Then The restored appointments, consent states and delivery log entries are shown consistently with each other for that point in time

### Edge cases

- A restore target time older than the 7 day retention window is refused with a clear message.
- A restore target time later than the latest recoverable point is refused or limited to that point.
- A backup that fails to complete is reported so the 15 minute recovery point is not silently missed.
- A restore that has not finished within 4 hours is flagged as missing the recovery time limit.
- Data in scope changed in the last 15 minutes before a failure may be lost, and this is the accepted limit.
- The requirement is inferred and its basis is to be confirmed by the owner.

## US-011: Existing staff actions and records keep working after reminder changes

| Points | Epic | Requirements |
| --- | --- | --- |
| 3 | EP-DATA | DR-045 |

As a clinic receptionist, I want existing appointment and patient records and my usual booking actions to stay exactly as they were after reminder and response changes are added, so that I can keep running the clinic's bookings without lost records or changed results.

### Acceptance criteria

**AC-1**  
Given appointment and patient records exist in the Dental Clinic Management System before the reminder and response changes are applied  
When the reminder and response changes are applied  
Then every existing appointment and patient record shows the same values as before the changes

**AC-2**  
Given a receptionist recorded the outcome of an existing staff action, such as booking or cancelling an appointment, before the reminder and response changes  
When the receptionist performs the same action on the same kind of record after the changes are applied  
Then the action gives the same outcome as it did before the changes

**AC-3**  
Given the reminder and response changes are prepared for release  
When they are applied to the clinic's data  
Then each change is recorded with its own version and only adds new data, with no existing record removed or altered

### Edge cases

- An existing appointment or patient record has data that the new reminder and response information does not cover; the record stays unchanged.
- A change would alter or remove existing data; it is not applied, because changes must be additive only.
- A staff action that existed before the changes gives a different outcome afterwards; this counts as a failure of the story.

## Stories

| Story ID | Title | Points | Status | Ready |
|---|---|---|---|---|
| US-001 | Staff see appointment status changes made from reminder responses | 3 | passed | Yes |
| US-002 | Each time slot holds one appointment and reschedules move atomically | 5 | passed | Yes |
| US-003 | Send reminders only on channels where the patient gave consent | 3 | passed | Yes |
| US-004 | Staff see every reminder delivery attempt and each failed delivery | 5 | passed | Yes |
| US-005 | Skip reminder channels with missing or unusable contact details | 2 | passed | Yes |
| US-006 | Patients never get a duplicate reminder on a channel | 3 | passed | Yes |
| US-007 | Response links work once and only for their own appointment | 5 | passed | Yes |
| US-008 | Patient data is protected in transit and at rest | 5 | passed | Yes |
| US-009 | Consent, contact, delivery log and link records kept for required periods | 3 | passed | Yes |
| US-010 | Recover clinic reminder data after a failure | 3 | passed | Yes |
| US-011 | Existing staff actions and records keep working after reminder changes | 3 | passed | Yes |

## Coverage

| Requirement | Stories |
|---|---|
| NFR-066 | US-008 |
| DR-035 | US-001 |
| DR-036 | US-003 |
| DR-037 | US-005 |
| DR-038 | US-009 |
| DR-039 | US-004 |
| DR-040 | US-006 |
| DR-041 | US-007 |
| DR-042 | US-002 |
| DR-043 | US-009 |
| DR-044 | US-010 |
| DR-045 | US-011 |

## Delivery order

1. US-001, US-003, US-008, US-010, US-011
2. US-002, US-004, US-007
3. US-005, US-006, US-009

## Not ready

Every story is ready.

## Dropped

None.

## Unresolved ids

None.

## Likely duplicates (advisory)

None.
