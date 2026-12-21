Draft: The section review did not complete within the review limit.

# Project Architecture

## Project Overview

This project enhances the existing Dental Clinic Management System with automated appointment reminders sent by email and SMS. Patients receive reminders of upcoming appointments and can confirm, cancel or reschedule them directly from a reminder. Clinic staff see the resulting appointment status and reminder delivery status in the existing booking records. All existing functionality is preserved and stays consistent with the signed requirements and architecture.

**Target users:** Patients who receive reminders and act on their appointments, and clinic staff who see appointment records and reminder delivery status.

**High-level capabilities**
- Automated appointment reminders: Sends email and SMS reminders of upcoming appointments to patients without staff action.
- Patient confirm, cancel and reschedule: Lets the patient confirm, cancel or reschedule an appointment from a reminder, with the result recorded in the existing booking records.
- Existing functionality preservation: Existing staff appointment functions keep behaving as before.

## Architecture Goals

- AG-001: Send each due appointment reminder automatically and on time, exactly once per consented channel, by email and SMS. Retry failed deliveries automatically with backoff and record those that still fail: Patients get reminders without staff action, with no duplicates and only on channels they consented to, and staff can see who was not reminded. Rests on the scheduled sweep (AD-011) and retry-then-record failure handling (AD-010). Serves NFR-033, NFR-034, NFR-035, NFR-036, NFR-045 and NFR-039.
- AG-002: Let patients confirm, cancel or reschedule an appointment from a reminder link, quickly and accessibly and without an account. Apply each response at most once, in full or not at all, and never double-book a time slot: Patients act straight from the reminder with nothing to sign in to, while signed single-use tokens (AD-008) and database-enforced slot exclusivity (AD-012) keep appointments correct. Serves NFR-040, NFR-041, NFR-032, NFR-047, NFR-046 and NFR-051.
- AG-003: Extend the existing Dental Clinic Management System as new modules of the monolith, and apply every booking rule through the existing staff booking service layer, so that all existing functionality and signed requirements keep working unchanged: The specification requires existing functionality to keep working and stay consistent with the signed requirements and architecture. The modular monolith (AD-001) and in-process reuse of the booking service (AD-007) meet this with the least change. Serves NFR-048 and NFR-050.
- AG-004: Protect patient contact, consent and appointment data. Encrypt it in transit and at rest, send reminders only with recorded consent, and limit staff access to signed-in accounts within their existing permissions: The reminders handle personal contact and health appointment data. Existing Django staff accounts (AD-006) and consent retained with the patient record (AD-009) keep that data controlled. Serves NFR-042, NFR-043, NFR-044 and NFR-036.
- AG-005: Run the reminder sweep and the patient action pages on the managed AWS platform so that they stay available and recover quickly after failure, and make them observable enough for operators to detect stalled sweeps and failing deliveries: Reminders and patient responses are time-bound, so outages and silent failures leave patients unreminded. Amazon ECS on Fargate (AD-005) with PostgreSQL on Amazon RDS (AD-004) supports this. Serves NFR-037, NFR-038, NFR-049 and NFR-039.
- AG-006: Give clinic staff the reminder delivery status and every patient confirmation, cancellation and reschedule in the existing appointment records they already use: Staff must see which patients were not reminded and how patients responded, without a new tool. Recording outcomes through the existing booking service (AD-007) and recording failures (AD-010) provides this. Serves NFR-042, NFR-045 and NFR-049.
- AG-007: Reduce missed appointments and encourage patient use of reminder actions, measured against the targets the owner agrees: Fewer missed appointments is the business purpose of the reminders, and the owner sets the targets. Serves NFR-052.

## Architecture Decisions Summary

| ID | Decision | Choice | Rationale | Alternatives rejected |
|----|----------|--------|-----------|-----------------------|
| AD-001 | Architecture style | Modular monolith extension | The specification requires all existing functionality to keep working and stay consistent with the signed requirements and architecture, and requires patient actions to update existing booking records. Extending the existing system as new modules meets this with the least change and risk. | Event-driven extension with a separate reminder service: Needs a message broker and a second deployable to operate; Microservices: Requires re-architecting the existing booking functionality |
| AD-002 | Frontend technology | Django server-rendered templates (with HTMX for partial updates) | The specification extends the existing Django monolith and must stay consistent with the signed architecture and keep existing functionality working. Server-rendered Django templates add the patient confirm, cancel and reschedule pages and the staff status views without a new client stack or API layer. | Vue 3: Needs a separate JavaScript build and API endpoints in Django; Angular 22: Heaviest option for a few patient action pages |
| AD-003 | Backend technology | Python with Django | Fits only if the existing system backend is Django, so the reminders extend it without a second stack. (the owner's choice) | Java with Spring Boot: Only fits if the existing system is already Java; C# with ASP.NET Core: Only fits if the existing system is already .NET |
| AD-004 | Database technology | PostgreSQL on Amazon RDS | The chosen database-enforced slot exclusivity, in-process booking updates through Django and the AWS hosting all fit a managed relational database. PostgreSQL gives the strongest database-level constraints for keeping slots exclusive, and it must stay consistent with the existing signed architecture. | MySQL on Amazon RDS: No exclusion constraints, so overlapping slots need unique keys or locking |
| AD-005 | Cloud platform and hosting | AWS with a managed container platform (Amazon ECS on Fargate) | A managed container platform runs the Django modular monolith and its scheduled reminder worker without server upkeep. It also keeps email and SMS delivery services close at hand, which the reminder channels need. | Platform-as-a-service (Heroku or Render web and worker dynos): Less control over networking and data location; On-premises or self-managed virtual servers: Patching, backups and uptime fall on the clinic |
| AD-006 | Identity and authentication | System-held accounts with Django's built-in authentication | The specification requires all existing Dental Clinic Management System functionality to keep working and to stay consistent with the signed architecture. Reusing the system's own Django-held staff accounts adds reminders without changing how staff sign in. This also fits the chosen Django modular monolith. | Amazon Cognito user pools with OpenID Connect: Existing staff accounts must be migrated or federated |
| AD-007 | Booking record update approach | Reuse the existing staff booking service layer in-process | FR-068 requires the same outcome staff actions produce, and FR-066 requires the status in the existing booking records. Calling the shared staff booking service in-process guarantees this with no new infrastructure, which fits the chosen modular monolith on Django and the constraint to preserve existing functionality. | Domain events with an in-app handler in the booking module: A queued handler leaves a delay before staff see the new status |
| AD-008 | Patient action verification | Signed single-use action tokens in reminder links | Patients act straight from email and SMS reminders, and FR-058 requires rejecting an invalid response without changing any appointment. Signed, appointment-bound, single-use tokens meet this using Django, which is already chosen, without adding a login step. | Patient login via existing Django accounts: A password step on a phone after an SMS lowers response rates; Link plus one-time code to the patient's contact: Sends extra SMS per action, which adds cost |
| AD-009 | Contact and consent data retention | Retain with the patient record, append-only consent history, deleted together | Tying contact and consent lifetime to the patient record adds no new moving parts and keeps existing functionality working (constraints/preserve-existing-functionality). Consent stays traceable per channel, which gates email and SMS reminders (data_entities/patient-consent, constraints/reminder-channels-email-sms). | Retain with the patient record, plus a minimal consent audit kept after deletion: Needs separate pseudonymised audit storage and its own retention rule; Scheduled purge after a clinic-set inactivity period: Adds a scheduled task that must be run and monitored |
| AD-010 | Reminder delivery failure handling | Automatic retry with backoff, then record failure | FR-056 and FR-057 require failures to be recorded so staff can see a patient was not reminded. Retrying transient failures first means staff see only real failures. It also needs no extra consent assumptions, and it fits the chosen Django modular monolith. | Fall back to the other channel, then record failure: Patient may get an unexpected extra message; Record failure only and flag for staff follow-up: Temporary provider errors leave patients unreminded |
| AD-011 | Reminder send timing | Scheduled periodic sweep (Celery Beat or cron task on ECS) | A periodic sweep sends the email and SMS reminders in FR-052 and FR-053 without staff action. It keeps the logic outside the existing booking code, as the constraints to preserve existing functionality and stay consistent with the signed architecture require. It also handles reschedules and cancellations by reading the current appointment data at send time. | Per-appointment scheduled jobs (delayed task queued at booking): Every reschedule or cancellation must find and revoke or re-queue its jobs |
| AD-012 | Time slot release consistency | Database-enforced slot exclusivity | Database-enforced exclusivity gives the strongest guarantee that a released slot is bookable once and a moved slot is taken, as FR-061 and FR-064 require, while staying inside the chosen modular monolith on Django without extra services. | Optimistic concurrency with a version field on time slots: Patients can see a conflict and must retry; Distributed lock service for slots: Adds a separate service to run and monitor |

## Non-Functional Requirements

- NFR-032: [INFERRED] System MUST respond within 2 seconds at the 95th percentile for patient confirm, cancel and reschedule pages opened from a reminder link, including applying the patient's response.
  Basis (inferred, to confirm): Derived from the settled stack of server-rendered Django pages with HTMX on ECS Fargate and PostgreSQL on RDS, which serves such single-record pages well within this limit.
- NFR-033: [INFERRED] System MUST run the scheduled reminder sweep at least every 15 minutes, so that each due reminder is sent within 15 minutes of its scheduled send time.
  Basis (inferred, to confirm): Derived from the settled scheduled periodic sweep, whose run interval bounds how late a due reminder can be sent.
- NFR-034: [UNCLEAR] System MUST send each email and SMS reminder before the appointment start time, at the lead time the clinic owner sets.
  Basis: The specification leaves the reminder lead time open, and the settled periodic sweep sends reminders at that lead time (AD-011).
- NFR-035: System MUST send exactly one reminder per appointment on each consented channel, ahead of the appointment, and never a duplicate, even when a sweep run is repeated or overlaps another.
  Basis: The specification assumes one reminder per channel over email and SMS, sent by the settled periodic sweep (AD-011).
- NFR-036: System MUST send reminders only on channels for which the patient's consent has been recorded, and skip every other channel and record the reason it was skipped.
  Basis: The specification makes recorded consent gate reminders, and AD-009 keeps consent traceable per channel.
- NFR-037: [INFERRED] System MUST keep patient action pages and the reminder sweep available 99.9% of each month, excluding announced maintenance.
  Basis (inferred, to confirm): Derived from the published availability of the settled managed services, Amazon ECS on Fargate and Amazon RDS Multi-AZ, which support a 99.9% monthly service.
- NFR-038: [INFERRED] System MUST restore service within 4 hours (RTO) after a failure and lose at most 5 minutes of appointment, consent and reminder data (RPO).
  Basis (inferred, to confirm): Derived from Amazon RDS point-in-time recovery on the settled database, which restores to within 5 minutes, and from restoring same-day clinic appointments within a working morning.
- NFR-039: [INFERRED] System MUST finish each reminder sweep run within its 15-minute interval for the clinic's full daily appointment volume, and grow capacity by adding Fargate tasks without code changes.
  Basis (inferred, to confirm): Derived from the settled periodic sweep on ECS Fargate, where a run that overruns its interval would delay the next run's reminders.
- NFR-040: [INFERRED] System MUST carry a signed, single-use action token in each reminder link that holds at least 128 bits of randomness, acts only on the appointment it was issued for, and becomes invalid after use or at the appointment start time, and reject an invalid token without changing any appointment.
  Basis (inferred, to confirm): Derived from the settled signed single-use action tokens and from OWASP ASVS requirements on token entropy and expiry.
- NFR-041: [INFERRED] System MUST limit patient action requests that carry invalid tokens to 10 per minute per client address, and reject the excess without changing any appointment.
  Basis (inferred, to confirm): Derived from the OWASP ASVS anti-automation requirements for unauthenticated endpoints, which the token-based patient action links are.
- NFR-042: [INFERRED] System MUST show clinic staff reminder delivery status and appointment changes only after they sign in with their existing system-held accounts, and only within their existing permissions.
  Basis (inferred, to confirm): Derived from the settled Django built-in authentication and the constraint that existing staff functions keep behaving as before.
- NFR-043: [INFERRED] System MUST use TLS 1.2 or later for all patient and staff pages, reminder links and calls to the email and SMS delivery services.
  Basis (inferred, to confirm): Derived from OWASP ASVS communication security requirements for patient data sent over public networks.
- NFR-044: [INFERRED] System MUST encrypt appointment, patient record, consent and reminder delivery data at rest with AWS KMS-managed keys, including backups and snapshots.
  Basis (inferred, to confirm): Derived from the settled PostgreSQL on Amazon RDS, which supports KMS storage encryption, and from OWASP ASVS data protection requirements for personal data.
- NFR-045: System MUST retry a failed reminder delivery automatically with backoff and, once retries are exhausted, record the failed delivery against the appointment for clinic staff to see.
  Basis: The settled failure handling is automatic retry with backoff, then recording the failure (AD-010).
- NFR-046: System MUST enforce in the database that no time slot is held by more than one appointment, and reject a cancel or reschedule that conflicts with this, keeping the original appointment and its slot unchanged.
  Basis: The settled approach to slot consistency is database-enforced slot exclusivity (AD-012).
- NFR-047: System MUST leave the appointment and its time slot unchanged when a patient response cannot be applied in full, and tell the patient the response was not applied.
  Basis: The settled in-process reuse of the staff booking service (AD-007) and database-enforced slot exclusivity (AD-012).
- NFR-048: System MUST keep all existing Dental Clinic Management System functionality working, so that each existing staff action produces the same appointment outcome as before and patient cancellations and reschedules apply the existing signed booking rules.
  Basis: The specification's constraints and the owner's note require existing functionality to be preserved, and AD-001 and AD-007 settle how.
- NFR-049: [INFERRED] System MUST log every sweep run and every delivery attempt with its appointment, channel and outcome, and alert operators when no sweep has completed for 30 minutes or when more than 10% of deliveries in an hour fail.
  Basis (inferred, to confirm): Derived from the settled scheduled sweep and retry-then-record failure handling, whose silent failure would leave patients unreminded.
- NFR-050: [INFERRED] System MUST keep reminder and patient response code in separate modules of the existing monolith, and apply every booking rule only through the existing staff booking service layer, with no booking rule duplicated.
  Basis (inferred, to confirm): Derived from the settled modular monolith extension and the reuse of the existing staff booking service layer in-process.
- NFR-051: [INFERRED] System MUST meet WCAG 2.2 AA on patient action pages and in reminder email content, including reflow at a width of 320 CSS pixels on mobile phones.
  Basis (inferred, to confirm): WCAG 2.2 AA, the accessibility standard for public-facing pages that patients open from reminders on their own devices.
- NFR-052: [UNCLEAR] System MUST meet the targets for reducing missed appointments and for patient use of reminder actions that the clinic owner sets against measured baselines.
  Basis: The specification leaves the baselines and targets undecided, and the owner skipped the question on non-functional requirements.

- Open issue: The specification gives no reminder lead time before an appointment for email or SMS; the clinic owner decides it.
- Open issue: The specification gives no baselines or targets for reducing missed appointments or for patient use of reminder actions; the clinic owner decides them.

## Data Requirements

- DR-024: System MUST hold, in the existing appointment booking records maintained by the existing booking service layer, each appointment's confirmation status and its latest patient response (confirmed, cancelled or rescheduled), where staff see them.
  Basis: Rests on the modular monolith (AD-001), PostgreSQL persistence (AD-004) and the in-process reuse of the staff booking service layer (AD-007) for FR-059, FR-061, FR-064 and FR-066.
- DR-025: System MUST hold one reminder record per channel (email, SMS) against each appointment, with the outcome and its time. The outcome is one of: sent, skipped with the reason, or failed after automatic retries. A uniqueness constraint on appointment and channel ensures the periodic sweep never sends a second reminder on the same channel for the same appointment.
  Basis: Rests on retry-then-record failure handling (AD-010), the periodic sweep (AD-011) and PostgreSQL persistence (AD-004) for FR-052 to FR-057.
- DR-026: System MUST use the patient record's email address and mobile number as the only reminder destinations, skip a channel's reminder when its contact detail is missing and record that reason, and leave all other patient record fields unchanged by the reminder feature.
  Basis: Rests on the contact and consent retention decision (AD-009) and PostgreSQL persistence (AD-004) for FR-052 to FR-055 and FR-070.
- DR-027: System MUST record patient consent per channel (email, SMS) as an append-only history, and send a reminder on a channel only when the patient's current consent for that channel is recorded, otherwise skip it and record the reason.
  Basis: Rests on the append-only consent history decision (AD-009) and PostgreSQL persistence (AD-004) for FR-052 to FR-055.
- DR-028: System MUST enforce in the database that a time slot is held by at most one active appointment. A cancel releases its slot. A reschedule takes the new slot and releases the original slot in one transaction. A reschedule to an already taken slot fails and leaves the original appointment unchanged.
  Basis: Rests on database-enforced slot exclusivity (AD-012), the in-process booking service handoff (AD-007) and PostgreSQL persistence (AD-004) for FR-061, FR-063, FR-064, FR-065 and FR-069.
- DR-029: System MUST record each signed action token in a reminder link as used in the same transaction that applies its response, so that a token applies at most once, and reject a reused or invalid token without changing any appointment.
  Basis: Rests on signed single-use action tokens (AD-008) and PostgreSQL persistence (AD-004) for FR-058 and FR-067.
- DR-030: System MUST apply patient responses and staff changes to the same appointment through the existing booking service layer, in a transaction that locks the appointment row so only one change applies. A losing patient response leaves the appointment unchanged and is reported to the patient as not applied.
  Basis: Rests on the in-process reuse of the staff booking service layer (AD-007) and PostgreSQL persistence (AD-004) for FR-066 to FR-069.
- DR-031: System MUST retain contact details and the append-only consent history with the patient record, and delete them together with that patient record.
  Basis: Rests on the contact and consent retention decision (AD-009) for FR-052, FR-053 and FR-070.
- DR-032: [INFERRED] System MUST retain reminder delivery records and confirmation status for as long as their appointment record is kept, and delete them together with it.
  Basis (inferred, to confirm): These records are held against the appointment in the existing booking records, whose existing retention the preserve-existing-functionality constraint keeps.
- DR-033: [INFERRED] System MUST back up appointment, slot, patient, consent and reminder data with point-in-time recovery, with data loss on restore of no more than 5 minutes and a restore that completes within 4 hours.
  Basis (inferred, to confirm): Derived from the settled PostgreSQL on Amazon RDS decision, whose automated backups support point-in-time restore to within about five minutes, sized for a single-clinic database.
- DR-034: System MUST make schema changes for reminders, consent and action tokens as additive Django migrations that run without altering existing appointment or patient rows, with all existing staff appointment functions passing unchanged after migration.
  Basis: Rests on the Django backend (AD-003), PostgreSQL persistence (AD-004) and the modular monolith extension (AD-001) for FR-068 and FR-070.

## AI Consideration

**Status:** Not applicable

**Rationale:** The specification describes no AI feature.

## Technology Stack

| Layer | Technology | Version | Justification (NFR/DR/AIR) | Alternative rejected |
|-------|------------|---------|----------------------------|----------------------|
| Frontend | Django server-rendered templates (with HTMX for partial updates) | Not stated | TR-035, NFR-032, NFR-051 | Vue 3: Needs a separate JavaScript build and API endpoints in Django |
| Backend | Python with Django | Not stated | TR-033, TR-034, TR-042, TR-044, TR-045, NFR-048, NFR-050 | Java with Spring Boot: Only fits if the existing system is already Java |
| Database | PostgreSQL on Amazon RDS | managed service, no version | TR-036, TR-043, NFR-044, NFR-046, NFR-038, DR-028, DR-033 | MySQL on Amazon RDS: No exclusion constraints, so overlapping slots need unique keys or locking |
| Infrastructure | AWS with Amazon ECS on Fargate | managed service, no version | TR-037, TR-038, TR-048, NFR-037, NFR-039, NFR-033, NFR-049 | Platform-as-a-service (Heroku or Render web and worker dynos): Less control over networking and data location |
| Shared tooling | Automated test suite and container image deployment pipeline to ECS, with structured logs and alarms on AWS | - | TR-049, TR-048, NFR-048, NFR-035, NFR-049, DR-034 | None considered |

### Technology Stack Validation
- Patient page response time and accessibility: Django server-rendered templates with HTMX partial updates serve the patient confirm, cancel and reschedule pages without a separate single-page application. This supports the 2-second 95th percentile response target and WCAG 2.2 AA with reflow at 320 CSS pixels (TR-035, NFR-032, NFR-051).
- Preserving existing functionality: Python with Django adds reminders and patient responses as new Django apps in the existing monolith. Every booking rule is applied in-process through the existing staff booking service layer. Schema changes are additive Django migrations (TR-033, TR-034, TR-042, TR-047, NFR-048, NFR-050, DR-034).
- Slot exclusivity and single application of responses: A PostgreSQL constraint on Amazon RDS allows at most one active appointment per slot. Each response runs in a transaction that locks the appointment row and marks its action token used. A conflict is rejected and leaves the appointment unchanged (TR-043, TR-042, TR-044, NFR-046, NFR-047, DR-028, DR-029, DR-030).
- Exactly-once consented reminders: The scheduled sweep on ECS on Fargate runs every 15 minutes. It checks recorded consent and the contact detail for each channel. It claims the appointment-and-channel reminder record under its uniqueness constraint in PostgreSQL before sending (TR-038, NFR-033, NFR-035, NFR-036, DR-025, DR-026, DR-027).
- Availability, recovery and capacity: Amazon ECS on Fargate runs at least two web tasks across availability zones and scales by adding tasks without code changes. PostgreSQL on Amazon RDS runs Multi-AZ with point-in-time recovery. Together these meet 99.9% monthly availability, a 4-hour RTO and a 5-minute RPO (TR-036, TR-037, NFR-037, NFR-038, NFR-039, DR-033).
- Encryption: All pages, reminder links and outbound email and SMS calls use TLS 1.2 or later. RDS storage, backups and snapshots are encrypted with AWS KMS-managed keys (TR-046, TR-036, NFR-043, NFR-044).
- Staff access: Staff sign in with their existing system-held accounts through Django's built-in authentication and see reminder status within their existing permissions (TR-045, NFR-042).
- Observability and delivery failures: Structured logs for every sweep run and delivery attempt are collected on AWS. Alarms fire when no sweep has completed for 30 minutes or when more than 10% of deliveries in an hour fail. Failed deliveries are retried with backoff and then recorded against the appointment (TR-048, TR-041, NFR-049, NFR-045).
- Data retention: Contact details, the consent history and reminder records live in PostgreSQL alongside the patient and appointment records and are deleted with them (TR-047, DR-031, DR-032).

- Open issue: The settled decisions name no specific test framework, CI/CD tool or log and alarm service for the shared tooling layer. The engineering lead decides them.
- Open issue: the specification gives no version for Django server-rendered templates (with HTMX for partial updates) (frontend); the platform owner decides it
- Open issue: the specification gives no version for Python with Django (backend); the platform owner decides it

## Technical Requirements

- TR-033: System MUST build reminder sending and patient response handling as new modules (Django apps) inside the existing Dental Clinic Management System monolith, deployed with it, with no separate service. Justified by NFR-050, NFR-048.
  Basis: Implements the modular monolith extension so that existing functionality and records stay unchanged (FR-068, FR-070).
- TR-034: System MUST implement reminder scheduling, delivery, action token handling and patient response handling in Python with Django, in the existing codebase. Justified by NFR-050.
  Basis: Implements the settled Python and Django backend for automatic email and SMS reminders and for patient confirm, cancel and reschedule (FR-052, FR-053, FR-059, FR-061, FR-064).
- TR-035: System MUST render the patient confirm, cancel and reschedule pages and the staff views of reminder status as Django server-rendered templates, with HTMX for partial updates such as slot selection, and no separate single-page application. Justified by NFR-032, NFR-051.
  Basis: Implements the settled frontend approach for the patient action pages and staff status views (FR-059, FR-063, FR-064, FR-066).
- TR-036: System MUST store appointment, slot, patient, consent, reminder record and action token data in the existing PostgreSQL database on Amazon RDS, deployed Multi-AZ, with storage and snapshots encrypted by AWS KMS-managed keys and automated backups with point-in-time recovery. Justified by NFR-044, DR-033, NFR-038, NFR-037.
  Basis: Implements the settled PostgreSQL on Amazon RDS persistence that meets the availability, recovery and encryption targets (FR-066).
- TR-037: System MUST run the web application and the reminder sweep worker as containers on Amazon ECS on Fargate, with at least two web tasks across availability zones, and scale capacity by adding tasks without code changes. Justified by NFR-037, NFR-039, NFR-038.
  Basis: Implements the settled ECS on Fargate hosting for the availability, recovery and scaling targets.
- TR-038: System MUST run a scheduled periodic sweep (Celery Beat or a cron task on ECS) every 15 minutes. The sweep finds appointments whose reminder is due at the owner-agreed lead time, held as a setting. For each channel it checks recorded consent and the contact detail, and skips with the reason recorded when either is missing. Before sending, it claims the appointment-and-channel reminder record under its uniqueness constraint, so that overlapping runs never send twice. Justified by NFR-033, NFR-034, NFR-035, NFR-036, NFR-039, DR-025, DR-027, DR-026.
  Basis: Implements the settled periodic sweep for timely, consent-gated reminders sent exactly once per channel (FR-052, FR-053, FR-054, FR-055).
- TR-039: System MUST send reminder emails through the email delivery service over TLS 1.2 or later, behind an email adapter in the reminder module that returns each delivery outcome so it is recorded against the appointment. Justified by NFR-043, NFR-045, DR-025.
  Basis: Implements the email reminder channel with each delivery outcome recorded (FR-052, FR-056).
- TR-040: System MUST send reminder text messages through the SMS delivery service over TLS 1.2 or later, behind an SMS adapter in the reminder module that returns each delivery outcome so it is recorded against the appointment. Justified by NFR-043, NFR-045, DR-025.
  Basis: Implements the SMS reminder channel with each delivery outcome recorded (FR-053, FR-057).
- TR-041: System MUST retry a failed email or SMS delivery automatically with backoff in the sweep worker. When retries are exhausted, it records the failure on the appointment's reminder record for that channel, where clinic staff see it. Justified by NFR-045, DR-025, NFR-049.
  Basis: Implements the settled retry-with-backoff-then-record failure handling (FR-056, FR-057).
- TR-042: System MUST apply patient confirm, cancel and reschedule responses in-process through the existing staff booking service layer, in a database transaction that locks the appointment row, applying the existing signed booking rules and recording the result in the existing appointment booking records. Justified by NFR-050, NFR-048, NFR-047, DR-030, DR-024.
  Basis: Implements the settled in-process reuse of the staff booking service layer, so that a patient response has the same outcome and booking rules as the staff action (FR-059, FR-061, FR-062, FR-064, FR-066, FR-067, FR-068, FR-069).
- TR-043: System MUST enforce time slot exclusivity with a PostgreSQL constraint allowing at most one active appointment per slot. A reschedule takes the new slot and releases the original in one transaction, and a constraint violation is reported to the patient as a request to choose another slot. Justified by NFR-046, DR-028.
  Basis: Implements the settled database-enforced slot exclusivity (FR-061, FR-064, FR-065).
- TR-044: System MUST carry signed single-use action tokens in reminder links. Each token is generated with at least 128 bits of cryptographic randomness, signed with Django's signing, and bound to one appointment. It expires at the appointment start and is marked used in the transaction that applies the response. Requests with invalid tokens are rate-limited to 10 per minute per client address, and patients need no account. Justified by NFR-040, DR-029, NFR-041.
  Basis: Implements the settled signed single-use action token verification (FR-058, FR-059, FR-060, FR-061, FR-063).
- TR-045: System MUST sign clinic staff in with their existing system-held accounts through Django's built-in authentication, and restrict staff views of reminder delivery status and patient responses to the existing permissions. Justified by NFR-042.
  Basis: Implements the settled identity decision for staff access to reminder status and patient responses (FR-056, FR-057, FR-066).
- TR-046: System MUST serve all patient and staff pages and reminder links over HTTPS with TLS 1.2 or later, use TLS 1.2 or later for outbound calls to the email and SMS delivery services, and encrypt database storage, backups and snapshots with AWS KMS-managed keys. Justified by NFR-043, NFR-044.
  Basis: Implements encryption in transit and at rest for patient contact, consent and appointment data.
- TR-047: System MUST add the new tables and columns for reminder records, consent history, confirmation status and action tokens through additive Django migrations that do not alter existing appointment or patient rows. Justified by DR-034, NFR-048, DR-031, DR-032.
  Basis: Implements additive schema change under the settled retention decision, leaving existing records unchanged (FR-070).
- TR-048: System MUST emit structured logs from the web and sweep containers for every sweep run and every delivery attempt, with appointment, channel and outcome. These logs are collected on the AWS platform, with alarms when no sweep has completed for 30 minutes or when more than 10% of deliveries in an hour fail. Justified by NFR-049, NFR-033.
  Basis: Implements the observability that detects stalled sweeps and failing deliveries (FR-056, FR-057).
- TR-049: System MUST pass an automated test suite on every change before it is deployed to ECS as a container image. The suite covers the existing staff appointment functions unchanged, reminder sending exactly once per consented channel under overlapping sweeps, token single use, slot exclusivity under concurrent responses, and the migrations. Justified by NFR-048, NFR-035, NFR-046, DR-034.
  Basis: Implements regression protection for existing functionality and the reminder and response guarantees (FR-068, FR-069, FR-070).

## Domain Entities

- Appointment: A booking in the existing Dental Clinic Management System. It is reminded by email or SMS, and the patient can confirm, cancel or reschedule it. Its status is kept in the existing booking records, and staff and patient actions update it through the same booking service layer. Attributes: appointment id (proposed), patient reference (proposed), time slot reference (proposed), status (booked, confirmed, cancelled, rescheduled) (proposed), reminder delivery outcome per channel, recording sent or failed after retries (proposed), signed single-use action token reference bound to the appointment (proposed). Relationships: belongs to one Patient record; takes one Time slot; cancelling it releases the slot, and rescheduling it moves the booking to another slot; its reminders are sent only on channels where the patient's Patient consent allows them.
- Patient consent: The patient's recorded consent for each reminder channel (email, SMS). It decides whether reminders are sent on that channel. The consent history is append-only and is kept with the patient record and deleted together with it. Attributes: patient reference (proposed), channel: email or SMS (proposed), consent given or withdrawn (proposed), recorded at timestamp (proposed). Relationships: belongs to one Patient record; a patient has a consent history entry for each channel; decides which channels are used for an Appointment's reminders.
- Time slot: A bookable time that an appointment takes and that a cancellation or reschedule releases. The database enforces that a slot is held by only one appointment at a time. Attributes: time slot id (proposed), start time (proposed), end time (proposed), availability: available or taken (proposed). Relationships: is taken by at most one Appointment at a time; is released when its Appointment is cancelled or moved to another slot.
- Patient record: The patient's data, including the email address and mobile number that reminders are sent to. Contact and consent data share the lifetime of the patient record. Attributes: patient id (proposed), email address, mobile number. Relationships: has many Appointments; has a Patient consent history for each channel; deleting the patient record deletes the consent history with it.

- Open issue: The specification gives no identifiers or key fields for Appointment, Patient consent, Time slot or Patient record. The ids, status values, timestamps and references listed here are proposed and must match the existing signed data model; the system owner confirms them.

## Deployment Topology

The extended Django modular monolith runs on AWS as containers on Amazon ECS on Fargate, as a web service and a scheduled reminder sweep worker, with PostgreSQL on Amazon RDS as the managed database (AD-005, AD-004, AD-011). Recovery after a failure is within 4 hours, with at most 5 minutes of appointment, consent and reminder data lost (NFR-038).

| Component | Where it runs | Scaling | Availability |
|-----------|---------------|---------|--------------|
| Django web application (staff pages and patient confirm, cancel and reschedule pages) | Amazon ECS on Fargate tasks on AWS (AD-005) | Horizontal scaling by adding Fargate tasks behind the ECS service (proposed) | 99.9% of each month, excluding announced maintenance (NFR-037) |
| Scheduled reminder sweep worker (Celery Beat or cron task) | Amazon ECS on Fargate scheduled task on AWS (AD-005, AD-011) | Runs at least every 15 minutes and finishes within its interval for the full daily volume; capacity grows by adding Fargate tasks without code changes (NFR-033, NFR-039) | 99.9% of each month, excluding announced maintenance (NFR-037) |
| PostgreSQL database | Amazon RDS for PostgreSQL on AWS (AD-004) | Vertical scaling of the RDS instance class (proposed) | Multi-AZ RDS deployment (proposed); RTO 4 hours, RPO 5 minutes (NFR-038) |

- Open issue: Web application scaling is proposed as horizontal scaling by adding Fargate tasks. The platform owner confirms it.
- Open issue: Database scaling is proposed as vertical scaling of the RDS instance class, and its availability as a Multi-AZ RDS deployment. The platform owner confirms both.

## Integration Architecture

| Integration | Direction | Protocol | Auth | Failure handling |
|-------------|-----------|----------|------|------------------|
| Email delivery service (to be named) | outbound | Provider delivery API over HTTPS with TLS 1.2 or later, called from the email adapter in the reminder module (TR-039, NFR-043) | Provider API credential held outside the codebase and supplied to the ECS on Fargate sweep task at runtime (proposed) | The sweep worker retries a failed delivery automatically with backoff. When retries are exhausted, the failure is recorded on the appointment's email reminder record for clinic staff to see (AD-010, NFR-045, TR-041). An alarm is raised when more than 10% of deliveries in an hour fail (NFR-049, TR-048). |
| SMS delivery service (to be named) | outbound | Provider delivery API over HTTPS with TLS 1.2 or later, called from the SMS adapter in the reminder module (TR-040, NFR-043) | Provider API credential held outside the codebase and supplied to the ECS on Fargate sweep task at runtime (proposed) | The sweep worker retries a failed delivery automatically with backoff. When retries are exhausted, the failure is recorded on the appointment's SMS reminder record for clinic staff to see (AD-010, NFR-045, TR-041). An alarm is raised when more than 10% of deliveries in an hour fail (NFR-049, TR-048). |
| Dental Clinic Management System appointment booking records | inbound | In-process Python call to the existing staff booking service layer, inside a database transaction that locks the appointment row (AD-007, TR-042) | Same process, so no network authentication applies. Patient requests are authorised by a signed, single-use, appointment-bound action token (AD-008, NFR-040, TR-044). Staff sign in with their existing Django-held accounts (AD-006, TR-045). | A response that cannot be applied in full leaves the appointment and its time slot unchanged, and the patient is told it was not applied (NFR-047). A slot exclusivity violation is reported to the patient as a request to choose another slot (NFR-046, TR-043). |
| Amazon RDS for PostgreSQL | outbound | PostgreSQL wire protocol from the Django application and the sweep worker (AD-004, TR-036) | Database user credentials supplied to the ECS on Fargate tasks from a secret store, never held in the codebase (proposed) | Multi-AZ deployment fails over to the standby. Automated backups with point-in-time recovery meet an RTO of 4 hours and an RPO of 5 minutes (TR-036, NFR-038). |

- Open issue: The specification does not name the email delivery service provider. The clinic owner names it.
- Open issue: The specification does not name the SMS delivery service provider. The clinic owner names it.
- Open issue: How the email and SMS delivery services authenticate the system is proposed as provider API credentials supplied to the ECS task at runtime. The technical lead confirms the mechanism once the providers are named.
- Open issue: How the application authenticates to Amazon RDS for PostgreSQL is proposed as database user credentials from a secret store. The technical lead confirms the mechanism.

## Security and Threat Model

Clinic staff sign in with their existing system-held accounts through Django's built-in authentication, unchanged by this feature (AD-006, NFR-042). Patients act on appointments without a login, through signed, single-use, appointment-bound action tokens carried in reminder links (AD-008, NFR-040). All patient and staff pages, reminder links and calls to the email and SMS delivery services use TLS 1.2 or later (NFR-043). Appointment, patient record, consent and reminder delivery data, including backups and snapshots, are encrypted at rest in PostgreSQL on Amazon RDS with AWS KMS-managed keys (NFR-044).

**Threats and mitigations**
- Forged or guessed reminder link tokens: Each reminder link carries a signed token with at least 128 bits of randomness that acts only on the appointment it was issued for. A token that fails verification is rejected without changing any appointment (AD-008, NFR-040).
- Replay of a used or expired reminder link: Tokens are single-use and become invalid after use or at the appointment start time. A replayed or expired token is rejected and the appointment and its time slot stay unchanged (NFR-040, NFR-047).
- Brute-force guessing of action tokens: Patient action requests that carry invalid tokens are limited to 10 per minute per client address. The excess is rejected without changing any appointment (NFR-041).
- Unauthorised access to reminder delivery status and appointment changes: Clinic staff see reminder delivery status and appointment changes only after signing in with their existing Django-held accounts, and only within their existing permissions (AD-006, NFR-042).
- Interception of reminder links or patient data in transit: Patient and staff pages, reminder links and calls to the email and SMS delivery services use TLS 1.2 or later (NFR-043).
- Disclosure of stored patient, consent and appointment data: Appointment, patient record, consent and reminder delivery data, including backups and snapshots, are encrypted at rest with AWS KMS-managed keys (NFR-044). Contact and consent data are retained with the patient record and deleted together with it (AD-009).
- Reminders sent to patients without consent: Reminders go out only on channels with recorded patient consent. Every other channel is skipped and the reason is recorded. Consent history is append-only, so each channel's consent stays traceable (NFR-036, AD-009).
- Tampering with booking records through patient actions that bypass booking rules: Patient cancellations and reschedules apply booking rules only through the existing staff booking service layer, in-process (AD-007, NFR-050). The database enforces that no time slot is held by more than one appointment, and a conflicting change is rejected with the original appointment kept (AD-012, NFR-046).
- Undetected abuse or failure of reminder delivery: Every sweep run and every delivery attempt is logged with appointment, channel and outcome. Operators are alerted when no sweep has completed for 30 minutes or when more than 10% of deliveries in an hour fail (NFR-049).

## Observability

The running system is watched through logs, metrics and alerts from the Django web and reminder sweep tasks on Amazon ECS on Fargate (AD-005). Operators are alerted when the reminder sweep stalls or when reminder deliveries fail beyond the NFR-049 thresholds.

**Signals**
- Log: reminder sweep run: Each sweep run's start, finish and outcome is logged from the Fargate sweep task to the operators' log store. This checks NFR-049 and the 15-minute cadence and finish-within-interval targets of NFR-033 and NFR-039.
- Log: reminder delivery attempt: Each email and SMS delivery attempt is logged with its appointment, channel and outcome. This includes retries and the final recorded failure, and checks NFR-049 and NFR-045.
- Log: skipped channel: Each channel skipped for lack of recorded consent is logged with the appointment, channel and reason. This checks NFR-036.
- Metric: reminders sent per appointment and channel: The count of reminders sent per appointment and channel goes to the operators' metrics store. Any count above 1 is flagged, which checks NFR-035.
- Metric: patient action page response time: The 95th percentile response time of the confirm, cancel and reschedule pages goes to the operators' metrics store. It is compared against the 2-second target of NFR-032.
- Metric: monthly availability: The monthly availability of the patient action pages and the reminder sweep, excluding announced maintenance, goes to the operators' metrics store. It is compared against the 99.9% target of NFR-037.
- Metric: rejected invalid-token requests: The count of patient action requests rejected for an invalid token or for exceeding 10 per minute per client address goes to the operators' metrics store. This checks NFR-040 and NFR-041.
- Alert: sweep stalled: Operators are alerted when no reminder sweep has completed for 30 minutes. This checks NFR-049 and NFR-033.
- Alert: delivery failure rate: Operators are alerted when more than 10% of reminder deliveries in an hour fail. This checks NFR-049 and NFR-045.

- Open issue: The settled decisions name no log store, metrics store or alerting service for the ECS on Fargate deployment, and no alert recipients. The operations owner decides them.

## Cost and Capacity

The load is the clinic's daily appointment volume. It drives the reminder sweep every 15 minutes (NFR-033) and the patient confirm, cancel and reschedule requests from reminder links. Running cost comes mainly from per-message email and SMS sending, the always-on Fargate tasks for the web app and sweep worker, and the Amazon RDS PostgreSQL instance with its backups.

**Cost and capacity drivers**
- SMS and email message volume: Each appointment gets exactly one reminder per consented channel (NFR-035, NFR-036). Retries with backoff happen only after a failed delivery (AD-010, NFR-045), so message count scales with appointments times consented channels. Patient actions add no extra SMS, because action links use signed tokens rather than one-time codes (AD-008). The specification gives no daily appointment volume or per-message price, so monthly message cost is an open issue.
- Reminder sweep compute: The sweep runs on Amazon ECS on Fargate at least every 15 minutes (AD-011, NFR-033). Each run must finish within its 15-minute interval for the full daily appointment volume. It scales by adding Fargate tasks without code changes (AD-005, NFR-039).
- Web application compute for patient action pages: Server-rendered Django pages run as Fargate tasks within the existing modular monolith (AD-001, AD-002, AD-005). They are sized to keep 99.9% monthly availability (NFR-037), which needs more than one task, and they scale by adding tasks (NFR-039). Invalid-token requests are limited to 10 per minute per client address (NFR-041), which caps load from abusive traffic.
- Database instance, storage and backups: PostgreSQL on Amazon RDS (AD-004) holds appointment, consent and reminder delivery data, encrypted with AWS KMS-managed keys including backups and snapshots (NFR-044). Backups are sized to meet an RPO of 5 minutes and an RTO of 4 hours (NFR-038). Consent and contact data live with the patient record and are deleted with it (AD-009), so storage grows with patients and delivery records.
- Logging and alerting: Every sweep run and delivery attempt is logged with appointment, channel and outcome (NFR-049). Log volume therefore scales with message volume. Alerts fire when no sweep completes for 30 minutes or more than 10% of deliveries in an hour fail.

- Open issue: The specification gives no daily appointment volume or peak patient action request rate for sizing Fargate tasks and the RDS instance; the clinic owner provides it.
- Open issue: The specification gives no monthly running cost budget or per-message prices for the email and SMS delivery services; the clinic owner decides the budget and the delivery provider pricing.
- Open issue: The specification gives no retention period for reminder delivery records and logs, which drives storage cost; the clinic owner decides it.

## Technical Constraints & Assumptions

This section did not pass its checks:
- S.technical-constraints.66601d3f:N1: The inputs show no NFR items in the approved plan (planned items: none) and no owner note giving targets, so the claimed source is not shown.
- S.technical-constraints.66601d3f:N2: The Frontend technology assumption lists HTMX as optional. The settled decision uses HTMX for partial updates, so the item leaves an undecided choice.

## Development Workflow

1. Make the code change in the existing Django modular monolith, adding or changing the reminder and patient-action modules and their server-rendered templates with HTMX partials, without changing existing booking behaviour outside the shared staff booking service layer (AD-001, AD-002, AD-003, AD-007).
2. Write any schema change, including slot exclusivity constraints, as Django migrations for PostgreSQL (AD-004, AD-012).
3. Run the existing automated test suite together with new tests for reminder sending, signed single-use action tokens and slot exclusivity, so existing functionality is shown to keep working (AD-008, AD-010, AD-012).
4. Build one container image holding the Django web application and the scheduled reminder sweep worker (AD-005, AD-011).
5. Apply the Django migrations to the PostgreSQL database on Amazon RDS before the new code serves traffic (AD-004).
6. Deploy the image to Amazon ECS on Fargate as the web service and the scheduled reminder sweep task (AD-005, AD-011).
7. Confirm the running system serves the existing booking pages and the new patient confirm, cancel and reschedule pages, and that the reminder sweep runs on its schedule (AD-002, AD-011).

- Open issue: The decisions do not settle the CI/CD service or the container registry that build and deploy the image; the engineering lead decides them.
- Open issue: The decisions do not settle whether a staging environment exists between the tests and the production deployment; the engineering lead decides it.
- Open issue: The decisions do not settle how and by whom Django migrations are run against Amazon RDS, or who approves a production release; the engineering lead decides them.

## Models

The diagrams are drawn after the architecture lock.
