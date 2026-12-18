# Project Architecture

## Project Overview

This project enhances the existing Dental Clinic Management System with automated appointment reminders sent by email and SMS for upcoming appointments. Patients receive the reminders and use them to confirm, cancel or reschedule their appointments. Clinic staff can see skipped or failed reminders on appointments. All existing functionality is preserved, consistent with the existing signed requirements and architecture.

**Target users:** Patients with upcoming appointments; clinic staff who review skipped or failed reminders on appointments.

**High-level capabilities**
- Automated appointment reminders: Sends reminders of upcoming appointments to patients by email and SMS without staff action, and shows skipped or failed reminders on the appointment for clinic staff.
- Patient response handling: Lets patients confirm, cancel or reschedule an appointment directly from a reminder.

## Architecture Goals

- AG-001: Extend the existing Dental Clinic Management System as a modular monolith, adding reminder and patient response modules without changing any existing functionality, records or module interfaces: The specification requires all existing functionality to keep working, consistent with the signed requirements and architecture. The settled modular monolith, Python backend and PostgreSQL decisions meet this with the least disruption. Serves NFR-062 and NFR-070.
- AG-002: Send every due appointment reminder automatically by email and SMS, on time and only once per consented channel, at peak volume, and retry failed deliveries at most 3 times with increasing delay, recording each attempt and recording the delivery as failed against the appointment after the last attempt fails: Reminders must reach patients without staff action and without duplicates, and failed deliveries must be visible to clinic staff. This rests on the settled scheduled polling job, delivery attempt log with bounded retry, and AKS hosting decisions. Serves NFR-053, NFR-054, NFR-056, NFR-059 and NFR-060.
- AG-003: Let patients confirm, cancel or reschedule an appointment only through signed single-use links tied to their reminder, exposing only that appointment, with minimum necessary detail, over encrypted channels: Patients act directly on reminders without accounts. The settled signed single-use link decisions for identity and response intake keep each response bound to one appointment and keep patient data protected. Serves NFR-063, NFR-064, NFR-065, NFR-066 and NFR-067.
- AG-004: Keep the booking store consistent so that patient cancellations and reschedules never double-book a slot or break existing booking rules, even when they run alongside staff changes: Patient changes and staff changes write to the same existing booking records. The settled atomic conditional slot claim in PostgreSQL makes only one conflicting change succeed and keeps existing records intact. Serves NFR-061 and NFR-062.
- AG-005: Handle patient contact details and channel consent in line with HIPAA and GDPR, sending reminders only on consented channels and retaining consent and contact records for 6 years: The owner settled HIPAA and GDPR as the governing rules, with a 6-year retention period, so lawful contact depends on recorded per-channel consent. Serves NFR-065, NFR-066 and NFR-068.
- AG-006: Keep the reminder job and the patient response page available 99.9% of each calendar month, excluding announced maintenance, and recover from failures with at most 15 minutes of data loss, service restored within 4 hours and no duplicate reminders: Missed or duplicated reminders and an unavailable response page undermine the feature. The settled AKS hosting, PostgreSQL persistence and polling job decisions support these availability and recovery targets. Serves NFR-057 and NFR-058.
- AG-007: Make reminder and response activity observable to operators and clinic staff without exposing contact data, and keep the new modules separately testable and maintainable: Operators need to detect stalled polling runs and delivery failures, and the new modules must not disturb the existing system. This rests on the settled modular monolith, delivery attempt log and AKS decisions. Serves NFR-069 and NFR-070.
- AG-008: Give patients a response page and reminder content that load within 2 seconds for 95% of requests, conform to WCAG 2.2 AA, and work on mobile browsers from 360 px wide with an initial page weight under 500 KB for slow connections: Patients respond from email and SMS on mobile devices, so the page must be quick, accessible and light. This rests on the settled React with TypeScript frontend and signed-link response intake decisions. Serves NFR-055, NFR-071 and NFR-072.

## Architecture Decisions Summary

| ID | Decision | Choice | Rationale | Alternatives rejected |
|----|----------|--------|-----------|-----------------------|
| AD-001 | Architecture style | Modular monolith extending the existing system | The specification requires all existing functionality to keep working and to stay consistent with the signed requirements and architecture, and the new modules update existing booking records directly; adding modules within the existing system meets this with the least disruption. | Event-driven extension with a separate reminder service: Requires changes to the existing system to publish events; Serverless functions alongside the existing system: Splits the system across two runtime models |
| AD-002 | Frontend technology | React: React.js with TypeScript, deployed as a responsive web application | Fits only if the existing system already uses React. Otherwise it introduces a new frontend stack, against the constraints to preserve existing functionality and stay consistent with the architecture. (the owner's choice) | Django server-rendered templates: Fits only if the existing system's frontend is Django or a similar server-rendered stack |
| AD-003 | Backend technology | Python | (the owner's choice) | Same language and framework as the existing system (to be confirmed): Cannot be named until the owner confirms the existing stack; Java with Spring Boot: Breaks the modular monolith choice unless the existing system already uses Java |
| AD-004 | Database technology | PostgreSQL (Azure Database for PostgreSQL flexible server) | The appointment, patient consent and contact entities are relational. The chosen atomic conditional slot claim and the delivery-attempt log need transactional guarantees. PostgreSQL provides these as a maintained managed service on the chosen Azure platform. If the existing system already uses a supported relational engine, the constraints to preserve existing functionality and stay consistent with the signed architecture would favour keeping that engine. | MySQL (Azure Database for MySQL flexible server): The 8.0 series reached end of life in April 2026, so an upgrade to a newer 8.x line is required; MongoDB: Consistency across appointment, consent and slot documents needs multi-document transactions or careful modelling |
| AD-005 | Cloud platform and hosting | Microsoft Azure with Azure Kubernetes Service (AKS) | Suits the Python modular monolith, but only fits the preservation constraints if the system already runs on Azure or a migration is accepted. (the owner's choice) | Keep the existing system's current hosting: The hosting is unknown until the owner confirms it; AWS with Amazon EKS: Means migrating the existing system if it is hosted elsewhere |
| AD-006 | Identity and authentication | Existing system sign-in for staff plus signed single-use links for patients | The specification requires existing functionality and the signed architecture to keep working unchanged, and it has patients act directly on email and SMS reminders. Keeping the existing staff sign-in and verifying patients through signed single-use reminder links meets both requirements without adding accounts or extra steps. | Microsoft Entra ID for staff and Microsoft Entra External ID for patients over OpenID Connect: Replaces or alters the existing staff sign-in, which conflicts with preserving existing functionality; Existing system sign-in for staff plus one-time passcode verification for patients: Sends an extra message for each response, which raises SMS cost |
| AD-007 | How upcoming appointments are found and reminders are started | Scheduled polling job | The specification requires reminders sent automatically without staff action (FR-052, FR-053) while existing functionality stays unchanged; a scheduled check reads appointment data without modifying existing booking flows and covers appointments from every path, including those booked before the feature. | Booking-event scheduled reminders: Requires changing existing booking, cancel and move code to emit events, which touches existing functionality |
| AD-008 | How patient responses from a reminder reach the system | Signed single-use links to a response page in the existing system | Signed single-use links handle confirm, cancel and reschedule from both email and SMS reminders through one path. They reuse the owner's chosen patient sign-in approach and the existing modular monolith, and they let FR-058 rejections happen before any appointment changes. | SMS keyword replies through the SMS provider's inbound webhook: Reschedule needs a link or a back-and-forth SMS exchange; Inbound email reply parsing: Free-text parsing is error-prone |
| AD-009 | Recording and retrying failed reminder deliveries | Delivery attempt log with bounded automatic retry | FR-056 and FR-057 require failed email and SMS deliveries to be visible against the appointment. An attempt log with bounded retry records that clearly, recovers from transient provider errors, and stays inside the chosen Python modular monolith without adding infrastructure. | Record failure only, no automatic retry: Brief provider outages leave patients unreminded; Queue-based delivery with dead-letter recording: Adds a queue to operate alongside the monolith |
| AD-010 | Keeping time slots consistent when appointments are cancelled or moved | Atomic conditional slot claim in the booking store | The conditional slot claim makes the availability check and the slot change one step, so when two changes conflict only one succeeds. The other is rejected as FR-069 requires, and the existing booking records stay consistent as FR-061 and FR-064 require. | Pessimistic row locking on the slot before a change: Waiting transactions can slow booking under load; Serialized change queue per clinic: Adds a queue and worker to operate |
| AD-011 | Rules that govern patient contact details and channel consent | HIPAA and GDPR, with consent and contact records retained 6 years | (the owner's choice) | GDPR (EU) or UK GDPR with ePrivacy/PECR rules for electronic messages: Needs a documented lawful basis and retention schedule per data type; HIPAA with TCPA and CAN-SPAM for reminder messaging (United States): Requires business associate agreements with email and SMS providers; Follow the existing system's signed privacy and retention rules: Depends on those rules covering per-channel messaging consent, which is not confirmed |

## Non-Functional Requirements

- NFR-053: [INFERRED] System MUST run the reminder polling job at least every 15 minutes and hand each due reminder to the email or SMS service within 15 minutes of its due time.
  Basis (inferred, to confirm): Derived from the settled scheduled polling job decision; a 15-minute cycle keeps a reminder close to its due time without heavy load on the booking database.
- NFR-054: [UNCLEAR] System MUST send each email and SMS reminder at the lead time the owner sets ahead of the appointment start, measured from the appointment start time.
  Basis: The specification requires automatic reminders (FR-052, FR-053) through the settled polling job (AD-007) but leaves the lead time open.
- NFR-055: [INFERRED] System MUST load the patient response page and apply a confirm, cancel or reschedule within 2 seconds for 95% of requests, and list available reschedule slots within 3 seconds for 95% of requests.
  Basis (inferred, to confirm): Derived from the settled responsive React web response page reached from a reminder link; the owner gave no user count, so common web response limits for an interactive page are proposed.
- NFR-056: [INFERRED] System MUST finish sending all reminders due in a polling run within that run at twice the clinic's highest daily appointment volume, by scaling reminder workers out on AKS, without slowing existing booking functions.
  Basis (inferred, to confirm): Derived from the settled AKS hosting and polling job decisions; the owner gave no scale, so headroom of twice the peak daily volume is proposed.
- NFR-057: [INFERRED] System MUST keep the patient response page and the reminder job available 99.9% of each calendar month, excluding announced maintenance.
  Basis (inferred, to confirm): Derived from the settled Azure hosting: AKS with its uptime SLA (99.95%) and Azure Database for PostgreSQL flexible server publish availability above 99.9%.
- NFR-058: [INFERRED] System MUST recover from a failure with at most 15 minutes of appointment, reminder and response data lost (RPO) and service restored within 4 hours (RTO), and send no reminder twice after recovery.
  Basis (inferred, to confirm): Derived from the settled Azure Database for PostgreSQL flexible server, whose automatic backups support point-in-time restore well within a 15-minute loss window.
- NFR-059: [INFERRED] System MUST retry a failed email or SMS delivery at most 3 times with increasing delay, log every attempt, and record the delivery as failed against the appointment after the last attempt fails.
  Basis (inferred, to confirm): Derived from the settled delivery attempt log with bounded automatic retry decision, which states no retry count; 3 attempts is proposed.
- NFR-060: System MUST send no more than one reminder per appointment on each consented channel, across polling runs, restarts and parallel workers.
  Basis: Rests on the one-reminder-per-channel assumption and the settled polling job and delivery retry decisions (AD-007, AD-009).
- NFR-061: System MUST claim time slots atomically and conditionally in the booking store, so that no slot is booked twice when a patient cancellation or reschedule runs alongside a staff booking change.
  Basis: Rests on the settled atomic conditional slot claim decision (AD-010) and PostgreSQL transactional guarantees (AD-004).
- NFR-062: System MUST keep all existing Dental Clinic Management System functionality working as before, so that staff actions produce the same outcomes and existing appointment and patient records stay unchanged except for the status changes patient responses make.
  Basis: Rests on the specification's constraint to preserve existing functionality, the owner's note and the settled modular monolith decision (AD-001).
- NFR-063: [INFERRED] System MUST accept a patient response only through a cryptographically signed link that is tied to the reminder for that patient's appointment, applies at most one response and expires no later than the appointment start time, and reject any other response with no change to any appointment.
  Basis (inferred, to confirm): Derived from the settled signed single-use link decision; expiry at appointment start is proposed because a response after that time cannot act on the appointment.
- NFR-064: System MUST show skipped and failed reminder records only to clinic staff signed in through the existing system sign-in, and limit each patient link to the appointment it was sent for.
  Basis: Rests on the settled identity decision of existing staff sign-in plus signed single-use patient links (AD-006).
- NFR-065: [INFERRED] System MUST limit reminder messages and the patient response page to the appointment date, time, clinic and response options, with no clinical details.
  Basis (inferred, to confirm): HIPAA, which the owner named, requires disclosing only the minimum necessary health information, and SMS and email are not secure channels.
- NFR-066: [INFERRED] System MUST encrypt all traffic to the response page, the database and the email and SMS services with TLS 1.2 or later, and encrypt stored appointment, consent and contact data at rest with AES-256.
  Basis (inferred, to confirm): HIPAA and GDPR, which the owner named, require protecting patient data in transit and at rest; Azure Database for PostgreSQL flexible server encrypts storage with AES-256.
- NFR-067: [INFERRED] System MUST meet OWASP ASVS Level 2 for the patient response page and its endpoints.
  Basis (inferred, to confirm): OWASP ASVS Level 2, the standard for applications that handle sensitive data, applies because the page is public and acts on patient appointments.
- NFR-068: System MUST comply with HIPAA and GDPR for patient contact details and channel consent by sending reminders only on channels with recorded consent and retaining consent and contact records for 6 years.
  Basis: Rests on the owner's settled regulation decision of HIPAA and GDPR with a 6-year retention period (AD-011).
- NFR-069: [INFERRED] System MUST log every reminder send, skip, failed attempt and patient response with its appointment id and outcome, without writing email addresses or mobile numbers to logs, and alert operators when the polling job has not completed for two intervals or when delivery failures exceed 5% of attempts in an hour.
  Basis (inferred, to confirm): Derived from the settled delivery attempt log and polling job decisions; contact details are kept out of logs under HIPAA and GDPR, which the owner named.
- NFR-070: [INFERRED] System MUST keep the reminder and patient response modules separate within the monolith, change no existing module interface, and cover the new code with automated tests reaching at least 80% line coverage.
  Basis (inferred, to confirm): Derived from the settled modular monolith extending the existing system and the constraint to preserve existing functionality.
- NFR-071: [INFERRED] System MUST make the patient response page and the reminder email content conform to WCAG 2.2 AA.
  Basis (inferred, to confirm): WCAG 2.2 AA is the accessibility standard for public apps, and patients of any ability use the response page.
- NFR-072: [INFERRED] System MUST make the patient response page usable on current mobile browsers from 360 px wide, with an initial page weight under 500 KB so that it loads on slow mobile connections.
  Basis (inferred, to confirm): Derived from the settled responsive React web app and SMS reminder links, which patients open on phones over mobile networks.

- Open issue: The specification gives no lead time for sending a reminder ahead of the appointment (NFR-054); the clinic owner decides it.

## Data Requirements

- DR-035: System MUST store each appointment record with its patient, time slot and status (booked, confirmed, cancelled or moved), and write every status change made from a reminder response to the existing appointment booking records where clinic staff see it.
  Basis: Rests on the modular monolith (AD-001) and PostgreSQL persistence (AD-004) decisions, and serves FR-059, FR-061, FR-064 and FR-066, which require reminder responses to update the booking records staff use.
- DR-036: System MUST record patient consent per patient and per channel (email, SMS), with its consent state and the time it was recorded, and send a reminder only on a channel whose consent is recorded as given at send time.
  Basis: Rests on the settled HIPAA and GDPR consent rules (AD-011) and PostgreSQL persistence (AD-004), and serves FR-054 and FR-055, which skip reminders on channels without consent.
- DR-037: System MUST hold the patient's email address and mobile number on file, and skip the reminder on a channel whose address or number is missing or unusable, recording the skip reason against the appointment.
  Basis: Rests on the settled contact regulation decision (AD-011) and PostgreSQL persistence (AD-004), and serves FR-054 and FR-055, which require skipped reminders to be recorded with their reason.
- DR-038: System MUST retain patient consent and contact records for 6 years, as HIPAA and GDPR require.
  Basis: Rests on the owner's settled decision AD-011, which sets HIPAA and GDPR with a 6-year retention of consent and contact records.
- DR-039: System MUST write a delivery attempt log entry for every reminder against its appointment and channel, recording whether it was sent, skipped or failed, the skip or failure reason, the attempt count and the time, and record a delivery as failed, visible to clinic staff, when it still fails after the bounded automatic retries.
  Basis: Rests on the settled delivery attempt log with bounded automatic retry (AD-009) and PostgreSQL persistence (AD-004), and serves FR-052 to FR-057.
- DR-040: System MUST enforce, by a uniqueness constraint in the store, at most one reminder per appointment per consented channel, so that a repeated run of the polling job never sends a second reminder.
  Basis: Rests on the settled scheduled polling job (AD-007) and PostgreSQL persistence (AD-004), and serves FR-052 and FR-053.
- DR-041: System MUST store each signed response link tied to the reminder and appointment it was sent for, accept each link at most once, and reject a response whose link is unknown, already used or not tied to that appointment without changing any appointment.
  Basis: Rests on the settled signed single-use response links (AD-008), patient identity approach (AD-006) and PostgreSQL persistence (AD-004), and serves FR-058, FR-060 and FR-067.
- DR-042: System MUST allow a time slot to be held by at most one appointment, release the slot on cancellation, claim the new slot and release the original slot of a reschedule in one atomic conditional operation, and leave the original appointment unchanged when the claim fails or a booking rule is broken.
  Basis: Rests on the settled atomic conditional slot claim (AD-010) and PostgreSQL persistence (AD-004), and serves FR-061 to FR-065 and FR-069.
- DR-043: [INFERRED] System MUST keep delivery attempt log entries and response link records for as long as the appointment record they belong to is kept in the existing system.
  Basis (inferred, to confirm): Derived from the constraint that the feature stays consistent with the existing system, which keeps appointment records.
- DR-044: [INFERRED] System MUST cover appointment, consent, contact, delivery log and response link data with automated database backups with point-in-time restore, retained for at least 7 days, with a recovery point objective of 15 minutes or less and a recovery time objective of 4 hours or less.
  Basis (inferred, to confirm): Derived from the automated backups and point-in-time restore that Azure Database for PostgreSQL flexible server provides, the settled database.
- DR-045: [INFERRED] System MUST apply schema changes for reminders and patient responses as versioned, additive migrations that leave existing appointment and patient records unchanged and keep every existing staff action producing the same outcome as before.
  Basis (inferred, to confirm): Derived from the constraints that existing Dental Clinic Management System functionality keeps working and that changes to it are out of scope.

## AI Consideration

**Status:** Not applicable

**Rationale:** The specification describes no AI feature.

## Technology Stack

| Layer | Technology | Version | Justification (NFR/DR/AIR) | Alternative rejected |
|-------|------------|---------|----------------------------|----------------------|
| Frontend | React.js with TypeScript (responsive web application) | Not stated | TR-052, NFR-055, NFR-071, NFR-072, NFR-065 | Django server-rendered templates: Fits only if the existing system's frontend is Django or a similar server-rendered stack |
| Backend | Python | Not stated | TR-050, TR-051, TR-058, NFR-062, NFR-070 | Java with Spring Boot: Breaks the modular monolith choice unless the existing system already uses Java |
| Database | PostgreSQL (Azure Database for PostgreSQL flexible server) | 18.7 | TR-053, TR-060, TR-062, DR-035, DR-036, DR-037, DR-039, DR-040, DR-041, DR-042, DR-044, NFR-061, NFR-066, NFR-058 | MySQL (Azure Database for MySQL flexible server): The 8.0 series reached end of life in April 2026, so an upgrade to a newer 8.x line is required |
| Infrastructure | Microsoft Azure with Azure Kubernetes Service (AKS) | managed service, no version | TR-054, TR-055, TR-063, NFR-056, NFR-057, NFR-058 | AWS with Amazon EKS: Means migrating the existing system if it is hosted elsewhere |

### Technology Stack Validation
- Preserve existing functionality: The Python backend and the React with TypeScript frontend add the reminder and patient response modules inside the existing modular monolith (TR-050, TR-051, TR-052). Schema changes are versioned, additive PostgreSQL migrations (TR-062, DR-045). Existing staff actions and records therefore stay unchanged (NFR-062, NFR-070).
- Timely, single and retried reminder delivery: The scheduled polling job on Azure Kubernetes Service runs at least every 15 minutes and scales reminder workers out horizontally (TR-054, TR-055, NFR-053, NFR-056). A PostgreSQL uniqueness constraint allows one reminder per appointment per consented channel (DR-040, NFR-060). The PostgreSQL delivery attempt log records up to 3 retries with increasing delay (TR-059, NFR-059, DR-039).
- Slot consistency: Each cancel and reschedule is one atomic conditional slot claim in a single PostgreSQL transaction, so no slot is booked twice (TR-060, NFR-061, DR-042).
- Availability and recovery: The response service runs with multiple replicas on Azure Kubernetes Service, toward 99.9% monthly availability (TR-054, NFR-057). Azure Database for PostgreSQL flexible server provides point-in-time backups kept at least 7 days, with an RPO of 15 minutes or less and an RTO of 4 hours or less (TR-053, DR-044, NFR-058).
- Security and privacy (HIPAA and GDPR): Traffic uses TLS 1.2 or later, and stored appointment, consent and contact data is encrypted at rest with AES-256 on Azure Database for PostgreSQL (TR-053, TR-056, TR-057, NFR-066). Patients act only through signed single-use links stored in PostgreSQL (TR-061, DR-041, NFR-063, NFR-064, NFR-067). Consent and contact records are kept for 6 years (DR-036, DR-038, NFR-068).
- Patient response page performance and accessibility: The React with TypeScript response page responds within 2 seconds for 95% of requests and lists reschedule slots within 3 seconds for 95% of requests (NFR-055). It works from 360 px wide with an initial page weight under 500 KB (NFR-072) and conforms to WCAG 2.2 AA (TR-052, NFR-071).
- Observability and testability: The workers and response service on Azure Kubernetes Service emit structured logs and metrics without contact data (TR-063, NFR-069). An automated pipeline reaches at least 80% line coverage on the new code and runs regression tests of existing staff booking actions before deploying to Azure Kubernetes Service (TR-064, NFR-070).

- Open issue: the specification gives no version for React.js with TypeScript (responsive web application) (frontend); the platform owner decides it
- Open issue: the specification gives no version for Python (backend); the platform owner decides it

## Technical Requirements

- TR-050: System MUST add the reminder module and the patient response module as separate modules inside the existing Dental Clinic Management System modular monolith, calling existing booking logic through its current interfaces and changing no existing module interface. Justified by NFR-062, NFR-070, DR-045.
  Basis: Implements the settled modular monolith architecture style (AD-001) so that existing functionality, records and module interfaces stay unchanged.
- TR-051: System MUST implement the reminder module, the patient response handling and their background processing in Python, within the existing system's backend. Justified by NFR-070, NFR-062.
  Basis: Implements the settled Python backend decision (AD-003) within the modular monolith (AD-001) for automatic reminders and patient confirm, cancel and reschedule handling.
- TR-052: System MUST build the patient response page in React with TypeScript as part of the existing responsive web application, offering confirm, cancel and reschedule with reschedule slot selection. Justified by NFR-055, NFR-071, NFR-072, NFR-065.
  Basis: Implements the settled React with TypeScript frontend decision (AD-002) and the signed-link response page (AD-008), meeting the response time, accessibility, mobile and minimum-detail targets.
- TR-053: System MUST store appointment status changes, consent, contact details, the delivery attempt log, one-reminder uniqueness and response link records in the existing PostgreSQL database on Azure Database for PostgreSQL flexible server, with encryption at rest and automated point-in-time backups enabled. Justified by DR-035, DR-036, DR-037, DR-039, DR-040, DR-041, DR-044, NFR-066, NFR-058.
  Basis: Implements the settled PostgreSQL persistence decision (AD-004) for the reminder and response data, together with its encryption and recovery requirements.
- TR-054: System MUST run the reminder workers and the patient response service as containers on Azure Kubernetes Service, with the response service running multiple replicas and the reminder workers scaling out horizontally. Justified by NFR-057, NFR-056, NFR-058.
  Basis: Implements the settled Azure Kubernetes Service hosting decision (AD-005) to meet the availability, peak-volume and recovery targets.
- TR-055: System MUST find due appointments with a scheduled polling job on AKS that runs at least every 15 minutes. The job selects each appointment within the owner-set lead time, checks recorded consent and contact details per channel, and claims one reminder per appointment per channel through the database uniqueness constraint before handing it to the email or SMS service. Justified by NFR-053, NFR-054, NFR-060, NFR-068, DR-040, DR-036, DR-037.
  Basis: Implements the settled scheduled polling trigger (AD-007) under the HIPAA and GDPR consent rules (AD-011), so reminders go out on time, once and only on consented channels.
- TR-056: System MUST send email reminders through the email service over TLS 1.2 or later, with each message carrying only the appointment date, time, clinic and signed response link, and write the service's delivery result for each attempt to the delivery attempt log. Justified by NFR-059, NFR-066, NFR-065, DR-039.
  Basis: Implements the email channel under the settled delivery attempt log (AD-009) and signed-link response decisions (AD-008), meeting the encryption and minimum-detail targets.
- TR-057: System MUST send SMS reminders through the SMS service over TLS 1.2 or later, with each message carrying only the appointment date, time, clinic and signed response link, and write the service's delivery result for each attempt to the delivery attempt log. Justified by NFR-059, NFR-066, NFR-065, DR-039.
  Basis: Implements the SMS channel under the settled delivery attempt log (AD-009) and signed-link response decisions (AD-008), meeting the encryption and minimum-detail targets.
- TR-058: System MUST apply every confirm, cancel and reschedule through the existing Dental Clinic Management System booking logic and records, applying the same booking rules as staff changes and showing the resulting status where clinic staff already see appointments. Justified by NFR-062, DR-035.
  Basis: Implements the settled modular monolith (AD-001) and response intake (AD-008) decisions so that patient responses produce the same outcomes as staff actions.
- TR-059: System MUST retry a failed email or SMS delivery at most 3 times with increasing delay, write each attempt to the delivery attempt log, and record the delivery as failed against the appointment for clinic staff after the last attempt fails. Justified by NFR-059, DR-039.
  Basis: Implements the settled delivery attempt log with bounded automatic retry (AD-009).
- TR-060: System MUST cancel and reschedule appointments with an atomic conditional slot claim in PostgreSQL, where a reschedule claims the new slot and releases the original in one transaction, and leave the original appointment unchanged when the claim fails or a booking rule is broken. Justified by NFR-061, DR-042.
  Basis: Implements the settled atomic conditional slot claim (AD-010) on the settled PostgreSQL store (AD-004) so that no slot is double-booked.
- TR-061: System MUST authenticate clinic staff through the existing system sign-in, and authenticate patients only by cryptographically signed single-use links tied to their reminder and appointment and expiring no later than the appointment start, with signing keys kept outside the code and images. Justified by NFR-063, NFR-064, NFR-067, DR-041.
  Basis: Implements the settled identity decision (AD-006): existing staff sign-in plus signed single-use links for patients.
- TR-062: System MUST apply schema changes for reminders and patient responses as versioned, additive PostgreSQL migrations run as part of each deployment, leaving existing appointment and patient records unchanged. Justified by DR-045, NFR-062.
  Basis: Implements the additive migration requirement on the settled PostgreSQL store (AD-004) within the modular monolith (AD-001).
- TR-063: System MUST emit structured logs and metrics from the reminder workers and response service on AKS. They cover every send, skip, failed attempt and response by appointment id, with no email addresses or mobile numbers. Alerts fire when polling misses two intervals or delivery failures exceed 5% of attempts in an hour. Justified by NFR-069.
  Basis: Implements the observability and alerting target on the settled AKS deployment (AD-005) and the delivery failure handling (AD-009).
- TR-064: [INFERRED] System MUST build the new modules through an automated pipeline that runs unit tests reaching at least 80% line coverage, plus regression tests of existing staff booking actions, before deploying container images to AKS. Justified by NFR-070, NFR-062.
  Basis (inferred, to confirm): Derived from the maintainability and preserve-existing NFRs and the settled AKS deployment target.

- Open issue: No input gives the reminder lead time before the appointment that the polling job in TR-055 uses (NFR-054); the clinic owner decides it.

## Domain Entities

- Appointment: A booked appointment in the existing Dental Clinic Management System that a patient can confirm, cancel or move. Its time slot changes through an atomic conditional slot claim (AD-010), and reminders for it are found by the scheduled polling job (AD-007). Attributes: appointment id (identifier), patient reference, clinic reference, time slot (start date and time), status (booked, confirmed, cancelled, moved), last status change timestamp. Relationships: belongs to one patient, whose Patient contact details hold the email address and mobile number reminders go to; reminders for it are gated by that patient's Patient consent per channel; has zero or more reminder delivery attempts recorded against it (AD-009).
- Patient consent: The recorded consent of one patient per reminder channel. It gates whether email or SMS reminders are sent, and it is retained 6 years under the HIPAA and GDPR rules settled in AD-011. Attributes: consent id (identifier), patient reference, channel (email or SMS), consent given (yes or no), recorded timestamp, retention end date (6 years after recording, AD-011). Relationships: belongs to one patient; governs reminders sent for that patient's Appointments on its channel; applies to the matching channel in that patient's Patient contact details.
- Patient contact details: The email address and mobile number on file for a patient, used to deliver appointment reminders. Retained 6 years under AD-011. Attributes: patient reference (identifier), email address, mobile number, last updated timestamp. Relationships: belongs to one patient; used as the delivery address for reminders about that patient's Appointments; each channel's use is gated by the patient's Patient consent for that channel.

- Open issue: The specification names the Appointment, Patient consent and Patient contact details entities but not their fields, keys or relationships; the attributes and relationships listed here are proposed from what each entity represents and from the existing system's booking records, and the product owner with the existing system's data owner confirms them against the existing schema.

## Deployment Topology

The Dental Clinic Management System runs as a Python modular monolith on Microsoft Azure Kubernetes Service (AKS), with the new reminder and patient response modules inside it. Its data sits in a managed Azure Database for PostgreSQL flexible server, and patients use the React response page in their own browser.

| Component | Where it runs | Scaling | Availability |
|-----------|---------------|---------|--------------|
| Dental Clinic Management System modular monolith (existing modules plus the reminder and patient response modules and the response page endpoints) | Azure Kubernetes Service (AKS) cluster | Horizontal pod autoscaling of the application pods on AKS (proposed) | 99.9% of each calendar month for the patient response page, excluding announced maintenance (NFR-057); recovery with RPO of at most 15 minutes and RTO of at most 4 hours (NFR-058) |
| Reminder polling job and reminder workers | Azure Kubernetes Service (AKS) cluster, as a scheduled job within the modular monolith | Runs at least every 15 minutes (NFR-053). Reminder workers scale out on AKS to finish all reminders due in a run within that run at twice the clinic's highest daily appointment volume, without slowing existing booking functions (NFR-056). | 99.9% of each calendar month, excluding announced maintenance (NFR-057); sends no reminder twice after recovery (NFR-058, NFR-060) |
| Patient response web page (React with TypeScript) | Patient's web browser on their own device | Per device | Not applicable: runs on the user's device |
| PostgreSQL database (booking store, consent, contact and delivery-attempt records) | Azure Database for PostgreSQL flexible server (managed service) | Vertical compute and storage scaling of the managed flexible server (proposed) | Zone-redundant high availability of the flexible server (proposed), meeting an RPO of at most 15 minutes and an RTO of at most 4 hours (NFR-058) |

- Open issue: No planned item sets how the modular monolith's application pods scale on AKS. Horizontal pod autoscaling is proposed, and the owner confirms it.
- Open issue: No planned item sets the scaling or the high-availability mode of the Azure Database for PostgreSQL flexible server. Vertical scaling and zone-redundant high availability are proposed, and the owner confirms them.

## Integration Architecture

| Integration | Direction | Protocol | Auth | Failure handling |
|-------------|-----------|----------|------|------------------|
| Email service (provider to be named) | Outbound: the reminder module sends reminders to the service. Delivery results return to the delivery attempt log (TR-056). | Provider HTTPS API over TLS 1.2 or later (NFR-066, TR-056); HTTPS API (proposed) | Provider API credential kept outside the code and container images, read at runtime by the AKS workloads (proposed, following the TR-061 key-handling rule) | Each failed delivery is retried at most 3 times with increasing delay, and every attempt is logged. After the last failure the delivery is recorded as failed against the appointment and shown to signed-in clinic staff (NFR-059, TR-059, AD-009). Operators are alerted when failures exceed 5% of attempts in an hour (NFR-069). A database uniqueness claim ensures no second reminder per channel (NFR-060). |
| SMS service (provider to be named) | Outbound: the reminder module sends reminders to the service. Delivery results return to the delivery attempt log (TR-057). | Provider HTTPS API over TLS 1.2 or later (NFR-066, TR-057); HTTPS API (proposed) | Provider API credential kept outside the code and container images, read at runtime by the AKS workloads (proposed, following the TR-061 key-handling rule) | Each failed delivery is retried at most 3 times with increasing delay, and every attempt is logged. After the last failure the delivery is recorded as failed against the appointment and shown to signed-in clinic staff (NFR-059, TR-059, AD-009). Operators are alerted when failures exceed 5% of attempts in an hour (NFR-069). A database uniqueness claim ensures no second reminder per channel (NFR-060). |
| Dental Clinic Management System booking logic and records | Inbound patient responses arrive through signed links to the response page (AD-008). The new modules then call the existing booking logic through its current interfaces (TR-050, TR-058). | Patient browser to response page over HTTPS with TLS 1.2 or later (NFR-066). In-process module calls inside the modular monolith (AD-001, TR-050). | Clinic staff use the existing system sign-in. Patients use cryptographically signed single-use links tied to their reminder and appointment, expiring no later than the appointment start (AD-006, TR-061, NFR-063). | An invalid, used or expired link is rejected with no change to any appointment (NFR-063). A reschedule whose atomic slot claim fails, or that breaks a booking rule, leaves the original appointment unchanged (TR-060, NFR-061). |
| Azure Database for PostgreSQL flexible server | Outbound from the reminder workers and the patient response service on AKS | PostgreSQL protocol over TLS 1.2 or later (NFR-066, TR-053) | Azure managed identity of the AKS workloads through Microsoft Entra authentication for PostgreSQL (proposed) | An atomic conditional slot claim rolls back as one transaction on conflict (TR-060, AD-010). Automated point-in-time backups meet an RPO of 15 minutes and an RTO of 4 hours, with no duplicate reminder after recovery (TR-053, NFR-058). |

- Open issue: No input names the email service or the SMS service provider; the product owner names them.
- Open issue: The provider API protocol (HTTPS API) and API credential handling for the email and SMS services are proposed; the solution architect confirms them.
- Open issue: Database authentication through an Azure managed identity with Microsoft Entra authentication is proposed; the solution architect confirms it.

## Security and Threat Model

Clinic staff sign in through the existing Dental Clinic Management System sign-in, unchanged. Patients prove who they are only through cryptographically signed, single-use links in their email and SMS reminders. Each link is tied to one appointment and expires no later than its start time (AD-006, AD-008, NFR-063). Traffic to the response page, the database and the email and SMS services uses TLS 1.2 or later. Stored appointment, consent and contact data is encrypted at rest with AES-256 (NFR-066).

**Threats and mitigations**
- Forged or tampered patient response link: A response is accepted only through a cryptographically signed link tied to that patient's appointment reminder. Any link that fails verification is rejected with no change to any appointment (NFR-063, AD-008).
- Replay or reuse of a reminder link: Each link applies at most one response and expires no later than the appointment start time. Later uses are rejected before any appointment changes (NFR-063).
- Patient link used to view or change other appointments: A patient link exposes only the appointment it was sent for (NFR-064).
- Unauthorised viewing of skipped and failed reminder records: These records are shown only to clinic staff signed in through the existing system sign-in (NFR-064, AD-006).
- Disclosure of clinical information through reminders or a forwarded link: Reminder messages and the response page carry only the appointment date, time, clinic and response options, with no clinical details (NFR-065).
- Interception of data in transit to the email and SMS services or the database: All traffic to the response page, the database and the email and SMS services uses TLS 1.2 or later (NFR-066).
- Exposure of stored appointment, consent and contact data: Stored appointment, consent and contact data is encrypted at rest with AES-256 in the managed PostgreSQL store (NFR-066, AD-004).
- Web attacks on the public patient response page and its endpoints: The page and its endpoints meet OWASP ASVS Level 2 (NFR-067).
- Contact details leaked through logs: Logs record each send, skip, failed attempt and response by appointment id and outcome, without email addresses or mobile numbers (NFR-069).
- Messaging a patient on a channel without consent: Reminders are sent only on channels with recorded consent. Consent and contact records are kept for 6 years under HIPAA and GDPR (NFR-068, AD-011).
- Concurrent conflicting changes corrupting booking records: Time slots are claimed atomically and conditionally in the booking store, so only one conflicting change succeeds and the other is rejected (NFR-061, AD-010).
- Duplicate reminders sent by parallel workers or after recovery: At most one reminder is sent per appointment on each consented channel, across polling runs, restarts and parallel workers. No reminder is sent twice after recovery (NFR-060, NFR-058).

## Observability

The reminder and patient response modules run in the Python modular monolith on Azure Kubernetes Service. Every reminder send, skip, failed attempt and patient response is logged with its appointment id and outcome, without email addresses or mobile numbers. Metrics on polling runs, delivery outcomes and response page latency are checked against the planned NFR targets. Operators are alerted when the polling job stalls or when delivery failures rise.

**Signals**
- Log: reminder events: Each reminder send, skip and failed delivery attempt is logged with its appointment id, channel and outcome, and no email address or mobile number is written. The log goes to the platform's central log store for the AKS workloads. It checks NFR-069, and the attempt history it holds checks the retry limit in NFR-059.
- Log: patient responses: Each confirm, cancel or reschedule response, and each rejected link, is logged with its appointment id and outcome, without contact details. The log goes to the same central log store. It checks NFR-069, and the rejected-link entries check NFR-063.
- Metric: polling run completion and lag: The time each polling run completes is recorded, together with the delay between each reminder's due time and its handoff to the email or SMS service. This is checked against the 15-minute interval and the 15-minute handoff in NFR-053. The duration of each run against its interval checks NFR-056.
- Metric: delivery outcomes: Delivery attempts, successes, retries and final failures are counted per hour for each channel. These counts are read from the delivery attempt log in PostgreSQL. They check NFR-059, and the hourly failure rate feeds the NFR-069 alert.
- Metric: duplicate sends: The number of reminders sent per appointment per channel is counted, and any count above one is flagged. This checks NFR-060 and the no-resend-after-recovery condition in NFR-058.
- Metric: response page latency: The 95th percentile latency is measured for response page loads and for confirm, cancel and reschedule actions against 2 seconds, and for reschedule slot listing against 3 seconds. This checks NFR-055.
- Metric: availability: Monthly uptime of the patient response page and the reminder job is measured, excluding announced maintenance, against 99.9%. This checks NFR-057.
- Alert: polling job stalled: Operators are alerted when the polling job has not completed for two consecutive intervals. This checks NFR-069 and protects NFR-053.
- Alert: delivery failure rate: Operators are alerted when delivery failures exceed 5% of attempts in an hour. This checks NFR-069 and NFR-059.

- Open issue: The settled decisions do not name the log and metric store, the alerting tool or who receives operator alerts for the AKS deployment. The owner's operations lead decides them.

## Cost and Capacity

Load is set by the clinic's daily appointment volume. That volume drives the number of reminders each polling run sends and the patient responses that follow. NFR-056 sizes reminder sending for twice the clinic's highest daily appointment volume. Running cost is driven mainly by per-message email and SMS provider charges, the AKS worker capacity for the reminder job, and the Azure Database for PostgreSQL flexible server.

**Cost and capacity drivers**
- SMS and email message volume: NFR-060 bounds message count to at most one reminder per appointment on each consented channel, across polling runs, restarts and parallel workers. NFR-068 limits sends to channels with recorded consent. NFR-059 caps retries at 3 per failed delivery. AD-006 and AD-008 use signed single-use links, so no extra verification messages are sent. Per-message prices and the clinic's daily appointment volume are not stated (see open issues).
- Reminder worker capacity on AKS: NFR-053 runs the polling job at least every 15 minutes. NFR-056 requires each run to finish all due reminders at twice the clinic's highest daily appointment volume by scaling reminder workers out on AKS (AD-005), without slowing existing booking functions. The worker count and node size follow from that volume, which is not stated.
- Patient response page traffic: NFR-055 sizes the response page to answer within 2 seconds, and list reschedule slots within 3 seconds, for 95% of requests. Its load is at most one response per reminder link, per NFR-063. NFR-057 requires 99.9% monthly availability, which sets the replica count needed on AKS.
- Database: Azure Database for PostgreSQL flexible server (AD-004) holds appointments, consent, contact data and the delivery-attempt log. Storage grows with the 6-year retention of consent and contact records (NFR-068) and with every logged attempt (NFR-059, NFR-069). NFR-058 requires an RPO of 15 minutes and an RTO of 4 hours, which drives the backup and recovery configuration.
- Logging and monitoring: NFR-069 requires logging of every send, skip, failed attempt and response, plus alerts on a stalled polling job or on delivery failures above 5% of attempts in an hour. Log volume therefore scales with reminder volume.

- Open issue: The specification gives no daily appointment volume or peak per clinic, so reminder, worker and database sizing cannot be numbered; the clinic owner provides it.
- Open issue: No budget or per-message email and SMS pricing is given, because the providers are not chosen; the owner decides the providers and the cost ceiling.

## Technical Constraints & Assumptions

**Constraints**
- C-001: All existing functionality of the Dental Clinic Management System must keep working as before and stay consistent with the signed requirements and architecture. This forces the reminder and response features to be added as modules inside the existing system (AD-001) and keeps the existing staff sign-in unchanged (AD-006).
- C-002: Changes to existing functionality of the Dental Clinic Management System are out of scope. This forbids changing the existing booking, cancel and move code. Upcoming appointments are therefore found by a scheduled polling job that reads appointment data (AD-007), not by booking events.
- C-003: Reminders are sent by email and by SMS, and only through these two channels. This forces one response path that works from both channels: signed single-use links to a response page in the existing system (AD-008). It also requires delivery attempts to be logged per channel (AD-009).
- C-004: Patient contact details and channel consent are governed by HIPAA and GDPR, and consent and contact records are retained for 6 years (AD-011). This forces consent to be stored per channel and kept for the full 6-year retention period.

**Assumptions**
- A-001: Reminders go only to channels for which the patient's consent has been recorded. If this is false, the consent check before sending and the per-channel consent records would not be enough to meet HIPAA and GDPR.
- A-002: Each patient receives one reminder per appointment on each consented channel, sent ahead of the appointment. If more than one reminder per channel is needed, the polling job and the delivery attempt log must track several reminders per appointment.
- A-003: A response acts on an appointment only when it is tied to the reminder sent for that patient's appointment. If responses must be accepted without a reminder link, the signed single-use link verification (AD-006, AD-008) no longer covers patient authentication.
- A-004: The front desk sees cancellations and reschedules made from a reminder through the updated appointment in the Dental Clinic Management System. If a separate notification to staff is needed, a staff notification path must be added to the design.
- A-005: The existing Dental Clinic Management System uses React with TypeScript and Python, and runs on Microsoft Azure or can be moved to Azure Kubernetes Service. If any of these is false, the settled frontend, backend and hosting choices (AD-002, AD-003, AD-005) need a migration of the existing system, which conflicts with C-001.
- A-006: Existing booking records can be held in, or reached through, the settled PostgreSQL store on Azure Database for PostgreSQL flexible server (AD-004). If the existing system uses another engine that cannot be moved, the atomic conditional slot claim (AD-010) must be built on that engine instead.
- Non-functional requirements: The owner declined this question, and neither the plan nor the owner's notes give quantitative performance, availability or capacity targets. The design assumes the existing system's current service levels apply to the new modules. If stricter targets are required, the polling interval, retry bounds and hosting capacity must be revisited.
- Architecture style (Modular monolith extending the existing system) relies on: Background job scheduler within the existing system.
- Frontend technology (React: React.js with TypeScript, deployed as a responsive web application) relies on: Confirmation that the existing system's UI is React; Team skill in React and JavaScript tooling.
- Database technology (PostgreSQL (Azure Database for PostgreSQL flexible server)) relies on: Azure Database for PostgreSQL flexible server; Team skill in PostgreSQL administration.
- Cloud platform and hosting (Microsoft Azure with Azure Kubernetes Service (AKS)) relies on: Azure subscription; Kubernetes operations skills; Container image of the existing system.
- Identity and authentication (Existing system sign-in for staff plus signed single-use links for patients) relies on: Secure storage for the token signing key, such as Azure Key Vault.
- Recording and retrying failed reminder deliveries (Delivery attempt log with bounded automatic retry) relies on: Delivery status or error responses from the email and SMS providers.
- Keeping time slots consistent when appointments are cancelled or moved (Atomic conditional slot claim in the booking store) relies on: A database with transactions and unique constraints, not yet chosen.

- Open issue: The specification does not say how far ahead of an appointment reminders are sent; the run owner decides it.

## Development Workflow

1. Make the code change in the existing Dental Clinic Management System codebase. Backend changes go in a Python module within the modular monolith. Frontend changes go in the React with TypeScript web application. No separate service is created.
2. Write any database change as a schema migration for the PostgreSQL booking store. The migration adds the new reminder, consent, contact and delivery-attempt structures without altering existing booking behaviour.
3. Run the automated test suite on the change. It includes regression tests showing that existing booking, cancel and move functionality still works as specified in the signed requirements.
4. Build the responsive React with TypeScript frontend. Package it with the Python modular monolith, including the scheduled reminder polling job, as a container image for Azure Kubernetes Service.
5. Apply the schema migrations to Azure Database for PostgreSQL flexible server before the new application version starts.
6. Deploy the container image to Azure Kubernetes Service as a rolling update of the existing system. The scheduled polling job runs from the same release.
7. Verify the running system after deployment. Reminders are sent by email and SMS. Signed single-use response links confirm, cancel and reschedule appointments. Delivery attempts are logged. Existing functionality keeps working.

## Models

### System Context

![System Context](diagrams/project-architecture.design/system-context.svg)

- Patient (person): Receives reminders and confirms, cancels or reschedules appointments
- Clinic staff (person): Reviews skipped or failed reminders on appointments
- Dental Clinic Management System (software system, Python, React.js with TypeScript): Sends appointment reminders and handles patient responses
- Email service (external system, HTTPS API) [OPEN ISSUE]: Delivers reminder emails to patients
- SMS service (external system, HTTPS API) [OPEN ISSUE]: Delivers reminder SMS messages to patients
- Patient to Dental Clinic Management System: confirms, cancels or reschedules via signed link over HTTPS
- Clinic staff to Dental Clinic Management System: views skipped or failed reminders after sign-in
- Dental Clinic Management System to Email service: sends reminder emails over HTTPS
- Dental Clinic Management System to SMS service: sends reminder SMS over HTTPS
- Email service to Patient: delivers reminder email
- SMS service to Patient: delivers reminder SMS

### Component Architecture

![Component Architecture](diagrams/project-architecture.design/component-architecture.svg)

- Clinic staff (person): Sees appointment status and failed deliveries
- Patient (person): Confirms, cancels or reschedules from a reminder
- Patient response page (container, React.js with TypeScript): Offers confirm, cancel and reschedule with slot selection
- Scheduled polling job (container, Python) [OPEN ISSUE]: Finds due appointments at least every 15 minutes; lead time open
- Reminder module (container, Python): Sends reminders on consented channels and retries failures up to 3 times
- Patient response module (container, Python): Verifies signed single-use links and applies patient responses
- Existing system sign-in (container): Authenticates clinic staff
- Booking logic and records (container): Existing booking rules applied to every appointment change
- PostgreSQL database (database container, Azure Database for PostgreSQL flexible server 18.7): Stores appointments, consent, contacts, attempt log and links
- Email service (external system, HTTPS API) [OPEN ISSUE]: Delivers email reminders; provider to be named
- SMS service (external system, HTTPS API) [OPEN ISSUE]: Delivers SMS reminders; provider to be named
- Scheduled polling job to PostgreSQL database: reads due appointments, consent; claims one reminder per channel
- Scheduled polling job to Reminder module: hands claimed reminders
- Reminder module to Email service: email reminder with signed link over HTTPS
- Reminder module to SMS service: SMS reminder with signed link over HTTPS
- Reminder module to PostgreSQL database: writes delivery attempt log
- Email service to Patient: email reminder
- SMS service to Patient: SMS reminder
- Patient to Patient response page: opens signed link over HTTPS
- Patient response page to Patient response module: confirm, cancel or reschedule
- Patient response module to PostgreSQL database: checks and marks single-use link
- Patient response module to Booking logic and records: in-process call to apply response
- Booking logic and records to PostgreSQL database: atomic conditional slot claim
- Clinic staff to Existing system sign-in: signs in
- Clinic staff to Booking logic and records: views appointment status and failed deliveries

### Deployment Architecture

![Deployment Architecture](diagrams/project-architecture.design/deployment-architecture.svg)

- Patient (person): Responds to reminders through signed single-use links
- Clinic staff (person): Uses existing system sign-in and sees failed deliveries
- Patient response web page (frontend): Lets patients confirm, cancel or reschedule appointments (React with TypeScript)
- Dental Clinic Management System (backend) [OPEN ISSUE]: Modular monolith with reminder and patient response modules (Python)
- Reminder polling job and workers (backend): Sends due reminders at least every 15 minutes (Python)
- PostgreSQL database (database) [OPEN ISSUE]: Stores booking, consent, contact and delivery-attempt records (Azure Database for PostgreSQL flexible server 18.7)
- Microsoft Entra authentication (security) [OPEN ISSUE]: Authenticates AKS workloads to PostgreSQL (Azure managed identity)
- Email service (external) [OPEN ISSUE]: Delivers email reminders (HTTPS API)
- SMS service (external) [OPEN ISSUE]: Delivers SMS reminders (HTTPS API)
- Patient to Patient response web page: opens signed link
- Patient response web page to Dental Clinic Management System: patient responses over HTTPS TLS 1.2+
- Clinic staff to Dental Clinic Management System: existing system sign-in
- Dental Clinic Management System to PostgreSQL database: atomic slot claims over PostgreSQL TLS
- Reminder polling job and workers to PostgreSQL database: reminders due and delivery attempts
- Reminder polling job and workers to Email service: email reminders over HTTPS
- Reminder polling job and workers to SMS service: SMS reminders over HTTPS
- Dental Clinic Management System to Microsoft Entra authentication: managed identity token
- Reminder polling job and workers to Microsoft Entra authentication: managed identity token

### Landing Zone

![Landing Zone](diagrams/project-architecture.design/landing-zone.svg)

- Management group Tenant Root Group
  - Subscription Subscription (not decided)
    - Resource group Workload (not decided): Azure Kubernetes Service (AKS) cluster [OPEN ISSUE], Azure Database for PostgreSQL flexible [OPEN ISSUE]
- Outside Azure: Email service (provider to be named), SMS service (provider to be named), Patient web browser, Microsoft Entra ID
- Connections
  - Patient web browser to Azure Kubernetes Service (AKS) cluster: HTTPS response page requests
  - Azure Kubernetes Service (AKS) cluster to Azure Database for PostgreSQL flexible: PostgreSQL queries over TLS
  - Azure Kubernetes Service (AKS) cluster to Email service (provider to be named): HTTPS email reminders
  - Azure Kubernetes Service (AKS) cluster to SMS service (provider to be named): HTTPS SMS reminders
  - Azure Kubernetes Service (AKS) cluster to Microsoft Entra ID: managed identity tokens (proposed)

### Data Flow

![Data Flow](diagrams/project-architecture.design/data-flow.svg)

- Patient (person): Receives reminders and confirms, cancels or reschedules
- Clinic staff (person): Sees appointment status and failed deliveries
- Patient response page (frontend): Offers confirm, cancel and reschedule with slot selection (React with TypeScript)
- Patient response service (backend): Checks signed single-use links and applies responses (Python)
- Scheduled polling job (backend) [OPEN ISSUE]: Finds due appointments at least every 15 minutes (Python)
- Reminder workers (backend): Claim one reminder per channel, send and retry up to 3 times (Python)
- DCMS booking logic and records (backend): Applies booking rules and atomic slot claims
- PostgreSQL database (database): Stores appointments, consent and contacts (6 years), delivery log, links (Azure Database for PostgreSQL flexible server 18.7)
- Email service (external) [OPEN ISSUE]: Delivers email reminders (HTTPS API)
- SMS service (external) [OPEN ISSUE]: Delivers SMS reminders (HTTPS API)
- Logs and metrics (monitoring): Alerts on missed polling and delivery failures above 5%
- Scheduled polling job to PostgreSQL database: reads due appointments, consent and contact details
- Scheduled polling job to Reminder workers: hands over claimed reminders
- Reminder workers to PostgreSQL database: writes reminder claim and delivery attempt log
- Reminder workers to Email service: date, time, clinic, signed link over TLS
- Reminder workers to SMS service: date, time, clinic, signed link over TLS
- Email service to Patient: email reminder with signed link
- SMS service to Patient: SMS reminder with signed link
- Patient to Patient response page: signed link and response over HTTPS
- Patient response page to Patient response service: confirm, cancel or reschedule choice
- Patient response service to PostgreSQL database: checks and marks response link used
- Patient response service to DCMS booking logic and records: status change or slot claim
- DCMS booking logic and records to PostgreSQL database: appointment status and slot updates
- Clinic staff to DCMS booking logic and records: views status and failed deliveries
- Reminder workers to Logs and metrics: send, skip and failure events by appointment id
- Patient response service to Logs and metrics: response events by appointment id

### AI Architecture

Not applicable: the specification describes no AI feature.

### Data Model

![Data Model](diagrams/project-architecture.design/data-model.svg)

- Patient (Existing DCMS): patient_id (PK)
- Clinic (Existing DCMS): clinic_id (PK)
- Time slot (Existing DCMS): time_slot_id (PK), clinic_id (FK), start_date_time
- Appointment (Existing DCMS): appointment_id (PK), patient_id (FK), clinic_id (FK), time_slot_id (FK), status, last_status_change_at
- Patient consent (Reminders): consent_id (PK), patient_id (FK), channel, consent_given, recorded_at, retention_end_date
- Patient contact details (Reminders): patient_id (PK, FK), email_address, mobile_number, last_updated_at
- Reminder (Reminders): reminder_id (PK), appointment_id (FK), channel, appointment_id_channel (unique)
- Delivery attempt log (Reminders): attempt_id (PK), reminder_id (FK), appointment_id (FK), channel, outcome, reason, attempt_count, attempted_at
- Response link (Reminders): link_id (PK), reminder_id (FK), appointment_id (FK), link_token (unique), used_at
- Relationships
  - Patient (one) to Appointment (zero or many): has
  - Clinic (one) to Appointment (zero or many): hosts
  - Clinic (one) to Time slot (zero or many): offers
  - Time slot (zero or one) to Appointment (zero or one): held by
  - Patient (one) to Patient consent (zero or many): gives
  - Patient (one) to Patient contact details (zero or one): has
  - Appointment (one) to Reminder (zero or many): reminded by
  - Reminder (one) to Delivery attempt log (zero or many): logged as
  - Appointment (one) to Delivery attempt log (zero or many): has
  - Reminder (one) to Response link (zero or one): carries
  - Appointment (one) to Response link (zero or many): answered via

### State Lifecycle

#### Appointment

![Appointment](diagrams/project-architecture.design/state-lifecycle-1.svg)

- Main path: booked to confirmed
- Other transitions
  - booked to cancelled: patient cancels [signed link valid, booking rules met] / release slot
  - booked to moved: patient reschedules [signed link valid, new slot claimed] / claim new slot and release original in one transaction
  - confirmed to cancelled: patient cancels [signed link valid, booking rules met] / release slot
  - confirmed to moved: patient reschedules [signed link valid, new slot claimed] / claim new slot and release original in one transaction
  - booked to booked: response link rejected [link unknown, used, expired or not tied to appointment] / change nothing
  - booked to booked: slot claim fails or booking rule broken / leave appointment unchanged
  - confirmed to confirmed: response link rejected [link unknown, used, expired or not tied to appointment] / change nothing
  - confirmed to confirmed: slot claim fails or booking rule broken / leave appointment unchanged
- Ends in: cancelled, moved

### Sequence Diagrams

#### UC-017: Patient is reminded of an upcoming appointment

![UC-017: Patient is reminded of an upcoming appointment](diagrams/project-architecture.design/sequence-diagrams-1.svg)

- Participants: Scheduled polling job (finds due appointments at least every 15 minutes); Azure Database for PostgreSQL (holds appointments, consent, contacts and attempt log); Reminder module (claims, sends and logs one reminder per channel); Email service (delivers email reminders); SMS service (delivers SMS reminders); Clinic staff (see skipped or failed reminders on appointments)
- Main path
  - Scheduled polling job to Azure Database for PostgreSQL: select appointments within the reminder lead time (note: OPEN ISSUE: the owner has not set the lead time; the job runs at least every 15 minutes.)
  - Azure Database for PostgreSQL to Scheduled polling job: due appointments
  - Scheduled polling job to Azure Database for PostgreSQL: read Patient consent and Patient contact details per channel
  - Azure Database for PostgreSQL to Scheduled polling job: consent and email address and mobile number per channel
  - Scheduled polling job to Reminder module: reminder for appointment on consented channels
  - Reminder module to Azure Database for PostgreSQL: claim one reminder per appointment per channel (note: The uniqueness constraint allows only one reminder per appointment per channel.)
  - Azure Database for PostgreSQL to Reminder module: claim granted
  - Reminder module to Email service: email reminder with date, time, clinic and signed response link (note: The message carries only the date, time, clinic and link, sent over TLS 1.2 or later.)
  - Email service to Reminder module: delivery result
  - Reminder module to SMS service: SMS reminder with date, time, clinic and signed response link (note: The message carries only the date, time, clinic and link, sent over TLS 1.2 or later.)
  - SMS service to Reminder module: delivery result
  - Reminder module to Azure Database for PostgreSQL: write delivery results to delivery attempt log
- Alternative: channel has no consent or no contact details
  - Scheduled polling job to Azure Database for PostgreSQL: record channel skipped against appointment
  - Clinic staff to Azure Database for PostgreSQL: view appointment with skipped reminder
  - Azure Database for PostgreSQL to Clinic staff: appointment showing skipped reminder
- Error: email or SMS delivery fails
  - Reminder module to Azure Database for PostgreSQL: write failed attempt to delivery attempt log
  - Reminder module to itself: retry delivery with increasing delay (note: At most 3 retries, each one logged.)
  - Reminder module to Azure Database for PostgreSQL: record delivery failed against appointment (note: Operators are alerted when failures exceed 5% of attempts in an hour.)
  - Clinic staff to Azure Database for PostgreSQL: view appointment with failed reminder
  - Azure Database for PostgreSQL to Clinic staff: appointment showing failed delivery

#### UC-018: Patient confirms an appointment

![UC-018: Patient confirms an appointment](diagrams/project-architecture.design/sequence-diagrams-2.svg)

- Participants: Patient (opens the reminder link and chooses a response); Response page (shows the appointment and offers confirm, cancel, reschedule); Patient response service (verifies the signed link and applies the response); Booking logic (applies status changes with existing booking rules); PostgreSQL (stores link records and appointment status); Clinic staff (see the resulting status on the appointment)
- Main path
  - Patient to Response page: open signed single-use link from email or SMS reminder
  - Response page to Patient response service: verify link for reminder and appointment (note: Link is single-use and expires no later than the appointment start.)
  - Patient response service to PostgreSQL: read response link record
  - PostgreSQL to Patient response service: link record: valid, unused, not expired
  - Patient response service to Response page: link valid, appointment date, time and clinic
  - Response page to Patient: appointment with confirm, cancel and reschedule options
  - Patient to Response page: choose confirm
  - Response page to Patient response service: confirm appointment via signed link
  - Patient response service to Booking logic: confirm appointment through existing interface (note: Same booking rules as staff changes apply.)
  - Booking logic to PostgreSQL: set status confirmed, last status change timestamp
  - PostgreSQL to Booking logic: status confirmed stored
  - Booking logic to Patient response service: appointment confirmed
  - Patient response service to PostgreSQL: mark response link used (note: OPEN ISSUE: the document does not say when the single-use link is consumed.)
  - PostgreSQL to Patient response service: link marked used
  - Patient response service to Response page: confirmed status
  - Response page to Patient: appointment shown as confirmed
  - Booking logic to Clinic staff: confirmed status shown where staff see appointments
- Alternative: patient cancels or reschedules instead
  - Patient to Response page: choose cancel or reschedule with new slot
  - Response page to Patient response service: cancel or reschedule via signed link
  - Patient response service to Booking logic: cancel or reschedule through existing interface
  - Booking logic to PostgreSQL: atomic conditional slot claim, release original slot (note: One transaction; on a failed claim or a broken rule the original appointment stays unchanged.)
  - PostgreSQL to Booking logic: slot claim result
  - Booking logic to Patient response service: cancelled, moved, or rejected unchanged
  - Patient response service to Response page: resulting appointment status
  - Response page to Patient: resulting appointment status shown
- Error: link invalid, used or expired
  - Patient response service to Response page: link rejected, no appointment changed
  - Response page to Patient: link rejected message

#### UC-019: Patient cancels an appointment

![UC-019: Patient cancels an appointment](diagrams/project-architecture.design/sequence-diagrams-3.svg)

- Participants: Patient (opens the reminder link and chooses cancel); Response page (shows confirm, cancel and reschedule choices); Patient response service (verifies the signed link and applies the response); Existing booking logic (applies booking rules and releases the slot); PostgreSQL (stores link records, slots and appointment status)
- Main path
  - Patient to Response page: open signed single-use link from reminder
  - Response page to Patient response service: signed link token (note: Link is tied to the reminder and appointment and expires no later than the appointment start.)
  - Patient response service to PostgreSQL: look up response link record
  - PostgreSQL to Patient response service: link record: valid, unused
  - Patient response service to Response page: appointment date, time, clinic and response options
  - Response page to Patient: response page with confirm, cancel, reschedule
  - Patient to Response page: choose cancel
  - Response page to Patient response service: cancel request with signed link token
  - Patient response service to Existing booking logic: cancel appointment via current booking interface (note: Same booking rules as staff changes apply.)
  - Existing booking logic to PostgreSQL: atomic conditional slot claim: release slot, set status cancelled (note: One transaction; on conflict only one change succeeds.)
  - PostgreSQL to Existing booking logic: slot released, status cancelled committed
  - Existing booking logic to Patient response service: appointment cancelled
  - Patient response service to PostgreSQL: mark link used (note: Link is single-use.)
  - PostgreSQL to Patient response service: link marked used
  - Patient response service to Response page: cancel confirmed
  - Response page to Patient: appointment cancelled confirmation
- Alternative: conflicting change to the same appointment
  - PostgreSQL to Existing booking logic: claim failed: conflicting change committed, transaction rolled back
  - Existing booking logic to Patient response service: cancel rejected, appointment unchanged
  - Patient response service to Response page: cancel rejected
  - Response page to Patient: cancel not applied, appointment unchanged
- Error: invalid, used or expired link
  - PostgreSQL to Patient response service: link record: invalid, used or expired
  - Patient response service to Response page: link rejected, no appointment changed
  - Response page to Patient: link not valid message

#### UC-020: Patient reschedules an appointment

![UC-020: Patient reschedules an appointment](diagrams/project-architecture.design/sequence-diagrams-4.svg)

- Participants: Patient (opens the reminder link and picks a new slot); Patient response page (shows reschedule slots and sends the choice); Patient response service (checks the signed link and handles the reschedule); Existing booking logic (lists slots and applies booking rules); PostgreSQL (holds link records and runs the slot claim); Clinic staff (see the resulting appointment status)
- Main path
  - Patient to Patient response page: open signed single-use reschedule link
  - Patient response page to Patient response service: verify signed link token (note: The link is tied to its reminder and appointment and expires no later than the appointment start.)
  - Patient response service to PostgreSQL: read response link record
  - PostgreSQL to Patient response service: link record: unused, not expired
  - Patient response service to Existing booking logic: get available reschedule slots for the appointment (note: Called through the existing interface, which is left unchanged.)
  - Existing booking logic to Patient response service: available slots
  - Patient response service to Patient response page: link valid, available slots (note: Slots are listed within 3 seconds for 95% of requests.)
  - Patient response page to Patient: reschedule slot list
  - Patient to Patient response page: choose new slot
  - Patient response page to Patient response service: reschedule request with link token and chosen slot
  - Patient response service to Existing booking logic: reschedule appointment to chosen slot (note: The same booking rules apply as for staff changes.)
  - Existing booking logic to PostgreSQL: atomic conditional slot claim: claim new slot, release original (note: Both slot changes happen in one transaction, so on conflict only one change succeeds.)
  - PostgreSQL to Existing booking logic: claim succeeded, appointment status moved
  - Existing booking logic to Patient response service: appointment moved to new slot
  - Patient response service to Patient response page: reschedule confirmed with new time
  - Patient response page to Patient: new appointment time shown
  - Existing booking logic to Clinic staff: moved status shown where staff see appointments
- Alternative: slot already taken or booking rule broken
  - PostgreSQL to Existing booking logic: claim failed, transaction rolled back
  - Existing booking logic to Patient response service: reschedule rejected, original appointment unchanged
  - Patient response service to Patient response page: reschedule rejected, original time kept
  - Patient response page to Patient: slot not available, appointment unchanged
- Error: invalid, used or expired link
  - PostgreSQL to Patient response service: link record invalid, used or expired
  - Patient response service to Patient response page: link rejected, no appointment change (note: Rejected before any appointment changes.)
  - Patient response page to Patient: link not valid message
