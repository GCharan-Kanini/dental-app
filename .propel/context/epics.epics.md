# Epics

## Epic Summary Table

| Epic ID | Epic Title | Mapped Requirement IDs |
|---|---|---|
| EP-DATA | Data foundation for appointment reminders and patient responses | NFR-066, DR-035, DR-036, DR-037, DR-038, DR-039, DR-040, DR-041, DR-042, DR-043, DR-044, DR-045 |
| EP-001 | Reminder and response runtime platform | TR-051, TR-053, TR-054, NFR-057, NFR-058, NFR-069, TR-063 |
| EP-002 | Existing system behaviour preserved | FR-068, FR-069, FR-070, NFR-062, NFR-070, TR-050, TR-062, TR-064 |
| EP-003 | Secure patient links and staff access | NFR-063, NFR-064, NFR-067, TR-061 |
| EP-004 | Automated appointment reminders | FR-052, FR-053, FR-054, FR-055, FR-056, FR-057, UC-017, NFR-053, NFR-056, NFR-059, NFR-060, NFR-068, TR-055, TR-056, TR-057, TR-059 |
| EP-005 | Confirm, cancel and reschedule from a reminder | FR-058, FR-059, FR-060, FR-061, FR-062, FR-063, FR-064, FR-065, FR-066, FR-067, UC-018, UC-019, UC-020, NFR-061, TR-058, TR-060 |
| EP-006 | Patient response page experience | TR-052, NFR-055, NFR-065, NFR-071, NFR-072 |

## Epic Descriptions

### EP-DATA: Data foundation for appointment reminders and patient responses

**Business Value**: Reminder sending and patient responses depend on one consistent, protected record of appointments, consent, contact details, deliveries and response links. This foundation lets the feature epics: - Send reminders only where consent exists. - Avoid duplicate reminders. - Prevent double-booked slots. - Show staff every change and every failed delivery in the existing appointment booking records. It also keeps existing Dental Clinic Management System functionality and records working as before. It meets the stated retention, encryption and recovery obligations.

**Description**: Defines and stores the shared data that the reminder and patient-response epics read and write, and covers all 12 assigned data requirements. Stored data includes appointment records with patient, time slot and status (booked, confirmed, cancelled or moved). It also includes per-channel patient consent, patient email addresses and mobile numbers, a delivery attempt log for every reminder, and signed response links. The store enforces the rules that keep reminders and responses safe: - A reminder is sent only on a channel whose consent is recorded as given at send time. - At most one reminder is sent per appointment per consented channel. - A time slot is held by at most one appointment. - A reschedule claims the new slot and releases the original slot atomically. - Each response link is accepted at most once. The exception paths are recorded: - A channel with missing or unusable contact details is skipped, and the skip reason is recorded. - A delivery that still fails after the bounded automatic retries is recorded as failed and is visible to clinic staff. - A response with an unknown, already used or mismatched link is rejected and no appointment changes. - A failed slot claim, or a broken booking rule, leaves the original appointment unchanged. All traffic is encrypted with TLS 1.2 or later. Stored appointment, consent and contact data is encrypted at rest with AES-256. Data is retained, backed up and restorable within stated limits. Schema changes are additive and leave existing records and staff actions unchanged.

**Priority**: Critical

**Mapped Requirements**: NFR-066, DR-035, DR-036, DR-037, DR-038, DR-039, DR-040, DR-041, DR-042, DR-043, DR-044, DR-045

**UI Impact**: Not stated in the source.

**Screen References**: N/A

**Key Deliverables**:
- Encrypt all traffic to the response page, the database and the email and SMS services with TLS 1.2 or later. Encrypt stored appointment, consent and contact data at rest with AES-256.
- Store each appointment with its patient, time slot and status (booked, confirmed, cancelled or moved). Write every reminder-driven status change to the existing booking records where staff see it. Allow at most one appointment per time slot and release the slot on cancellation. Claim the new slot and release the original slot of a reschedule in one atomic conditional operation. Leave the original appointment unchanged if the claim fails or a booking rule is broken.
- Record consent per patient and per channel (email, SMS) with its state and the time it was recorded, and send only on channels whose consent is given at send time. Hold the patient's email address and mobile number. Skip a channel whose address or number is missing or unusable, and record the skip reason against the appointment.
- Retain consent and contact records for 6 years, as HIPAA and GDPR require. Keep delivery attempt log entries and response link records for as long as their appointment record is kept in the existing system.
- Write a delivery attempt log entry for every reminder against its appointment and channel. Record whether it was sent, skipped or failed, the skip or failure reason, the attempt count and the time. Record a delivery as failed, visible to clinic staff, when it still fails after the bounded automatic retries.
- Enforce a uniqueness constraint in the store that allows at most one reminder per appointment per consented channel, so that a repeated polling run never sends a second reminder.
- Store each signed response link tied to the reminder and appointment it was sent for, and accept each link at most once. Reject a response whose link is unknown, already used or not tied to that appointment, without changing any appointment.
- Cover appointment, consent, contact, delivery log and response link data with automated backups and point-in-time restore. Retain backups for at least 7 days, with a recovery point objective of 15 minutes or less and a recovery time objective of 4 hours or less. Apply reminder and response schema changes as versioned, additive migrations that leave existing records unchanged and keep every existing staff action producing the same outcome as before.

**Dependent EPICs**: N/A

**Requirement Details**:
- NFR-066: Encrypt all traffic to the response page, the database and the email and SMS services with TLS 1.2 or later, and encrypt stored appointment, consent and contact data at rest with AES-256
  - Why: Inferred, to confirm: HIPAA and GDPR, which the owner named, require protecting patient data in transit and at rest; Azure Database for PostgreSQL flexible server encrypts storage with AES-256.
- DR-035: Store each appointment record with its patient, time slot and status (booked, confirmed, cancelled or moved), and write every status change made from a reminder response to the existing appointment booking records where clinic staff see it.
  - Why: Rests on the modular monolith (AD-001) and PostgreSQL persistence (AD-004) decisions, and serves FR-059, FR-061, FR-064 and FR-066, which require reminder responses to update the booking records staff use.
- DR-036: Record patient consent per patient and per channel (email, SMS), with its consent state and the time it was recorded, and send a reminder only on a channel whose consent is recorded as given at send time.
  - Why: Rests on the settled HIPAA and GDPR consent rules (AD-011) and PostgreSQL persistence (AD-004), and serves FR-054 and FR-055, which skip reminders on channels without consent.
- DR-037: Hold the patient's email address and mobile number on file, and skip the reminder on a channel whose address or number is missing or unusable, recording the skip reason against the appointment.
  - Why: Rests on the settled contact regulation decision (AD-011) and PostgreSQL persistence (AD-004), and serves FR-054 and FR-055, which require skipped reminders to be recorded with their reason.
- DR-038: Retain patient consent and contact records for 6 years, as HIPAA and GDPR require.
  - Why: Rests on the owner's settled decision AD-011, which sets HIPAA and GDPR with a 6-year retention of consent and contact records.
- DR-039: Write a delivery attempt log entry for every reminder against its appointment and channel, recording whether it was sent, skipped or failed, the skip or failure reason, the attempt count and the time, and record a delivery as failed, visible to clinic staff, when it still fails after the bounded automatic retries.
  - Why: Rests on the settled delivery attempt log with bounded automatic retry (AD-009) and PostgreSQL persistence (AD-004), and serves FR-052 to FR-057.
- DR-040: Enforce, by a uniqueness constraint in the store, at most one reminder per appointment per consented channel, so that a repeated run of the polling job never sends a second reminder.
  - Why: Rests on the settled scheduled polling job (AD-007) and PostgreSQL persistence (AD-004), and serves FR-052 and FR-053.
- DR-041: Store each signed response link tied to the reminder and appointment it was sent for, accept each link at most once, and reject a response whose link is unknown, already used or not tied to that appointment without changing any appointment.
  - Why: Rests on the settled signed single-use response links (AD-008), patient identity approach (AD-006) and PostgreSQL persistence (AD-004), and serves FR-058, FR-060 and FR-067.
- DR-042: Allow a time slot to be held by at most one appointment, release the slot on cancellation, claim the new slot and release the original slot of a reschedule in one atomic conditional operation, and leave the original appointment unchanged when the claim fails or a booking rule is broken.
  - Why: Rests on the settled atomic conditional slot claim (AD-010) and PostgreSQL persistence (AD-004), and serves FR-061 to FR-065 and FR-069.
- DR-043: Keep delivery attempt log entries and response link records for as long as the appointment record they belong to is kept in the existing system.
  - Why: Inferred, to confirm: Derived from the constraint that the feature stays consistent with the existing system, which keeps appointment records.
- DR-044: Cover appointment, consent, contact, delivery log and response link data with automated database backups with point-in-time restore, retained for at least 7 days, with a recovery point objective of 15 minutes or less and a recovery time objective of 4 hours or less.
  - Why: Inferred, to confirm: Derived from the automated backups and point-in-time restore that Azure Database for PostgreSQL flexible server provides, the settled database.
- DR-045: Apply schema changes for reminders and patient responses as versioned, additive migrations that leave existing appointment and patient records unchanged and keep every existing staff action producing the same outcome as before.
  - Why: Inferred, to confirm: Derived from the constraints that existing Dental Clinic Management System functionality keeps working and that changes to it are out of scope.

### EP-001: Reminder and response runtime platform

**Business Value**: Reminders and patient responses only work if the services behind them run reliably, recover without losing data or sending duplicate reminders, and alert operators when sending stalls.

**Description**: Provides the Python backend, the AKS container hosting and the PostgreSQL storage that run the reminder workers and the patient response service. Also covers availability, disaster recovery, and the structured logging and alerting used to operate them.

**Priority**: Critical

**Mapped Requirements**: TR-051, TR-053, TR-054, NFR-057, NFR-058, NFR-069, TR-063

**UI Impact**: Not stated in the source.

**Screen References**: N/A

**Key Deliverables**:
- Reminder workers and patient response service written in Python and run as containers on AKS, with multiple response service replicas and horizontally scaling reminder workers
- Appointment status changes, consent, contact details, delivery attempt log, reminder uniqueness and response link records stored in PostgreSQL, encrypted at rest, with automated point-in-time backups
- 99.9% monthly availability for the response page and the reminder job, excluding announced maintenance
- Recovery with at most 15 minutes of data lost and service restored within 4 hours, with no reminder sent twice after recovery
- Structured logs and metrics for every send, skip, failed attempt and response by appointment, with no email addresses or mobile numbers
- Alerts when polling misses two intervals or when delivery failures exceed 5% of attempts in an hour

**Dependent EPICs**: EP-DATA

- EP-DATA: The stored reminder, consent, contact and response link records need the data model defined by the data foundation.

**Requirement Details**:
- TR-051: Implement the reminder module, the patient response handling and their background processing in Python, within the existing system's backend.
  - Why: Implements the settled Python backend decision (AD-003) within the modular monolith (AD-001) for automatic reminders and patient confirm, cancel and reschedule handling.
  - Justified by: NFR-070, NFR-062
- TR-053: Store appointment status changes, consent, contact details, the delivery attempt log, one-reminder uniqueness and response link records in the existing PostgreSQL database on Azure Database for PostgreSQL flexible server, with encryption at rest and automated point-in-time backups enabled.
  - Why: Implements the settled PostgreSQL persistence decision (AD-004) for the reminder and response data, together with its encryption and recovery requirements.
  - Justified by: DR-035, DR-036, DR-037, DR-039, DR-040, DR-041, DR-044, NFR-066, NFR-058
- TR-054: Run the reminder workers and the patient response service as containers on Azure Kubernetes Service, with the response service running multiple replicas and the reminder workers scaling out horizontally.
  - Why: Implements the settled Azure Kubernetes Service hosting decision (AD-005) to meet the availability, peak-volume and recovery targets.
  - Justified by: NFR-057, NFR-056, NFR-058
- NFR-057: Keep the patient response page and the reminder job available 99.9% of each calendar month, excluding announced maintenance
  - Why: Inferred, to confirm: Derived from the settled Azure hosting: AKS with its uptime SLA (99.95%) and Azure Database for PostgreSQL flexible server publish availability above 99.9%.
- NFR-058: Recover from a failure with at most 15 minutes of appointment, reminder and response data lost (RPO) and service restored within 4 hours (RTO), and send no reminder twice after recovery
  - Why: Inferred, to confirm: Derived from the settled Azure Database for PostgreSQL flexible server, whose automatic backups support point-in-time restore well within a 15-minute loss window.
- NFR-069: Log every reminder send, skip, failed attempt and patient response with its appointment id and outcome, without writing email addresses or mobile numbers to logs, and alert operators when the polling job has not completed for two intervals or when delivery failures exceed 5% of attempts in an hour
  - Why: Inferred, to confirm: Derived from the settled delivery attempt log and polling job decisions; contact details are kept out of logs under HIPAA and GDPR, which the owner named.
- TR-063: Emit structured logs and metrics from the reminder workers and response service on AKS. They cover every send, skip, failed attempt and response by appointment id, with no email addresses or mobile numbers. Alerts fire when polling misses two intervals or delivery failures exceed 5% of attempts in an hour.
  - Why: Implements the observability and alerting target on the settled AKS deployment (AD-005) and the delivery failure handling (AD-009).
  - Justified by: NFR-069

### EP-002: Existing system behaviour preserved

**Business Value**: The clinic gains reminders without losing or altering any booking functionality it relies on today, consistent with the signed requirements and architecture.

**Description**: Keeps all existing Dental Clinic Management System functionality working as before. The new modules are added as separate modules that change no existing interface. Schema changes are additive, patient changes follow the existing booking rules, and records stay unchanged when a reminder or response fails.

**Priority**: Critical

**Mapped Requirements**: FR-068, FR-069, FR-070, NFR-062, NFR-070, TR-050, TR-062, TR-064

**UI Impact**: Not stated in the source.

**Screen References**: N/A

**Key Deliverables**:
- Staff booking, editing and cancelling produce the same outcomes as before the feature
- Patient cancellations and reschedules that break a booking rule are rejected the same way as staff changes
- Appointment and patient records left unchanged when sending a reminder or processing a response fails to complete
- Reminder and response modules kept separate in the monolith, changing no existing module interface
- Versioned, additive PostgreSQL migrations that leave existing records unchanged
- Automated pipeline with at least 80% line coverage and regression tests of staff booking actions before deployment

**Dependent EPICs**: EP-DATA

- EP-DATA: Additive migrations build on the foundation data model.

**Requirement Details**:
- FR-068: Produce the same appointment outcome the Dental Clinic Management…
  - staff book, edit or cancel an appointment: System MUST produce the same appointment outcome the Dental Clinic Management System produced for that staff action before reminders and patient responses were added
- FR-069: Reject the cancellation or reschedule in the same way it rejects a…
  - a patient cancellation or reschedule from a reminder breaks a booking rule of the signed requirements: System MUST reject the cancellation or reschedule in the same way it rejects a staff change that breaks that booking rule
- FR-070: Leave the existing appointment and patient records unchanged
  - sending a reminder or processing a patient response fails to complete: System MUST leave the existing appointment and patient records unchanged
- NFR-062: Keep all existing Dental Clinic Management System functionality working as before, so that staff actions produce the same outcomes and existing appointment and patient records stay unchanged except for the status changes patient responses make
  - Why: Rests on the specification's constraint to preserve existing functionality, the owner's note and the settled modular monolith decision (AD-001).
- NFR-070: Keep the reminder and patient response modules separate within the monolith, change no existing module interface, and cover the new code with automated tests reaching at least 80% line coverage
  - Why: Inferred, to confirm: Derived from the settled modular monolith extending the existing system and the constraint to preserve existing functionality.
- TR-050: Add the reminder module and the patient response module as separate modules inside the existing Dental Clinic Management System modular monolith, calling existing booking logic through its current interfaces and changing no existing module interface.
  - Why: Implements the settled modular monolith architecture style (AD-001) so that existing functionality, records and module interfaces stay unchanged.
  - Justified by: NFR-062, NFR-070, DR-045
- TR-062: Apply schema changes for reminders and patient responses as versioned, additive PostgreSQL migrations run as part of each deployment, leaving existing appointment and patient records unchanged.
  - Why: Implements the additive migration requirement on the settled PostgreSQL store (AD-004) within the modular monolith (AD-001).
  - Justified by: DR-045, NFR-062
- TR-064: Build the new modules through an automated pipeline that runs unit tests reaching at least 80% line coverage, plus regression tests of existing staff booking actions, before deploying container images to AKS.
  - Why: Inferred, to confirm: Derived from the maintainability and preserve-existing NFRs and the settled AKS deployment target.
  - Justified by: NFR-070, NFR-062

### EP-003: Secure patient links and staff access

**Business Value**: Patients can act on appointments without an account, while no one else can change their bookings or see reminder records.

**Description**: Ensures that patients act on an appointment only through a cryptographically signed, single-use link tied to their reminder and appointment. Ensures that only signed-in clinic staff see skipped and failed reminder records. Also secures the response page and its endpoints.

**Priority**: High

**Mapped Requirements**: NFR-063, NFR-064, NFR-067, TR-061

**UI Impact**: Not stated in the source.

**Screen References**: N/A

**Key Deliverables**:
- Signed single-use response links tied to the reminder and appointment, expiring no later than the appointment start
- Rejection of any other response with no change to any appointment
- Signing keys kept outside the code and container images
- Skipped and failed reminder records shown only to clinic staff signed in through the existing sign-in
- Patient response page and endpoints meeting OWASP ASVS Level 2

**Dependent EPICs**: EP-001

- EP-001: Response link records and the response service are stored and hosted on the platform.

**Requirement Details**:
- NFR-063: Accept a patient response only through a cryptographically signed link that is tied to the reminder for that patient's appointment, applies at most one response and expires no later than the appointment start time, and reject any other response with no change to any appointment
  - Why: Inferred, to confirm: Derived from the settled signed single-use link decision; expiry at appointment start is proposed because a response after that time cannot act on the appointment.
- NFR-064: Show skipped and failed reminder records only to clinic staff signed in through the existing system sign-in, and limit each patient link to the appointment it was sent for
  - Why: Rests on the settled identity decision of existing staff sign-in plus signed single-use patient links (AD-006).
- NFR-067: Meet OWASP ASVS Level 2 for the patient response page and its endpoints
  - Why: Inferred, to confirm: OWASP ASVS Level 2, the standard for applications that handle sensitive data, applies because the page is public and acts on patient appointments.
- TR-061: Authenticate clinic staff through the existing system sign-in, and authenticate patients only by cryptographically signed single-use links tied to their reminder and appointment and expiring no later than the appointment start, with signing keys kept outside the code and images.
  - Why: Implements the settled identity decision (AD-006): existing staff sign-in plus signed single-use links for patients.
  - Justified by: NFR-063, NFR-064, NFR-067, DR-041

### EP-004: Automated appointment reminders

**Business Value**: Patients learn of upcoming appointments from email and text messages that the clinic no longer has to send by hand.

**Description**: Sends each patient with an upcoming appointment an email reminder and an SMS reminder with no clinic staff action, only on consented channels and at most once per channel. Skips, retries and failures are recorded against the appointment. This group is larger than usual because it is one reminder-sending capability.

**Priority**: High

**Mapped Requirements**: FR-052, FR-053, FR-054, FR-055, FR-056, FR-057, UC-017, NFR-053, NFR-056, NFR-059, NFR-060, NFR-068, TR-055, TR-056, TR-057, TR-059

**UI Impact**: Not stated in the source.

**Screen References**: N/A

**Key Deliverables**:
- Polling job that runs at least every 15 minutes and hands each due reminder to the email or SMS service within 15 minutes of its due time, using the lead time the owner sets
- Email and SMS reminders sent over TLS 1.2 or later, carrying only the appointment date, time, clinic and signed response link, and sent only on channels with recorded consent
- Skipped reminder recorded with its reason when the patient has no usable email address or mobile number
- Failed delivery retried at most 3 times with increasing delay, with each attempt logged, and recorded as failed for clinic staff after the last attempt
- No more than one reminder per appointment per consented channel across polling runs, restarts and parallel workers
- All due reminders sent within one polling run at twice the clinic's highest daily appointment volume, without slowing existing booking functions

**Dependent EPICs**: EP-001, EP-003, EP-DATA

- EP-001: The reminder workers, the polling job and the delivery attempt log run on the AKS and PostgreSQL platform.
- EP-003: Each reminder must carry a signed response link tied to the patient's appointment.
- EP-DATA: Consent, contact details and reminder uniqueness rely on the foundation data model.

**Requirement Details**:
- FR-052: Send the patient an email reminder of that appointment without any…
  - a patient has an upcoming appointment: System MUST send the patient an email reminder of that appointment without any clinic staff action
- FR-053: Send the patient an SMS reminder of that appointment without any…
  - a patient has an upcoming appointment: System MUST send the patient an SMS reminder of that appointment without any clinic staff action
- FR-054: Skip the email reminder and record the reason it was skipped against…
  - the patient has no usable email address on file when an email reminder is due: System MUST skip the email reminder and record the reason it was skipped against the appointment
- FR-055: Skip the SMS reminder and record the reason it was skipped against…
  - the patient has no usable mobile number on file when an SMS reminder is due: System MUST skip the SMS reminder and record the reason it was skipped against the appointment
- FR-056: Record the failed email delivery against the appointment so that…
  - delivery of an email reminder fails: System MUST record the failed email delivery against the appointment so that clinic staff can see the patient was not reminded by email
- FR-057: Record the failed SMS delivery against the appointment so that…
  - delivery of an SMS reminder fails: System MUST record the failed SMS delivery against the appointment so that clinic staff can see the patient was not reminded by SMS
- UC-017: Patient is reminded of an upcoming appointment
  - Actors: Patient
  - Goal: The patient is reminded of an upcoming appointment by email and SMS without any clinic staff action.
  - Preconditions: The patient has an upcoming appointment booked in the Dental Clinic Management System, with an email address and mobile number on file.
  - Main flow:
    1. The System identifies an upcoming appointment that is due a reminder.
    2. The System checks the patient's email address and mobile number on file.
    3. The System sends the patient an email reminder with the appointment details.
    4. The System sends the patient an SMS reminder with the appointment details.
    5. The System records that both reminders were sent for the appointment.
    6. The Patient receives the reminders and reads the appointment details.
  - Exceptions and alternatives:
    - 2a. The patient's email address is missing or invalid
      - The System skips the email reminder, records the reason, and continues with the SMS reminder.
    - 2b. The patient's mobile number is missing or invalid
      - The System skips the SMS reminder, records the reason, and continues with the email reminder.
    - 3a. Email delivery fails
      - The System records the failed email delivery so staff can see the patient was not reminded by email.
    - 4a. SMS delivery fails
      - The System records the failed SMS delivery so staff can see the patient was not reminded by SMS.
  - Outcome: The appointment records which reminders were sent, skipped or failed, for each channel.
  - Covers: FR-052, FR-053, FR-054, FR-055, FR-056, FR-057
- NFR-053: Run the reminder polling job at least every 15 minutes and hand each due reminder to the email or SMS service within 15 minutes of its due time
  - Why: Inferred, to confirm: Derived from the settled scheduled polling job decision; a 15-minute cycle keeps a reminder close to its due time without heavy load on the booking database.
- NFR-056: Finish sending all reminders due in a polling run within that run at twice the clinic's highest daily appointment volume, by scaling reminder workers out on AKS, without slowing existing booking functions
  - Why: Inferred, to confirm: Derived from the settled AKS hosting and polling job decisions; the owner gave no scale, so headroom of twice the peak daily volume is proposed.
- NFR-059: Retry a failed email or SMS delivery at most 3 times with increasing delay, log every attempt, and record the delivery as failed against the appointment after the last attempt fails
  - Why: Inferred, to confirm: Derived from the settled delivery attempt log with bounded automatic retry decision, which states no retry count; 3 attempts is proposed.
- NFR-060: Send no more than one reminder per appointment on each consented channel, across polling runs, restarts and parallel workers
  - Why: Rests on the one-reminder-per-channel assumption and the settled polling job and delivery retry decisions (AD-007, AD-009).
- NFR-068: Comply with HIPAA and GDPR for patient contact details and channel consent by sending reminders only on channels with recorded consent and retaining consent and contact records for 6 years
  - Why: Rests on the owner's settled regulation decision of HIPAA and GDPR with a 6-year retention period (AD-011).
- TR-055: Find due appointments with a scheduled polling job on AKS that runs at least every 15 minutes. The job selects each appointment within the owner-set lead time, checks recorded consent and contact details per channel, and claims one reminder per appointment per channel through the database uniqueness constraint before handing it to the email or SMS service.
  - Why: Implements the settled scheduled polling trigger (AD-007) under the HIPAA and GDPR consent rules (AD-011), so reminders go out on time, once and only on consented channels.
  - Justified by: NFR-053, NFR-054, NFR-060, NFR-068, DR-040, DR-036, DR-037
- TR-056: Send email reminders through the email service over TLS 1.2 or later, with each message carrying only the appointment date, time, clinic and signed response link, and write the service's delivery result for each attempt to the delivery attempt log.
  - Why: Implements the email channel under the settled delivery attempt log (AD-009) and signed-link response decisions (AD-008), meeting the encryption and minimum-detail targets.
  - Justified by: NFR-059, NFR-066, NFR-065, DR-039
- TR-057: Send SMS reminders through the SMS service over TLS 1.2 or later, with each message carrying only the appointment date, time, clinic and signed response link, and write the service's delivery result for each attempt to the delivery attempt log.
  - Why: Implements the SMS channel under the settled delivery attempt log (AD-009) and signed-link response decisions (AD-008), meeting the encryption and minimum-detail targets.
  - Justified by: NFR-059, NFR-066, NFR-065, DR-039
- TR-059: Retry a failed email or SMS delivery at most 3 times with increasing delay, write each attempt to the delivery attempt log, and record the delivery as failed against the appointment for clinic staff after the last attempt fails.
  - Why: Implements the settled delivery attempt log with bounded automatic retry (AD-009).
  - Justified by: NFR-059, DR-039

### EP-005: Confirm, cancel and reschedule from a reminder

**Business Value**: Patients can confirm, cancel or move an appointment directly from the reminder, and the clinic's booking reflects their choice.

**Description**: Lets a patient confirm, cancel or reschedule an appointment from a reminder, and records the result in the existing booking records where staff see it. Covers mismatched responses, past or cancelled appointments, unavailable slots and failed updates. This group is larger than usual because it is one patient response capability.

**Priority**: High

**Mapped Requirements**: FR-058, FR-059, FR-060, FR-061, FR-062, FR-063, FR-064, FR-065, FR-066, FR-067, UC-018, UC-019, UC-020, NFR-061, TR-058, TR-060

**UI Impact**: Not stated in the source.

**Screen References**: N/A

**Key Deliverables**:
- Confirmation marks the appointment as confirmed and is acknowledged to the patient, or is rejected with a reason when the appointment is cancelled or in the past
- Cancellation releases the time slot and is acknowledged to the patient, or leaves the appointment unchanged when it can no longer be cancelled
- Reschedule lets the patient pick an available slot, then moves the appointment, releases the original slot and acknowledges the new time
- Reschedule keeps the original appointment and asks the patient for another slot when the selected slot is no longer available
- Atomic conditional slot claims so that no slot is booked twice when a patient change runs alongside a staff change, with the original appointment kept when the claim fails
- Responses that do not match the reminder are rejected, and a failed booking update leaves the appointment unchanged and tells the patient the response was not applied

**Dependent EPICs**: EP-003, EP-DATA

- EP-003: Responses are accepted only through the signed patient links.
- EP-DATA: Status changes and slot claims are written to the foundation booking data.

**Requirement Details**:
- FR-058: Reject the response without changing any appointment
  - a patient response to a reminder does not match the reminder sent for that patient's appointment: System MUST reject the response without changing any appointment
- FR-059: Mark the appointment as confirmed and acknowledge the confirmation…
  - the patient confirms an appointment from a reminder: System MUST mark the appointment as confirmed and acknowledge the confirmation to the patient
- FR-060: Reject the confirmation and tell the patient the reason it was…
  - the patient confirms an appointment that is already cancelled or in the past: System MUST reject the confirmation and tell the patient the reason it was rejected
- FR-061: Cancel the appointment, release its time slot for booking and…
  - the patient cancels an appointment from a reminder: System MUST cancel the appointment, release its time slot for booking and acknowledge the cancellation to the patient
- FR-062: Keep the appointment unchanged and tell the patient that this…
  - the patient asks to cancel, from a reminder, an appointment that is already cancelled or in the past: System MUST keep the appointment unchanged and tell the patient that this appointment can no longer be cancelled
- FR-063: Allow the patient to pick another time for the appointment
  - the patient chooses to reschedule an appointment from a reminder: System MUST allow the patient to pick another time for the appointment
- FR-064: Move the appointment to the selected slot, release the original slot…
  - the patient selects an available slot to reschedule an appointment: System MUST move the appointment to the selected slot, release the original slot and acknowledge the new time to the patient
- FR-065: Keep the original appointment and ask the patient to choose another…
  - the slot the patient selects to reschedule is no longer available: System MUST keep the original appointment and ask the patient to choose another slot
- FR-066: Record the new appointment status in the existing appointment…
  - a patient confirmation, cancellation or reschedule is applied: System MUST record the new appointment status in the existing appointment booking records where staff see it
- FR-067: Leave the appointment unchanged and tell the patient the response…
  - the booking record cannot be updated for a patient response: System MUST leave the appointment unchanged and tell the patient the response was not applied
- UC-018: Patient confirms an appointment
  - Actors: Patient
  - Goal: The patient confirms from a reminder that they will attend the appointment.
  - Preconditions: The patient has an upcoming, active appointment and a reminder for it has been sent.
  - Main flow:
    1. The patient opens the reminder and reads the appointment details.
    2. The patient chooses to confirm the appointment.
    3. The system checks that the response matches the reminder sent for the patient's appointment.
    4. The system checks that the appointment is upcoming and not cancelled.
    5. The system marks the appointment as confirmed in the booking records.
    6. The system acknowledges the confirmation to the patient.
  - Exceptions and alternatives:
    - 3a. The response does not match the reminder; the system rejects it and the appointment is unchanged.
    - 4a. The appointment is already cancelled or past; the system rejects the confirmation and tells the patient why.
    - 5a. The booking record update fails; the system leaves the appointment unchanged and tells the patient the confirmation was not applied.
  - Outcome: The appointment is recorded as confirmed in the booking records where staff see it.
  - Covers: FR-058, FR-059, FR-060, FR-066, FR-067
- UC-019: Patient cancels an appointment
  - Actors: Patient
  - Goal: The patient cancels the appointment from a reminder.
  - Preconditions: The patient has an upcoming, active appointment and a reminder for it has been sent.
  - Main flow:
    1. The patient opens the reminder and reads the appointment details.
    2. The patient chooses to cancel the appointment.
    3. The system checks that the response matches the reminder sent for the patient's appointment.
    4. The system checks that the appointment is upcoming and not already cancelled.
    5. The system cancels the appointment and releases its slot in the booking records.
    6. The system acknowledges the cancellation to the patient.
  - Exceptions and alternatives:
    - 3a. The response does not match the reminder; the system rejects it and the appointment is unchanged.
    - 4a. The appointment is already cancelled or past; the system rejects the cancellation and tells the patient why.
    - 5a. The booking record update fails; the system leaves the appointment unchanged and tells the patient the cancellation was not applied.
  - Outcome: The appointment is recorded as cancelled and its slot is available for booking.
  - Covers: FR-058, FR-061, FR-062, FR-066, FR-067
- UC-020: Patient reschedules an appointment
  - Actors: Patient
  - Goal: The patient moves the appointment to another available time from a reminder.
  - Preconditions: The patient has an upcoming, active appointment and a reminder for it has been sent.
  - Main flow:
    1. The patient opens the reminder and reads the appointment details.
    2. The patient chooses to reschedule the appointment.
    3. The system checks that the response matches the reminder sent for the patient's appointment.
    4. The system shows the patient the available appointment slots.
    5. The patient selects a new slot.
    6. The system moves the appointment to the selected slot and releases the original slot in the booking records.
    7. The system acknowledges the new appointment time to the patient.
  - Exceptions and alternatives:
    - 3a. The response does not match the reminder; the system rejects it and the appointment is unchanged.
    - 6a. The selected slot is no longer available; the system rejects it, keeps the original appointment and asks the patient to choose another slot.
    - 6b. The booking record update fails; the system leaves the appointment unchanged and tells the patient the reschedule was not applied.
  - Outcome: The appointment is recorded at the new time and the original slot is available for booking.
  - Covers: FR-058, FR-063, FR-064, FR-065, FR-066, FR-067
- NFR-061: Claim time slots atomically and conditionally in the booking store, so that no slot is booked twice when a patient cancellation or reschedule runs alongside a staff booking change
  - Why: Rests on the settled atomic conditional slot claim decision (AD-010) and PostgreSQL transactional guarantees (AD-004).
- TR-058: Apply every confirm, cancel and reschedule through the existing Dental Clinic Management System booking logic and records, applying the same booking rules as staff changes and showing the resulting status where clinic staff already see appointments.
  - Why: Implements the settled modular monolith (AD-001) and response intake (AD-008) decisions so that patient responses produce the same outcomes as staff actions.
  - Justified by: NFR-062, DR-035
- TR-060: Cancel and reschedule appointments with an atomic conditional slot claim in PostgreSQL, where a reschedule claims the new slot and releases the original in one transaction, and leave the original appointment unchanged when the claim fails or a booking rule is broken.
  - Why: Implements the settled atomic conditional slot claim (AD-010) on the settled PostgreSQL store (AD-004) so that no slot is double-booked.
  - Justified by: NFR-061, DR-042

### EP-006: Patient response page experience

**Business Value**: Patients can act on a reminder quickly from their phone, on any device and connection, without seeing sensitive clinical information.

**Description**: Delivers the patient response page as part of the existing responsive React web application. The page is fast, accessible and usable on mobile, and reminder content shows no clinical details.

**Priority**: Medium

**Mapped Requirements**: TR-052, NFR-055, NFR-065, NFR-071, NFR-072

**UI Impact**: Not stated in the source.

**Screen References**: N/A

**Key Deliverables**:
- Response page built in React with TypeScript, offering confirm, cancel and reschedule with slot selection
- Page loaded and response applied within 2 seconds, and reschedule slots listed within 3 seconds, for 95% of requests
- Reminder messages and the response page limited to the appointment date, time, clinic and response options
- Response page and reminder email content conforming to WCAG 2.2 AA
- Page usable on current mobile browsers from 360 px wide, with an initial page weight under 500 KB

**Dependent EPICs**: EP-005

- EP-005: The page presents the confirm, cancel and reschedule handling that the response capability provides.

**Requirement Details**:
- TR-052: Build the patient response page in React with TypeScript as part of the existing responsive web application, offering confirm, cancel and reschedule with reschedule slot selection.
  - Why: Implements the settled React with TypeScript frontend decision (AD-002) and the signed-link response page (AD-008), meeting the response time, accessibility, mobile and minimum-detail targets.
  - Justified by: NFR-055, NFR-071, NFR-072, NFR-065
- NFR-055: Load the patient response page and apply a confirm, cancel or reschedule within 2 seconds for 95% of requests, and list available reschedule slots within 3 seconds for 95% of requests
  - Why: Inferred, to confirm: Derived from the settled responsive React web response page reached from a reminder link; the owner gave no user count, so common web response limits for an interactive page are proposed.
- NFR-065: Limit reminder messages and the patient response page to the appointment date, time, clinic and response options, with no clinical details
  - Why: Inferred, to confirm: HIPAA, which the owner named, requires disclosing only the minimum necessary health information, and SMS and email are not secure channels.
- NFR-071: Make the patient response page and the reminder email content conform to WCAG 2.2 AA
  - Why: Inferred, to confirm: WCAG 2.2 AA is the accessibility standard for public apps, and patients of any ability use the response page.
- NFR-072: Make the patient response page usable on current mobile browsers from 360 px wide, with an initial page weight under 500 KB so that it loads on slow mobile connections
  - Why: Inferred, to confirm: Derived from the settled responsive React web app and SMS reminder links, which patients open on phones over mobile networks.

## Constraints and Assumptions

Context for the epics. None of these is scope.

- **Constraint C-001**: All existing functionality of the Dental Clinic Management System must keep working.
- **Constraint C-002**: The feature must stay consistent with the existing signed requirements and architecture.
- **Constraint C-003**: Changes to existing functionality of the Dental Clinic Management System are out of scope, because existing functionality must be preserved.
- **Constraint C-004**: Reminders are sent by email and by SMS (BRD Scope, b0034, b0035)
- **Assumption A-001**: Patients receive reminders only on channels for which consent has been recorded. _Rationale: The open questions state this as a rule, and the spec treats it as expected behaviour._
- **Assumption A-002**: Each patient receives one reminder per appointment on each consented channel, sent ahead of the appointment. _Rationale: The BRD leaves reminder timing and frequency open, and the owner chose to skip the question._
- **Assumption A-003**: Open issue: the BRD does not decide how far ahead of an appointment reminders are sent; the run owner must decide.
- **Assumption A-004**: Cancellations and reschedules made from a reminder are visible to the front desk through the updated appointment in the Dental Clinic Management System. _Rationale: The BRD leaves front desk notification open, and journey step b0027 updates the appointment in the system._

**Conflicts acknowledged at plan approval** (not resolved):

- C-003 may contradict DR-035: Changes to existing functionality of the Dental Clinic Management System are out of scope, because existing functionality must be preserved.
- C-003 may contradict DR-043: Changes to existing functionality of the Dental Clinic Management System are out of scope, because existing functionality must be preserved.
- C-003 may contradict FR-066: Changes to existing functionality of the Dental Clinic Management System are out of scope, because existing functionality must be preserved.
- C-003 may contradict NFR-062: Changes to existing functionality of the Dental Clinic Management System are out of scope, because existing functionality must be preserved.
- C-003 may contradict NFR-064: Changes to existing functionality of the Dental Clinic Management System are out of scope, because existing functionality must be preserved.
- C-003 may contradict NFR-067: Changes to existing functionality of the Dental Clinic Management System are out of scope, because existing functionality must be preserved.
- C-003 may contradict TR-051: Changes to existing functionality of the Dental Clinic Management System are out of scope, because existing functionality must be preserved.
- C-003 may contradict TR-052: Changes to existing functionality of the Dental Clinic Management System are out of scope, because existing functionality must be preserved.
- C-003 may contradict TR-053: Changes to existing functionality of the Dental Clinic Management System are out of scope, because existing functionality must be preserved.
- C-003 may contradict TR-058: Changes to existing functionality of the Dental Clinic Management System are out of scope, because existing functionality must be preserved.
- C-003 may contradict TR-062: Changes to existing functionality of the Dental Clinic Management System are out of scope, because existing functionality must be preserved.
- A-003 may contradict DR-035: Open issue: the BRD does not decide how far ahead of an appointment reminders are sent; the run owner must decide.
- A-003 may contradict DR-036: Open issue: the BRD does not decide how far ahead of an appointment reminders are sent; the run owner must decide.
- A-003 may contradict DR-037: Open issue: the BRD does not decide how far ahead of an appointment reminders are sent; the run owner must decide.
- A-003 may contradict DR-039: Open issue: the BRD does not decide how far ahead of an appointment reminders are sent; the run owner must decide.
- A-003 may contradict DR-042: Open issue: the BRD does not decide how far ahead of an appointment reminders are sent; the run owner must decide.
- A-003 may contradict DR-043: Open issue: the BRD does not decide how far ahead of an appointment reminders are sent; the run owner must decide.
- A-003 may contradict DR-044: Open issue: the BRD does not decide how far ahead of an appointment reminders are sent; the run owner must decide.
- A-003 may contradict FR-059: Open issue: the BRD does not decide how far ahead of an appointment reminders are sent; the run owner must decide.
- A-003 may contradict FR-060: Open issue: the BRD does not decide how far ahead of an appointment reminders are sent; the run owner must decide.
- A-003 may contradict FR-061: Open issue: the BRD does not decide how far ahead of an appointment reminders are sent; the run owner must decide.
- A-003 may contradict FR-063: Open issue: the BRD does not decide how far ahead of an appointment reminders are sent; the run owner must decide.
- A-003 may contradict FR-064: Open issue: the BRD does not decide how far ahead of an appointment reminders are sent; the run owner must decide.
- A-003 may contradict FR-066: Open issue: the BRD does not decide how far ahead of an appointment reminders are sent; the run owner must decide.
- A-003 may contradict NFR-057: Open issue: the BRD does not decide how far ahead of an appointment reminders are sent; the run owner must decide.
- A-003 may contradict NFR-062: Open issue: the BRD does not decide how far ahead of an appointment reminders are sent; the run owner must decide.
- A-003 may contradict NFR-064: Open issue: the BRD does not decide how far ahead of an appointment reminders are sent; the run owner must decide.
- A-003 may contradict NFR-066: Open issue: the BRD does not decide how far ahead of an appointment reminders are sent; the run owner must decide.
- A-003 may contradict NFR-067: Open issue: the BRD does not decide how far ahead of an appointment reminders are sent; the run owner must decide.
- A-003 may contradict NFR-068: Open issue: the BRD does not decide how far ahead of an appointment reminders are sent; the run owner must decide.
- A-003 may contradict NFR-071: Open issue: the BRD does not decide how far ahead of an appointment reminders are sent; the run owner must decide.
- A-003 may contradict TR-051: Open issue: the BRD does not decide how far ahead of an appointment reminders are sent; the run owner must decide.
- A-003 may contradict TR-053: Open issue: the BRD does not decide how far ahead of an appointment reminders are sent; the run owner must decide.
- A-003 may contradict TR-054: Open issue: the BRD does not decide how far ahead of an appointment reminders are sent; the run owner must decide.
- A-003 may contradict TR-055: Open issue: the BRD does not decide how far ahead of an appointment reminders are sent; the run owner must decide.
- A-003 may contradict TR-056: Open issue: the BRD does not decide how far ahead of an appointment reminders are sent; the run owner must decide.
- A-003 may contradict TR-057: Open issue: the BRD does not decide how far ahead of an appointment reminders are sent; the run owner must decide.
- A-003 may contradict TR-058: Open issue: the BRD does not decide how far ahead of an appointment reminders are sent; the run owner must decide.
- A-003 may contradict TR-059: Open issue: the BRD does not decide how far ahead of an appointment reminders are sent; the run owner must decide.
- A-003 may contradict TR-060: Open issue: the BRD does not decide how far ahead of an appointment reminders are sent; the run owner must decide.
- A-003 may contradict TR-062: Open issue: the BRD does not decide how far ahead of an appointment reminders are sent; the run owner must decide.

## Backlog Refinement Required

| Requirement | Source | Why it is here | Statement |
|---|---|---|---|
| NFR-054 | Design | Clarify before assigning to an epic | Send each email and SMS reminder at the lead time the owner sets ahead of the appointment start, measured from the appointment start time |
| Unnumbered | Spec | Decide whether this is a requirement | Part of the BRD could not be turned into requirements, so nothing from it is in the spec yet. Affected BRD sections: Problem 1: Patients are not reminded of upcoming appointments automatically, Problem 2: Patients cannot act on an appointment from a reminder, Journey 1: Patient responds to an appointment reminder, Success Criteria, Scope and 1 more. |
| Unnumbered | Spec | Decide whether this is a requirement | The BRD does not decide how far ahead of an appointment reminders are sent or how many reminders each Patient receives. The run owner must decide. |
| Unnumbered | Spec | Decide whether this is a requirement | The BRD does not decide whether or how the front desk is notified when a Patient cancels or reschedules from a reminder. The run owner must decide. |
| Unnumbered | Spec | Decide whether this is a requirement | The BRD does not say whether the clinic front desk is notified when a Patient cancels or reschedules from a reminder, so no secondary actor is defined for it. The run owner must decide this. |
| Unnumbered | Spec | Decide whether this is a requirement | The BRD names email and SMS as channels but names no external email or SMS delivery system, so no system actor is defined for them. The run owner must decide whether one is to be named. |
