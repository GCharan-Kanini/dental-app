# Project Architecture

## Project Overview

The system is a dental clinic management web application used by receptionists, dentists, patients and an administrator. Its core capability is booking appointments against dentist availability on one shared calendar, with patient records, treatment history and prescriptions, billing and payment tracking kept in the same application. Reminders, role-based access and a responsive desktop and mobile layout support daily clinic work.

**Target users:** Receptionists, dentists, patients and administrators.

**High-level capabilities**
- Patient registration: Registering a patient and keeping the patient's details in one record.
- Appointment booking and availability: Booking, changing and cancelling appointments against dentist open slots, and setting and viewing when each dentist can be booked.
- Appointment reminders: Reminding patients of upcoming appointments.
- Treatment history and prescriptions: Keeping treatment records and writing prescriptions for patients.
- Billing and payment tracking: Recording bills and tracking payments, included in the first release.
- Administrative dashboard: A summary of clinic activity for the administrator.
- Role-based access and responsive layout: Access limited by user role, with layouts for desktop and mobile.

## Architecture Goals

- AG-001: Provide one shared booking calendar in which a dentist slot can never be given out twice, enforced by the database and not only by the screens: Double booking is the main failure the clinic wants to end, and the database constraint keeps it correct under concurrent use; serves NFR-004 and NFR-005.
- AG-002: Provide a fast, always-on service for front-desk work, meeting the page-speed, availability and concurrent-user targets on a managed container platform: Front-desk staff depend on the system all day, so the owner's targets of 95% of pages under 2 seconds, 99.9% availability and 500 concurrent users must hold; serves NFR-001, NFR-002 and NFR-003.
- AG-003: Protect patient data: check every request against the user's role, hold sign-in in the system itself, and protect data in transit and at rest: Patient records are sensitive and each role may reach only what it needs; serves NFR-006 and NFR-009.
- AG-004: Make every screen work comfortably on a computer and on a phone and be accessible to all staff: Staff and patients use both device types, and accessibility is needed for all users; serves NFR-007 and NFR-008.
- AG-005: Ensure appointment reminders are never silently lost: each ends in a recorded state, and problems are shown to the receptionist: A lost reminder leads to missed appointments and empty slots, and the receptionist must see failures to act on them; serves NFR-010.
- AG-006: Keep clinical and financial records durable, recoverable after failure and retained as the retention rules require: Patient, treatment, prescription and billing records must survive failures and be kept for the required period; serves NFR-011 and NFR-014.
- AG-007: Build a simple, maintainable system: a modular monolith with one module per business area, tested on every change, and observable through logs, an audit trail and alerts: A small clinic team must be able to maintain and change the system, including during the parallel run with the paper diary; serves NFR-013 and NFR-012.

## Architecture Decisions Summary

| ID | Decision | Choice | Rationale | Alternatives rejected |
|----|----------|--------|-----------|-----------------------|
| AD-001 | Architecture style | Modular monolith | Fits one shared booking calendar, the 99.9% availability and 500 concurrent users target with a few instances behind a load balancer, and a small clinic team. Reminders can run as a background job inside the same codebase. (the owner's choice) | Microservices: Booking and billing consistency spans services, which makes preventing double booking harder; Serverless, event-driven functions: Cold starts can threaten the 2 s page target |
| AD-002 | Frontend technology | Django server-rendered templates with htmx | Matches the chosen Django modular monolith and the server-rendered print page. Responsive layout is achieved with CSS. A unique-constraint booking conflict can be shown straight from the server response. (the owner's choice) | React with Next.js: Second runtime and build pipeline besides Django; Vue 3: Separate build and deployment from Django |
| AD-003 | Backend technology | Python with Django | Django's apps map to modules in a modular monolith, and its permissions cover role limits. 500 concurrent users is within reach with normal scaling. (the owner's choice) | Java with Spring Boot: More boilerplate and heavier memory use; C# with ASP.NET Core: Needs .NET skills on the team |
| AD-004 | Database technology | PostgreSQL (self-managed or managed on Google Cloud, e.g. Cloud SQL) | Meets the no-double-booking target through the chosen unique constraint. Relational entities (patient, appointment, bill, payment) fit well. Handles 500 concurrent users and 99.9% availability with a managed high-availability instance. (the owner's choice) | MySQL (managed on Google Cloud, e.g. Cloud SQL): Fewer advanced Django-specific database features than PostgreSQL |
| AD-005 | Cloud platform and hosting | Managed container platform on Google Cloud Run | Suits the chosen modular monolith with Django: one deployable unit, managed scaling, and the 99.9% availability target with minimum instances and a managed database. Keeps operating effort low for a clinic. (the owner's choice) | Managed Kubernetes on Amazon EKS: Cluster upgrades are needed because each version has an end of support date, and 1.31 support ended 26 Nov 2026; Managed container platform on AWS Fargate (ECS): Platform versions are deprecated on a schedule and need updating |
| AD-006 | Identity and authentication | Accounts held by the system itself (Django built-in authentication) | Fits a small clinic with a handful of roles and Django already chosen. Role limits can be built on the same user records. Supports 500 concurrent users with shared sessions in the database. (the owner's choice) | Managed identity provider with OpenID Connect: Recurring cost and a third-party dependency; Organisation single sign-on over SAML: Patients are not covered by a staff directory |
| AD-007 | Prevention of double booking under concurrent use | Database unique constraint on dentist and slot | Meets FR-008 and the no-double-booking target directly. It stays correct with 500 concurrent users and several Cloud Run instances, and it keeps the single shared calendar consistent during the parallel run. (the owner's choice) | Transactional row locking in Django: Relies on every code path using the lock; a missed path can double-book; Optimistic versioning with retry: Retry logic adds code |
| AD-008 | Role permission enforcement | Django role-permission enforcement (application-layer) | Application-layer role-permission enforcement using Django's built-in auth and permission checks (decorators, per-view checks, and model-level permissions). (the owner's choice) | ABAC policy evaluation (rules engine): Adds architectural complexity and another component to maintain; Middleware + DB-driven permissions: Middleware can become a bottleneck or complex if many exceptions are needed |
| AD-009 | Reminder sending and retry | Database-backed outbox with a scheduled worker | Meets FR-012, FR-013 and FR-015 with the Reminder entity as the record. It adds no new infrastructure on Cloud Run and handles the load of 500 concurrent users. (the owner's choice) | Celery task queue with a broker: Needs a broker such as Redis and an always-on worker container; Managed task queue (Google Cloud Tasks): Ties the design to Google Cloud |
| AD-010 | Prescription printing hand-off | Browser print of a server-rendered prescription page | Cloud Run cannot reach a printer on the clinic network, so printing from the dentist's own device suits FR-022. FR-023 is met by saving first and asking the dentist to confirm the print, with a failed or unconfirmed print flagged and a reprint available. (the owner's choice) | Server-generated PDF downloaded and printed by the dentist: Extra PDF library and generation step to maintain; Print agent on the clinic network with a job queue: Extra software to install and maintain at the clinic |
| AD-011 | Move from paper diary to the app | Staff-entered migration through a Django import tool | Suits the side-by-side period: imports can be re-run as the diary changes, and the booking rules check every row against the single shared calendar. (the owner's choice) | Manual re-entry through the app's own screens: Slow for many patients and appointments; Phased migration: patients by import, appointments entered live: Needs discipline to enter every new booking in both places |

## Non-Functional Requirements

Waived by the owner: not neded

## Data Requirements

- DR-001: System MUST keep exactly one patient record per patient holding all their details and history, reject registration with incomplete input, and warn when a matching record already exists. Justified by AG-001.
  Basis: Rests on the persistence decision AD-004 (PostgreSQL) and the Django backend AD-003, serving FR-001 to FR-004.
- DR-002: System MUST store each appointment once, linking one patient, one dentist and one slot in the single shared booking calendar, with the states booked, changed and cancelled, and release the slot when the appointment is moved or cancelled. Justified by AG-002.
  Basis: Rests on persistence AD-004 and the double-booking decision AD-007, serving FR-005 to FR-008.
- DR-003: System MUST store each availability slot as a bookable time of one dentist, replace the dentist's bookable times when availability is saved, and flag to the dentist any change that affects an existing appointment. Justified by AG-003.
  Basis: Rests on persistence AD-004 and booking concurrency AD-007, serving FR-009 to FR-011.
- DR-004: System MUST store each reminder as a record of one appointment and one channel (SMS or email) in a database-backed outbox, end it as delivered, skipped or failed, keep failures and skips visible to the receptionist, and send no reminder for the original slot of a moved appointment. Justified by AG-004.
  Basis: Rests on the outbox decision AD-009 and persistence AD-004, serving FR-012 to FR-016.
- DR-005: System MUST record each treatment in one patient's history with the dentist and the date, show the history to the dentist, and reject an incomplete treatment entry without saving anything. Justified by AG-005.
  Basis: Rests on persistence AD-004, serving FR-017 to FR-019.
- DR-006: System MUST save each prescription in the patient's record, keep it saved when printing fails, reject an incomplete prescription, and print from a server-rendered prescription page. Justified by AG-005.
  Basis: Rests on the print decision AD-010 and persistence AD-004, serving FR-020 to FR-023.
- DR-007: System MUST create each bill for the treatments of one patient, carry its paid state so paid bills can be identified, and reject an invalid bill. Justified by AG-006.
  Basis: Rests on persistence AD-004 and the owner's answer that billing is in the first release, serving FR-024, FR-026 and FR-027.
- DR-008: System MUST record each payment as an amount against one bill, reject an invalid payment, and use the recorded payments to decide whether the bill is marked paid. Justified by AG-006.
  Basis: Rests on persistence AD-004 and the owner's answer that payment tracking is in the first release, serving FR-025, FR-026 and FR-028.
- DR-009: System MUST enforce a database unique constraint on dentist and slot so two concurrent bookings can never take the same slot, leave stored data unchanged when a write is refused or rejected, and run related writes such as moving an appointment in one transaction. Justified by AG-002, NFR-001.
  Basis: Rests on decision AD-007 and the no-double-booking quality target, serving FR-008, FR-006 and FR-033.
- DR-010: [UNCLEAR] System MUST keep patient, treatment, prescription, billing and reminder records for a retention period that the owner must confirm, including any legal minimum for clinical and financial records. Justified by AG-001.
  Basis: No input states a retention period; it rests on persistence AD-004 and serves FR-002, FR-018, FR-020 and FR-024.
- DR-011: [INFERRED] System MUST back up the database automatically with point-in-time recovery, a recovery point of at most 5 minutes and a restore within 1 hour, and test a restore at least once before cutover. Justified by NFR-002.
  Basis (inferred, to confirm): Derived from the owner's 99.9% availability answer (about 43 minutes of downtime a month) and the managed PostgreSQL on Google Cloud decision.
- DR-012: System MUST apply schema changes through versioned Django migrations that run at deploy time without losing data, and load existing paper-diary data with a staff-entered Django import tool during the parallel-running weeks before the set cutover date, under the same uniqueness and validation rules as normal entry. Justified by AG-007.
  Basis: Rests on the migration decision AD-011, the Django backend AD-003 and the parallel-running constraint, serving FR-001, FR-005 and FR-008.

- Open issue: The specification gives no retention period for patient, treatment, prescription, billing and reminder records, nor any legal minimum; the owner decides it (DR-010).

## AI Consideration

**Status:** Not applicable

**Rationale:** The specification describes no AI feature.

## Technology Stack

| Layer | Technology | Version | Justification (NFR/DR/AIR) | Alternative rejected |
|-------|------------|---------|----------------------------|----------------------|
| Frontend | Django server-rendered templates with htmx | Not stated | NFR-001, NFR-007, NFR-008, TR-003 | React with Next.js; Vue 3: React with Next.js adds a second runtime and build pipeline besides Django; Vue 3 needs a separate build and deployment from Django. |
| Backend | Python with Django | Not stated | NFR-013, NFR-006, TR-002, TR-007, TR-008 | Java with Spring Boot; C# with ASP.NET Core: Spring Boot brings more boilerplate and heavier memory use; ASP.NET Core needs .NET skills on the team. |
| Database | PostgreSQL (self-managed or managed on Google Cloud, e.g. Cloud SQL) | Not stated | NFR-004, NFR-011, DR-009, TR-004, TR-005, TR-014 | MySQL (managed on Google Cloud, e.g. Cloud SQL): Fewer advanced Django-specific database features than PostgreSQL. |
| Infrastructure | Google Cloud Run (managed container platform) | managed service, no version | NFR-001, NFR-002, NFR-003, TR-006 | Managed Kubernetes on Amazon EKS; AWS Fargate (ECS): EKS needs cluster upgrades because each version has an end-of-support date; Fargate platform versions are deprecated on a schedule and need updating. |

### Technology Stack Validation
- Page speed and concurrent users: Django server-rendered pages with htmx, running on Cloud Run with managed scaling, serve 95% of pages in under 2 seconds for 500 users at once, as NFR-001 and NFR-003 require.
- Availability: Cloud Run with minimum instances and a managed PostgreSQL high-availability instance meets the 99.9% availability target of NFR-002.
- No double booking: A PostgreSQL unique constraint on dentist and slot, driven by Django, keeps each slot to one appointment across all instances, serving NFR-004, DR-009 and DR-002.
- Access control and data protection: Django built-in authentication and application-layer role permissions on every request, served over TLS 1.2 or higher, meet NFR-006 and NFR-009.
- Responsive and accessible interface: Server-rendered templates with a CSS responsive layout serve screens from 320 CSS pixels up and target WCAG 2.2 AA, meeting NFR-007 and NFR-008.
- Durability and recovery: PostgreSQL with automated backups and point-in-time recovery meets the recovery targets of NFR-011 and DR-011 and the record durability of DR-005 to DR-008.
- Maintainability: One Django codebase with one app per business area, versioned migrations and tests on every change meet NFR-013 and DR-012.

- Open issue: the specification gives no version for Django server-rendered templates with htmx (frontend); the platform owner decides it
- Open issue: the specification gives no version for Python with Django (backend); the platform owner decides it
- Open issue: the specification gives no version for PostgreSQL (self-managed or managed on Google Cloud, e.g. Cloud SQL) (database); the platform owner decides it

## Technical Requirements

- TR-001: System MUST run as one deployable modular monolith with one module per business area (patients, appointments and availability, reminders, treatments and prescriptions, billing, dashboard, access), where modules do not read each other's tables. Justified by NFR-013, AG-007.
  Basis: Implements the settled modular monolith architecture style (AD-001).
- TR-002: System MUST implement the backend in Python with Django, holding the business rules, validation and rejection of invalid input for patients, appointments, treatments, prescriptions, bills and payments. Justified by NFR-013, DR-001, DR-005, DR-007, DR-008.
  Basis: Implements the settled backend technology and architecture style (AD-003, AD-001).
- TR-003: System MUST build the user interface from Django server-rendered templates with htmx, in a responsive layout that works on computer and phone screens and meets WCAG 2.2 AA. Justified by NFR-007, NFR-008, NFR-001, AG-004.
  Basis: Implements the settled frontend technology (AD-002) and the responsive and accessibility targets.
- TR-004: System MUST store all core data (patient records, appointments, availability slots, treatments, prescriptions, bills, payments, reminders) in PostgreSQL, self-managed or managed on Google Cloud such as Cloud SQL, using transactions for related writes. Justified by DR-009, DR-001, DR-002, DR-003, DR-005, DR-006, DR-007, DR-008, DR-004.
  Basis: Implements the settled database technology (AD-004) for the data requirements.
- TR-005: System MUST prevent double booking with a database unique constraint on dentist and slot, rejecting any booking or move that violates it and leaving stored data unchanged. Justified by NFR-004, DR-009, DR-002, AG-001.
  Basis: Implements the settled double-booking prevention decision (AD-007) and the no-double-booking target.
- TR-006: System MUST run as containers on the managed Google Cloud Run platform, so that the 500 concurrent users, 95% of pages under 2 seconds and 99.9% availability targets are met by platform scaling and managed operation. Justified by NFR-002, NFR-003, NFR-001, AG-002.
  Basis: Implements the settled hosting decision (AD-005) for the owner's performance and availability targets.
- TR-007: System MUST authenticate users with accounts held by the system itself using Django built-in authentication, with hashed passwords and expiring sessions, served only over TLS 1.2 or higher. Justified by NFR-009, NFR-006, AG-003.
  Basis: Implements the settled identity decision (AD-006) and the security target NFR-009.
- TR-008: System MUST enforce role access in the application layer with Django role permissions on every request for the Receptionist, Dentist, Administrator and Patient roles, reporting a refused attempt to the user and changing no data. Justified by NFR-006, AG-003.
  Basis: Implements the settled role permission enforcement decision (AD-008).
- TR-009: System MUST write reminders to a database-backed outbox and send them from a scheduled worker that retries, records each as delivered, skipped or failed, and loses none when the worker restarts. Justified by NFR-010, DR-004, AG-005.
  Basis: Implements the settled reminder outbox decision (AD-009).
- TR-010: System MUST send reminders from the worker through an SMS gateway and an email service, each behind a replaceable adapter, with the providers to be chosen by the owner. Justified by NFR-010, DR-004.
  Basis: Reflects the owner's SMS and email channel choice with providers not yet chosen.
- TR-011: System MUST print a prescription from the browser using a server-rendered prescription page, keep the prescription saved, and tell the dentist when printing fails. Justified by DR-006.
  Basis: Implements the settled prescription printing decision (AD-010).
- TR-012: System MUST apply database schema changes through versioned Django migrations that run at deploy time without losing data. Justified by DR-012, NFR-013.
  Basis: Implements the schema change approach of DR-012 on the Django backend.
- TR-013: System MUST load paper-diary data through a staff-run Django import tool during the parallel-running weeks before the set cutover date, applying the same validation and uniqueness rules as normal entry. Justified by DR-012, NFR-004, AG-001.
  Basis: Implements the settled staff-entered migration decision (AD-011).
- TR-014: System MUST back up the PostgreSQL database automatically with point-in-time recovery and test a restore before cutover, to meet the planned backup and recovery targets. Justified by NFR-011, DR-011, AG-006.
  Basis: Implements the durability and recovery targets on the chosen database and hosting.
- TR-015: System MUST write structured logs and an audit trail of changes to patient, appointment, treatment and billing data, and raise a Google Cloud monitoring alert when the error rate exceeds 2% over 5 minutes. Justified by NFR-012, AG-007.
  Basis: Implements the observability target NFR-012 on Google Cloud.
- TR-016: System MUST run automated tests on every change and require them to pass before a container image is deployed to Cloud Run. Justified by NFR-013, AG-007.
  Basis: Implements the testing and deployment gate of NFR-013.
- TR-017: System MUST provide the administrative dashboard as a Django page for the Administrator role only, reading clinic activity and the double-booked slot count from PostgreSQL and showing an unavailable notice instead of a wrong figure. Justified by NFR-005, NFR-006.
  Basis: Implements the first-release administrative dashboard with role-limited access.

- Open issue: The SMS gateway and email service providers are not chosen; the owner must choose them.
- Open issue: NFR-011 and DR-011 state different recovery point and recovery time targets for the database backup; the owner must confirm which applies.

## Domain Entities

- Patient record: A patient's details and history kept in one record. Attributes: patient id (primary key), full name, date of birth, contact phone, contact email, registration date. Relationships: has many Appointments; has many Treatments; has many Prescriptions; has many Reminders through its Appointments.
- Dentist availability slot: A bookable time of a dentist. Attributes: slot id (primary key), dentist id, start time, end time. Relationships: belongs to one dentist; has at most one Appointment; a unique constraint on dentist and slot prevents double booking (AD-007).
- Appointment: A booked slot in the shared booking calendar. Attributes: appointment id (primary key), patient id, dentist id, slot reference (unique with dentist), status. Relationships: belongs to one Patient record; occupies one Dentist availability slot; has many Reminders; may lead to Treatments.
- Treatment: A treatment recorded in a patient's record. Attributes: treatment id (primary key), patient id, dentist id, description, date performed. Relationships: belongs to one Patient record; has one Bill; may have Prescriptions.
- Prescription: Written in a patient's record and printed. Attributes: prescription id (primary key), patient id, prescribing dentist id, content, written date, print status (confirmed, failed or unconfirmed). Relationships: belongs to one Patient record; may relate to one Treatment.
- Bill: Created for a treatment and marked as paid. Attributes: bill id (primary key), treatment id, amount due, status (open or paid), created date. Relationships: belongs to one Treatment; has many Payments.
- Payment: An amount recorded against a bill. Attributes: payment id (primary key), bill id, amount, payment date. Relationships: belongs to one Bill.
- Reminder: A record of an appointment reminder marked delivered, skipped or failed; it is also the outbox record for the scheduled worker (AD-009). Attributes: reminder id (primary key), appointment id, scheduled send time, status (delivered, skipped or failed), attempt count. Relationships: belongs to one Appointment.

- Open issue: The specification gives no key attributes or relationships for the entities; those listed are proposed from what each entity represents, and the data owner confirms them.

## Deployment Topology

The system is a single Django modular monolith deployed as a container on Google Cloud Run, with PostgreSQL on Google Cloud (e.g. Cloud SQL) as its database. Reminders run as a scheduled worker inside the same codebase, and the browser on the user's device renders pages and prints prescriptions.

| Component | Where it runs | Scaling | Availability |
|-----------|---------------|---------|--------------|
| Django web application (modular monolith, including the import tool) | Google Cloud Run container service (AD-005) | Several instances behind the platform load balancer, scaled to support 500 users at once while keeping 95% of pages under 2 seconds (NFR-003, NFR-001); the instance count limits are (proposed) minimum instances above zero | 99.9% of the time (NFR-002) |
| Reminder scheduled worker (database-backed outbox processor, same codebase) | Google Cloud Run, as a scheduled job of the same container image (AD-009, AD-005) | One run at a time per schedule, restart-safe so no reminder is lost (NFR-010) (proposed) | Reminder state survives a worker restart (NFR-010); the 99.9% target (NFR-002) applies to the platform it runs on (proposed) |
| PostgreSQL database | Managed PostgreSQL on Google Cloud, e.g. Cloud SQL (AD-004) | Vertical sizing with a managed instance, sized for 500 users at once (NFR-003) (proposed) | 99.9% of the time (NFR-002) using a managed high-availability instance, with automatic backups and point-in-time recovery: at most 15 minutes of data lost and service restored within 4 hours (NFR-011) |
| Web browser (htmx pages and printed prescription page) | The user's own computer or phone (AD-002, AD-010) | Per device | Not applicable: runs on the user's device |

- Open issue: No planned item gives the Cloud Run minimum or maximum instance counts, or the database instance size; the proposed values for scaling the web application and the database must be confirmed by the owner or the infrastructure lead.
- Open issue: The reminder worker's schedule frequency and its own availability target are not given; they are proposed from the hosting decision and must be confirmed by the owner.

## Integration Architecture

| Integration | Direction | Protocol | Auth | Failure handling |
|-------------|-----------|----------|------|------------------|
| SMS gateway (provider to be named) | Outbound | Provider API over HTTPS with TLS 1.2 or higher, called by the reminder worker through a replaceable adapter (provider API style not stated) | Not stated; depends on the provider the owner chooses | The worker reads reminders from the database outbox and retries failed sends. Each reminder ends as delivered, skipped or failed, and skipped or failed reminders are shown to the receptionist. No reminder is lost on a worker restart (NFR-010, TR-009). Retry count and backoff interval (proposed): 3 retries with exponential backoff, to be confirmed by the owner. |
| Email service (provider to be named) | Outbound | Provider API or SMTP over TLS 1.2 or higher, called by the reminder worker through a replaceable adapter (exact protocol not stated) | Not stated; depends on the provider the owner chooses | Same outbox flow as the SMS gateway: retries, a recorded delivered, skipped or failed state, receptionist visibility of skipped or failed reminders, and no loss on worker restart (NFR-010, TR-009). Retry count and backoff (proposed): 3 retries with exponential backoff, to be confirmed by the owner. |
| Printer (the dentist's own device, via browser print) | Outbound | Browser print of a server-rendered prescription page over HTTPS (TLS 1.2 or higher) | The dentist's signed-in Django session with the Dentist role permission | The prescription is saved before printing. The dentist is asked to confirm the print; a failed or unconfirmed print is flagged and a reprint is available (AD-010, TR-011). |
| PostgreSQL database (self-managed or managed on Google Cloud, such as Cloud SQL) | Outbound from the application; the application reads and writes | PostgreSQL wire protocol with TLS 1.2 or higher (proposed, per OWASP ASVS level 2 in NFR-009) | Database credentials held by the application as deployment secrets (proposed); the Cloud Run to Cloud SQL connection follows the Google Cloud platform identity if Cloud SQL is used | Related writes use transactions. A write that violates the unique constraint is rejected and leaves data unchanged (TR-005). The database is backed up automatically with point-in-time recovery: at most 15 minutes of data lost and restore within 4 hours (NFR-011). The dashboard shows an unavailable notice instead of a wrong figure (TR-017). |

- Open issue: The SMS gateway and email service providers are not chosen; the owner must name them, and their protocol and authentication are then fixed.
- Open issue: Retry count (3) and exponential backoff for reminder sends are proposed here; the owner confirms them.
- Open issue: Database connection details (TLS 1.2 or higher, credentials held as deployment secrets) are proposed from OWASP ASVS level 2; the owner confirms them, and also whether the database is self-managed or Cloud SQL.

## Security and Threat Model

Staff (receptionists, dentists, administrators) and patients prove who they are with accounts held by the system itself, using Django built-in authentication with sessions shared in the database (AD-006); sign-in sessions expire and passwords are stored hashed. All traffic uses TLS 1.2 or higher, patient data is encrypted at rest in the PostgreSQL database, and the controls follow OWASP ASVS level 2 (NFR-009).

**Threats and mitigations**
- Unauthorised access to another role's functions or data: Django application-layer role-permission checks (decorators, per-view checks and model permissions, AD-008) run on every request; a refused attempt is reported to the user and leaves the data unchanged (NFR-006).
- Stolen or guessed credentials: Passwords are stored hashed by Django built-in authentication, and sign-in sessions expire (AD-006, NFR-009).
- Interception of data in transit: All traffic, including calls to the SMS and email channels, uses TLS 1.2 or higher (NFR-009).
- Exposure of patient data at rest or in backups: Patient data is encrypted at rest in the database (NFR-009), and backups with point-in-time recovery are managed with the database (NFR-011).
- Double booking through concurrent requests: A database unique constraint on dentist and slot rejects a conflicting booking, even across several Cloud Run instances (AD-007, NFR-004).
- Unauthorised or untraceable changes to patient, appointment, treatment and billing records: An audit trail records who changed that data, and structured logs with an alert when the error rate exceeds 2% over 5 minutes support detection (NFR-012).
- Patient data exposed in reminders to SMS and email providers: Reminders are sent from a database-backed outbox that records each one as delivered, skipped or failed, with failures shown to the receptionist (AD-009, NFR-010). Which data a message carries is an open issue.
- Prescription lost or printed on an unintended device: The prescription is saved first and printed from the dentist's own browser; an unconfirmed or failed print is flagged and a reprint is available (AD-010), and prescriptions are reachable only by permitted roles (NFR-006).
- Bad or duplicate data entering through the paper-diary import: The staff-run Django import tool checks every row against the single shared calendar and the booking rules, and is available only to permitted roles (AD-011, AD-008).

- Open issue: Which patient data may appear in SMS and email reminder text is not stated; the practice owner decides it.
- Open issue: The encryption-at-rest mechanism and key management for the database are not specified; the practice owner confirms the proposal of provider-managed encryption on Cloud SQL following OWASP ASVS level 2.
- Open issue: The session lifetime is not stated; the practice owner confirms a value proposed from OWASP ASVS level 2.

## Observability

The Django modular monolith runs on Google Cloud Run (AD-005) and is watched through structured logs, metrics and alerts sent to the Google Cloud platform's logging and monitoring. Each signal below checks one NFR.

**Signals**
- Metric: page response time (95th percentile): Request latency per page goes to Cloud Run metrics in Google Cloud monitoring; checks NFR-001 (95% of pages under 2 seconds).
- Metric: service uptime: An uptime check on the application address goes to Google Cloud monitoring; checks NFR-002 (99.9% availability).
- Metric: concurrent requests and instance count: Concurrent requests and running instances per Cloud Run service go to Google Cloud monitoring; checks NFR-003 (500 users at once).
- Metric: rejected booking conflicts: A count of booking attempts rejected by the dentist-and-slot unique constraint goes to Google Cloud monitoring; checks NFR-004 (no slot given out twice).
- Metric: monthly double-booked slots: The monthly count of double-booked slots goes to the administrative dashboard; checks NFR-005 against the paper-diary baseline.
- Log: refused access attempts: Each refused role-permission check is written as a structured log entry to Google Cloud logging; checks NFR-006.
- Metric: reminder outcomes: A count of reminders in each recorded state (delivered, skipped, failed) and the age of the oldest unsent reminder go to Google Cloud monitoring; checks NFR-010.
- Metric: database backup status: Backup success and point-in-time recovery status of the database go to Google Cloud monitoring; checks NFR-011 (15 minutes recovery point, 4 hours recovery time).
- Log: structured application log: Structured log entries from every request go to Google Cloud logging; checks NFR-012.
- Log: audit trail: Who changed patient, appointment, treatment and billing data is recorded as audit entries in Google Cloud logging; checks NFR-012.
- Alert: error rate: An alert notifies the clinic's operations contact when the error rate exceeds 2% over 5 minutes; checks NFR-012.

- Open issue: The specification does not say who receives the alerts; the clinic owner decides the operations contact.
- Open issue: The target for the monthly double-booked slot count (NFR-005) is not yet confirmed; the clinic owner decides it.

## Cost and Capacity

The design expects up to 500 users at once (NFR-003) with 95% of pages loading in under 2 seconds (NFR-001) and 99.9% availability (NFR-002). Running cost is driven mainly by the Cloud Run instances kept warm for availability, the managed PostgreSQL instance with high availability and backups, and the outbound reminder messages.

**Cost and capacity drivers**
- Application compute on Cloud Run: One Django modular monolith deployable (AD-001, AD-005) runs as a few instances behind the managed load balancing, scaled to hold 500 concurrent users within the 2 s page target (NFR-003, NFR-001). Minimum instances are kept running for 99.9% availability (NFR-002); the instance count and the monthly cost are not given by any input.
- Database capacity: A single PostgreSQL instance with managed high availability (AD-004) serves all instances, sized for 500 concurrent users (NFR-003) and the 99.9% availability target (NFR-002). The unique constraint on dentist and slot (AD-007) adds no extra infrastructure. Instance size and storage volume are not given.
- Backups and recovery storage: Automatic backups with point-in-time recovery sized to lose at most 15 minutes of data and restore service within 4 hours (NFR-011). Backup storage grows with patient, treatment, prescription and billing records, whose retention period is not stated (NFR-014).
- Reminder background work: Reminders are sent by a scheduled worker reading a database outbox (AD-009), so no broker or always-on worker container is added. The channel (SMS or email) was accepted by the owner, so per-message gateway charges scale with the number of reminders; the monthly volume is not given.
- Parallel run and data import: The paper diary and the app run side by side for a fixed number of weeks (the number is not stated), so the app carries the full shared calendar during that time. Staff-entered imports through the Django import tool (AD-011) can be re-run and need no separate migration infrastructure.
- Logging and audit storage: Structured logs and an audit trail of changes to patient, appointment, treatment and billing data, with an alert when the error rate exceeds 2% over 5 minutes (NFR-012), add log and audit storage that grows with usage. The log retention period is not given.

- Open issue: No input gives a monthly budget, the expected number of patients or appointments, the number of reminders per month or the data volume; the practice owner decides the cost ceiling and supplies these figures.
- Open issue: The specification gives no retention period for patient, treatment, prescription and billing records (NFR-014); the compliance owner decides it, and it sets long-term storage cost.

## Technical Constraints & Assumptions

Waived by the owner: not needed

## Development Workflow

1. A developer changes the single Django modular monolith codebase (AD-001, AD-003), including server-rendered templates with htmx (AD-002), and commits it to version control.
2. Database schema changes are written as Django migrations for PostgreSQL, including the unique constraint on dentist and slot that prevents double booking (AD-004, AD-007).
3. Automated tests run on the change, including role-permission checks (AD-008), the double-booking constraint, the reminder outbox worker (AD-009) and the prescription print page (AD-010).
4. The application is built into one container image, the single deployable unit of the modular monolith (AD-001, AD-005).
5. The image is deployed to Google Cloud Run, and database migrations are applied to the PostgreSQL instance on Google Cloud (AD-004, AD-005).
6. The running system is checked against the targets: 95% of pages under 2 s, 99.9% availability and 500 concurrent users.
7. During the parallel run, staff re-run the Django import tool to bring the paper diary into the shared calendar, with every row checked against the booking rules (AD-011).

- Open issue: The inputs do not name the version control host, the CI/CD tooling, the required test gates before deployment, or a rollback approach for a failed release; the project owner and the engineering lead decide them.

## Models

### System Context

![System Context](diagrams/project-architecture.design/system-context.svg)

- Receptionist (person): Books appointments and sees skipped or failed reminders
- Dentist (person): Keeps treatment records, writes and prints prescriptions
- Patient (person): Books appointments and receives reminders
- Administrator (person): Views the summary of clinic activity
- Dental clinic management app (software system, Django, htmx): Booking, patient records, prescriptions, billing and reminders
- SMS gateway (external system) [OPEN ISSUE]: Sends SMS reminders to patients (provider to be named)
- Email service (external system) [OPEN ISSUE]: Sends email reminders to patients (provider to be named)
- Printer (external system, Browser print): Prints prescriptions from the dentist's own device
- Receptionist to Dental clinic management app: registers patients, books appointments
- Dentist to Dental clinic management app: treatment records and prescriptions
- Patient to Dental clinic management app: appointment requests
- Administrator to Dental clinic management app: views dashboard
- Dental clinic management app to SMS gateway: reminder messages over HTTPS
- Dental clinic management app to Email service: reminder messages over TLS
- Dental clinic management app to Printer: prescription page over HTTPS via browser print

### Component Architecture

![Component Architecture](diagrams/project-architecture.design/component-architecture.svg)

- Receptionist (person): Role that uses the clinic system
- Dentist (person): Role that uses the system and prints prescriptions
- Administrator (person): Role that views the administrative dashboard
- Patient (person): Role that uses the system
- Web interface (container, Django server-rendered templates with htmx): Responsive pages, WCAG 2.2 AA
- Access (container, Django built-in authentication): Authenticates users and enforces role permissions
- Patients module (container, Python with Django): Business rules for patient records
- Appointments and availability (container, Python with Django): Booking and slots, rejects double booking
- Reminders module (container, Python with Django): Writes reminders to the database outbox
- Treatments and prescriptions (container, Python with Django): Treatments and prescriptions, printable page
- Billing module (container, Python with Django): Bills and payments
- Dashboard module (container, Python with Django): Clinic activity and double-booked slot count
- Import tool (container, Django): Staff-run load of paper-diary data
- Reminder worker (container, Scheduled worker): Sends reminders from the outbox and retries
- PostgreSQL database (database container, PostgreSQL) [OPEN ISSUE]: Stores all core data and the reminder outbox
- SMS gateway (external system) [OPEN ISSUE]: Sends SMS reminders, provider not chosen
- Email service (external system) [OPEN ISSUE]: Sends email reminders, provider not chosen
- Printer (external system, Browser print): Prints prescription from the dentist's device
- Receptionist to Web interface: uses over HTTPS
- Dentist to Web interface: uses over HTTPS
- Administrator to Web interface: uses over HTTPS
- Patient to Web interface: uses over HTTPS
- Web interface to Access: checks sign-in and role permissions
- Web interface to Patients module: patient requests
- Web interface to Appointments and availability: booking requests
- Web interface to Treatments and prescriptions: treatment and prescription requests
- Web interface to Billing module: billing requests
- Web interface to Dashboard module: dashboard requests
- Appointments and availability to Reminders module: reminders to schedule
- Import tool to Appointments and availability: diary rows checked by booking rules
- Patients module to PostgreSQL database: reads and writes records
- Appointments and availability to PostgreSQL database: reads and writes appointments
- Treatments and prescriptions to PostgreSQL database: reads and writes prescriptions
- Billing module to PostgreSQL database: reads and writes bills and payments
- Dashboard module to PostgreSQL database: reads clinic activity
- Access to PostgreSQL database: reads and writes user records and sessions
- Reminders module to PostgreSQL database: writes reminders to outbox
- Reminder worker to PostgreSQL database: reads outbox, records delivery state
- Reminder worker to SMS gateway: reminder SMS over HTTPS
- Reminder worker to Email service: reminder email over TLS
- Treatments and prescriptions to Printer: prescription page printed from browser

### Deployment Architecture

![Deployment Architecture](diagrams/project-architecture.design/deployment-architecture.svg)

- User (person): Uses the application in a browser
- Web browser (frontend): Renders pages and prints prescriptions (htmx)
- Django web application (backend): Modular monolith including the import tool (Django)
- Reminder scheduled worker (backend): Processes the database-backed reminder outbox (Django)
- PostgreSQL database (database) [OPEN ISSUE]: Stores application data with backups and point-in-time recovery (PostgreSQL)
- SMS gateway (external) [OPEN ISSUE]: Sends SMS reminders; provider to be named
- Email service (external) [OPEN ISSUE]: Sends email reminders; provider to be named
- Printer (external): Prints prescriptions via browser print
- User to Web browser: uses pages
- Web browser to Django web application: page requests over HTTPS
- Django web application to PostgreSQL database: reads and writes data over TLS
- Reminder scheduled worker to PostgreSQL database: reads reminder outbox, records states
- Reminder scheduled worker to SMS gateway: SMS reminders over HTTPS
- Reminder scheduled worker to Email service: email reminders over TLS
- Web browser to Printer: prescription page via browser print

### Landing Zone

Not applicable: the design does not deploy to Azure.

### Data Flow

![Data Flow](diagrams/project-architecture.design/data-flow.svg)

- Receptionist (person): Registers patients, books appointments, sees failed reminders
- Dentist (person): Saves availability, treatments and prescriptions
- Administrator (person): Reads the administrative dashboard
- Server-rendered web pages (frontend): Responsive pages for computer and phone (Django templates with htmx)
- Access (security): Checks login and role permissions on every request (Django built-in authentication)
- Business modules (backend): Validate input and reject invalid patients, bookings, treatments, bills and payments (Python with Django)
- PostgreSQL database (database) [OPEN ISSUE]: Keeps patient, appointment, treatment, billing and reminder records; retention period not set (PostgreSQL)
- Reminder worker (backend): Sends outbox reminders with retries and records the result
- SMS gateway (external) [OPEN ISSUE]: Delivers SMS reminders; provider not chosen
- Email service (external) [OPEN ISSUE]: Delivers email reminders; provider not chosen
- Dentist's printer (external): Prints the prescription from the dentist's device (Browser print)
- Google Cloud Run (cloud): Runs the application containers (Google Cloud Run)
- Receptionist to Server-rendered web pages: patient details and bookings over HTTPS
- Dentist to Server-rendered web pages: availability, treatments and prescriptions over HTTPS
- Administrator to Server-rendered web pages: dashboard requests over HTTPS
- Server-rendered web pages to Access: credentials and session
- Server-rendered web pages to Business modules: validated form input
- Business modules to PostgreSQL database: records written in transactions
- Business modules to PostgreSQL database: reminders written to outbox
- PostgreSQL database to Reminder worker: pending reminders from outbox
- Reminder worker to PostgreSQL database: delivered, skipped or failed result
- Reminder worker to SMS gateway: SMS reminder text over HTTPS
- Reminder worker to Email service: email reminder text over TLS
- Server-rendered web pages to Dentist's printer: server-rendered prescription page to print

### AI Architecture

Not applicable: the specification describes no AI feature.

### Data Model

![Data Model](diagrams/project-architecture.design/data-model.svg)

- Patient record (Clinical): patient id (PK), full name, date of birth, contact phone, contact email, registration date
- Dentist (Clinical): dentist id (PK)
- Dentist availability slot (Booking): slot id (PK), dentist id (FK), start time, end time
- Appointment (Booking): appointment id (PK), patient id (FK), dentist id (FK), slot reference (FK), status
- Treatment (Clinical): treatment id (PK), patient id (FK), dentist id (FK), description, date performed
- Prescription (Clinical): prescription id (PK), patient id (FK), prescribing dentist id (FK), content, written date, print status
- Bill (Billing): bill id (PK), treatment id (FK), amount due, status, created date
- Payment (Billing): payment id (PK), bill id (FK), amount, payment date
- Reminder (Booking): reminder id (PK), appointment id (FK), scheduled send time, status, attempt count
- Relationships
  - Patient record (one) to Appointment (zero or many): has
  - Patient record (one) to Treatment (zero or many): has
  - Patient record (one) to Prescription (zero or many): has
  - Dentist (one) to Dentist availability slot (zero or many): offers
  - Dentist (one) to Appointment (zero or many): attends
  - Dentist (one) to Treatment (zero or many): performs
  - Dentist (one) to Prescription (zero or many): prescribes
  - Dentist availability slot (one) to Appointment (zero or one): is occupied by
  - Appointment (one) to Reminder (zero or many): has
  - Treatment (one) to Bill (zero or one): is billed by
  - Bill (one) to Payment (zero or many): receives

### State Lifecycle

#### Reminder

![Reminder](diagrams/project-architecture.design/state-lifecycle-1.svg)

- Main path: Scheduled to Delivered
- Other transitions
  - Scheduled to Skipped: worker skips reminder / record skipped
  - Scheduled to Scheduled: send fails [retries left] / keep attempt count
  - Scheduled to Failed: send fails [retries used up] / record failed
- Ends in: Delivered, Skipped, Failed

#### Appointment

![Appointment](diagrams/project-architecture.design/state-lifecycle-2.svg)

- Main path: Requested to Booked
- Other transitions
  - Requested to Requested: booking rejected [dentist and slot already taken] / leave data unchanged
  - Booked to Changed: appointment moved [new dentist and slot not already taken] / release old slot
  - Booked to Booked: move rejected [new dentist and slot already taken] / leave data unchanged
  - Booked to Cancelled: appointment cancelled / release slot
  - Changed to Changed: appointment moved again [new dentist and slot not already taken] / release old slot
  - Changed to Changed: move rejected [new dentist and slot already taken] / leave data unchanged
  - Changed to Cancelled: appointment cancelled / release slot
- Ends in: Cancelled

### Sequence Diagrams

#### UC-002: Book an appointment

![UC-002: Book an appointment](diagrams/project-architecture.design/sequence-diagrams-1.svg)

- Participants: Receptionist (books the appointment for a patient); Django web app (checks role, applies booking rules, writes the booking); PostgreSQL (enforces the unique constraint on dentist and slot)
- Main path
  - Receptionist to Django web app: book appointment for patient with dentist and open slot
  - Django web app to itself: check Receptionist role permission and validate input (note: Role permissions are enforced on every request.)
  - Django web app to PostgreSQL: insert appointment for dentist and slot in a transaction (note: Unique constraint on dentist and slot allows one appointment per slot.)
  - PostgreSQL to Django web app: appointment stored, id returned
  - Django web app to Receptionist: booking confirmed with appointment details
- Error: concurrent booking took the same slot
  - Django web app to PostgreSQL: insert appointment for dentist and slot in a transaction
  - PostgreSQL to Django web app: unique constraint violation, nothing written (note: Stored data is left unchanged.)
  - Django web app to Receptionist: booking rejected, slot already taken, shown from the server response
- Alternative: receptionist picks another open slot
  - Receptionist to Django web app: book appointment with another open slot of the dentist
  - Django web app to PostgreSQL: insert appointment for dentist and the new slot
  - PostgreSQL to Django web app: appointment stored, id returned
  - Django web app to Receptionist: booking confirmed for the new slot

#### UC-003: Change or cancel an appointment

![UC-003: Change or cancel an appointment](diagrams/project-architecture.design/sequence-diagrams-2.svg)

- Participants: Receptionist (changes or cancels appointments for patients); Django web app (appointments and availability module; applies booking rules); PostgreSQL (stores appointments and slots; enforces unique constraint)
- Main path
  - Receptionist to Django web app: cancel appointment request
  - Django web app to itself: check Receptionist role permission (note: Role permissions are enforced in the application layer on every request.)
  - Django web app to PostgreSQL: update appointment status to cancelled, in a transaction (note: OPEN ISSUE: the document does not name the cancelled status value or whether the slot is freed.)
  - PostgreSQL to Django web app: appointment updated
  - Django web app to Receptionist: appointment cancelled
- Alternative: appointment is moved to another open slot
  - Receptionist to Django web app: move appointment to another open slot
  - Django web app to PostgreSQL: update appointment to new dentist and slot, in a transaction
  - PostgreSQL to Django web app: appointment moved
  - Django web app to Receptionist: appointment moved to new slot
- Error: move violates unique constraint on dentist and slot
  - Receptionist to Django web app: move appointment to a slot already booked
  - Django web app to PostgreSQL: update appointment to new dentist and slot
  - PostgreSQL to Django web app: unique constraint violation, write rejected, data unchanged (note: The unique constraint on dentist and slot rejects the move and leaves stored data unchanged.)
  - Django web app to Receptionist: booking conflict shown, move rejected

#### UC-005: Remind a patient of an upcoming appointment

![UC-005: Remind a patient of an upcoming appointment](diagrams/project-architecture.design/sequence-diagrams-3.svg)

- Participants: Reminder worker (scheduled job that sends due reminders and retries); PostgreSQL (holds the Reminder outbox records and their status); SMS gateway (sends the SMS reminder via a replaceable adapter); Email service (sends the email reminder via a replaceable adapter); Receptionist (sees skipped or failed reminders)
- Main path
  - Reminder worker to PostgreSQL: read reminders due to be sent from the outbox
  - PostgreSQL to Reminder worker: due Reminder records with appointment and scheduled send time (note: OPEN ISSUE: the document does not say how SMS or email is chosen for a reminder.)
  - Reminder worker to SMS gateway: send appointment reminder over HTTPS via adapter (note: OPEN ISSUE: SMS provider, API style and authentication are not chosen.)
  - SMS gateway to Reminder worker: send accepted
  - Reminder worker to PostgreSQL: record reminder as delivered (note: No reminder is lost when the worker restarts.)
  - PostgreSQL to Reminder worker: status saved
- Alternative: reminder sent by email
  - Reminder worker to Email service: send appointment reminder via adapter (note: OPEN ISSUE: email provider and protocol (API or SMTP) are not chosen.)
  - Email service to Reminder worker: send accepted
  - Reminder worker to PostgreSQL: record reminder as delivered
  - PostgreSQL to Reminder worker: status saved
- Alternative: send fails, retried with backoff
  - Reminder worker to SMS gateway: send appointment reminder via adapter
  - SMS gateway to Reminder worker: send failed
  - Reminder worker to PostgreSQL: increase attempt count of the reminder
  - Reminder worker to itself: wait for exponential backoff, then resend (note: OPEN ISSUE: 3 retries with exponential backoff is proposed; the owner must confirm.)
- Error: retries exhausted
  - Reminder worker to SMS gateway: resend appointment reminder via adapter
  - SMS gateway to Reminder worker: send failed again
  - Reminder worker to PostgreSQL: record reminder as failed
  - PostgreSQL to Reminder worker: status saved
  - PostgreSQL to Receptionist: failed reminder shown to the receptionist

#### UC-007: Record a treatment

![UC-007: Record a treatment](diagrams/project-architecture.design/sequence-diagrams-4.svg)

- Participants: Dentist (records the treatment for a patient); Django web app (checks role, validates input, writes treatment and audit); PostgreSQL (stores patient history, treatments and audit trail)
- Main path
  - Dentist to Django web app: submit new treatment: patient, description, date performed
  - Django web app to itself: check Dentist role permission and validate input (note: Role permissions are enforced on every request.)
  - Django web app to PostgreSQL: write treatment and audit trail entry in one transaction (note: Related writes use transactions.)
  - PostgreSQL to Django web app: treatment and audit entry stored
  - Django web app to Dentist: treatment recorded in the patient's record
- Alternative: dentist reviews history before recording
  - Dentist to Django web app: request the patient's treatment history
  - Django web app to PostgreSQL: read the patient's treatments and prescriptions
  - PostgreSQL to Django web app: patient's treatment history
  - Django web app to Dentist: treatment history shown, then the dentist records the treatment
- Error: invalid input rejected
  - Dentist to Django web app: submit treatment with invalid input
  - Django web app to Dentist: input rejected with the reason; no data changed
- Error: role-permission check refuses
  - Dentist to Django web app: submit treatment without the needed role permission
  - Django web app to Dentist: attempt refused and reported to the user; no data changed

#### UC-008: Issue a prescription

![UC-008: Issue a prescription](diagrams/project-architecture.design/sequence-diagrams-5.svg)

- Participants: Dentist (writes the prescription and confirms the print); Django web app (prescription) (checks role, validates and saves the prescription); PostgreSQL (stores the prescription and its print status); Browser print page (prints the server-rendered prescription page)
- Main path
  - Dentist to Django web app (prescription): submit prescription content for a patient (note: Dentist role permission is checked on every request.)
  - Django web app (prescription) to itself: validate prescription input
  - Django web app (prescription) to PostgreSQL: save prescription with content and written date (note: The prescription is saved before printing.)
  - PostgreSQL to Django web app (prescription): prescription saved
  - Django web app (prescription) to Dentist: server-rendered prescription page, ask to print and confirm
  - Dentist to Browser print page: print the prescription page from own device
  - Browser print page to Dentist: printed page produced
- Alternative: dentist confirms the print
  - Dentist to Django web app (prescription): confirm the print
  - Django web app (prescription) to PostgreSQL: set print status to confirmed
  - PostgreSQL to Django web app (prescription): print status stored
  - Django web app (prescription) to Dentist: print confirmed
- Error: print fails or is unconfirmed
  - Browser print page to Dentist: print failed or not confirmed
  - Django web app (prescription) to PostgreSQL: flag prescription print status as failed or unconfirmed (note: The prescription stays saved.)
  - PostgreSQL to Django web app (prescription): print status stored
  - Django web app (prescription) to Dentist: print failure notice, reprint available

#### UC-010: Record a payment

![UC-010: Record a payment](diagrams/project-architecture.design/sequence-diagrams-6.svg)

- Participants: Receptionist (enters the payment against a bill); Django web app (billing) (validates input and records payments and bill status); PostgreSQL (stores bills and payments)
- Main path
  - Receptionist to Django web app (billing): submit payment with bill id, amount and payment date (note: OPEN ISSUE: the document does not state which roles may record payments; role permissions are checked on every request.)
  - Django web app (billing) to itself: validate payment input
  - Django web app (billing) to PostgreSQL: insert payment linked to the bill (note: Related writes use a transaction.)
  - PostgreSQL to Django web app (billing): payment stored
  - Django web app (billing) to Receptionist: payment recorded, bill remains open
- Alternative: payment settles the bill
  - Django web app (billing) to PostgreSQL: update bill status to paid (note: OPEN ISSUE: the document does not state how a bill is judged settled.)
  - PostgreSQL to Django web app (billing): bill marked paid
  - Django web app (billing) to Receptionist: payment recorded, bill marked paid
- Error: invalid input
  - Django web app (billing) to Receptionist: input rejected with error shown, nothing stored (note: OPEN ISSUE: the document does not list the validation rules for payments.)
