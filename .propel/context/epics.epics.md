# Epics

## Epic Summary Table

| Epic ID | Epic Title | Mapped Requirement IDs |
|---|---|---|
| EP-TECH | Technical foundation | TR-001, TR-002, TR-003, TR-004, TR-005, TR-006, TR-007, TR-008, TR-009, TR-010, TR-011, TR-012, TR-013, TR-014, TR-015, TR-016, TR-017 |
| EP-DATA | Data foundation | DR-001, DR-002, DR-003, DR-004, DR-005, DR-006, DR-007, DR-008, DR-009, DR-011, DR-012 |
| EP-001 | Role-based access and responsive layout | FR-032, FR-033, FR-034, FR-035, UC-012, CR-016, CR-019, CR-022, CR-023, CR-024, CR-030, CR-033 |
| EP-002 | Patient registration and records | FR-001, FR-002, FR-003, FR-004, UC-001, CR-017, CR-018, CR-020 |
| EP-003 | Shared appointment booking calendar | FR-005, FR-006, FR-007, FR-008, FR-009, FR-010, FR-011, UC-002, UC-003, UC-004 |
| EP-004 | Treatment history and prescriptions | FR-017, FR-018, FR-019, FR-020, FR-021, FR-022, FR-023, UC-006, UC-007, UC-008, CR-001, CR-002, CR-003, CR-004, CR-005, CR-006, CR-007, CR-008, CR-009, CR-013, CR-025, CR-026, CR-028, CR-029 |
| EP-005 | Billing and payment tracking | FR-024, FR-025, FR-026, FR-027, FR-028, UC-009, UC-010, CR-010, CR-011, CR-012, CR-014, CR-015, CR-031 |
| EP-006 | Appointment reminders | FR-012, FR-013, FR-014, FR-015, FR-016, UC-005, CR-021, CR-032 |
| EP-007 | Administrative dashboard | FR-029, FR-030, FR-031, UC-011, CR-027 |

## Epic Descriptions

### EP-TECH: Technical foundation

**Business Value**: Feature work builds on one tested technical base instead of solving the same platform needs in each epic, which lowers delivery risk and keeps behaviour consistent.

**Description**: Builds the shared technical groundwork that the feature epics rely on. It delivers 17 technical requirements, beginning with: run as one deployable modular monolith with one module per business area (patients, appointments and availability, reminders, treatments and prescriptions, billing, dashboard, access), where modules do not read each other's tables.

**Priority**: Critical

**Mapped Requirements**: TR-001, TR-002, TR-003, TR-004, TR-005, TR-006, TR-007, TR-008, TR-009, TR-010, TR-011, TR-012, TR-013, TR-014, TR-015, TR-016, TR-017

**UI Impact**: Not stated in the source.

**Screen References**: N/A

**Key Deliverables**:
- Run as one deployable modular monolith with one module per business area (patients, appointments and availability, reminders, treatments and prescriptions, billing, dashboard, access), where modules do not read each other's tables.
- Implement the backend in Python with Django, holding the business rules, validation and rejection of invalid input for patients, appointments, treatments, prescriptions, bills and payments.
- Build the user interface from Django server-rendered templates with htmx, in a responsive layout that works on computer and phone screens and meets WCAG 2.2 AA.
- Store all core data (patient records, appointments, availability slots, treatments, prescriptions, bills, payments, reminders) in PostgreSQL, self-managed or managed on Google Cloud such as Cloud SQL, using transactions for related writes.
- Prevent double booking with a database unique constraint on dentist and slot, rejecting any booking or move that violates it and leaving stored data unchanged.
- Run as containers on the managed Google Cloud Run platform, so that the 500 concurrent users, 95% of pages under 2 seconds and 99.9% availability targets are met by platform scaling and managed operation.
- Authenticate users with accounts held by the system itself using Django built-in authentication, with hashed passwords and expiring sessions, served only over TLS 1.2 or higher.
- Enforce role access in the application layer with Django role permissions on every request for the Receptionist, Dentist, Administrator and Patient roles, reporting a refused attempt to the user and changing no data.

**Dependent EPICs**: N/A

**Requirement Details**:
- TR-001: Run as one deployable modular monolith with one module per business area (patients, appointments and availability, reminders, treatments and prescriptions, billing, dashboard, access), where modules do not read each other's tables
  - Why: Implements the settled modular monolith architecture style (AD-001).
  - Justified by: NFR-013, AG-007
- TR-002: Implement the backend in Python with Django, holding the business rules, validation and rejection of invalid input for patients, appointments, treatments, prescriptions, bills and payments
  - Why: Implements the settled backend technology and architecture style (AD-003, AD-001).
  - Justified by: NFR-013, DR-001, DR-005, DR-007, DR-008
- TR-003: Build the user interface from Django server-rendered templates with htmx, in a responsive layout that works on computer and phone screens and meets WCAG 2.2 AA
  - Why: Implements the settled frontend technology (AD-002) and the responsive and accessibility targets.
  - Justified by: NFR-007, NFR-008, NFR-001, AG-004
- TR-004: Store all core data (patient records, appointments, availability slots, treatments, prescriptions, bills, payments, reminders) in PostgreSQL, self-managed or managed on Google Cloud such as Cloud SQL, using transactions for related writes
  - Why: Implements the settled database technology (AD-004) for the data requirements.
  - Justified by: DR-009, DR-001, DR-002, DR-003, DR-005, DR-006, DR-007, DR-008, DR-004
- TR-005: Prevent double booking with a database unique constraint on dentist and slot, rejecting any booking or move that violates it and leaving stored data unchanged
  - Why: Implements the settled double-booking prevention decision (AD-007) and the no-double-booking target.
  - Justified by: NFR-004, DR-009, DR-002, AG-001
- TR-006: Run as containers on the managed Google Cloud Run platform, so that the 500 concurrent users, 95% of pages under 2 seconds and 99.9% availability targets are met by platform scaling and managed operation
  - Why: Implements the settled hosting decision (AD-005) for the owner's performance and availability targets.
  - Justified by: NFR-002, NFR-003, NFR-001, AG-002
- TR-007: Authenticate users with accounts held by the system itself using Django built-in authentication, with hashed passwords and expiring sessions, served only over TLS 1.2 or higher
  - Why: Implements the settled identity decision (AD-006) and the security target NFR-009.
  - Justified by: NFR-009, NFR-006, AG-003
- TR-008: Enforce role access in the application layer with Django role permissions on every request for the Receptionist, Dentist, Administrator and Patient roles, reporting a refused attempt to the user and changing no data
  - Why: Implements the settled role permission enforcement decision (AD-008).
  - Justified by: NFR-006, AG-003
- TR-009: Write reminders to a database-backed outbox and send them from a scheduled worker that retries, records each as delivered, skipped or failed, and loses none when the worker restarts
  - Why: Implements the settled reminder outbox decision (AD-009).
  - Justified by: NFR-010, DR-004, AG-005
- TR-010: Send reminders from the worker through an SMS gateway and an email service, each behind a replaceable adapter, with the providers to be chosen by the owner
  - Why: Reflects the owner's SMS and email channel choice with providers not yet chosen.
  - Justified by: NFR-010, DR-004
- TR-011: Print a prescription from the browser using a server-rendered prescription page, keep the prescription saved, and tell the dentist when printing fails
  - Why: Implements the settled prescription printing decision (AD-010).
  - Justified by: DR-006
- TR-012: Apply database schema changes through versioned Django migrations that run at deploy time without losing data
  - Why: Implements the schema change approach of DR-012 on the Django backend.
  - Justified by: DR-012, NFR-013
- TR-013: Load paper-diary data through a staff-run Django import tool during the parallel-running weeks before the set cutover date, applying the same validation and uniqueness rules as normal entry
  - Why: Implements the settled staff-entered migration decision (AD-011).
  - Justified by: DR-012, NFR-004, AG-001
- TR-014: Back up the PostgreSQL database automatically with point-in-time recovery and test a restore before cutover, to meet the planned backup and recovery targets
  - Why: Implements the durability and recovery targets on the chosen database and hosting.
  - Justified by: NFR-011, DR-011, AG-006
- TR-015: Write structured logs and an audit trail of changes to patient, appointment, treatment and billing data, and raise a Google Cloud monitoring alert when the error rate exceeds 2% over 5 minutes
  - Why: Implements the observability target NFR-012 on Google Cloud.
  - Justified by: NFR-012, AG-007
- TR-016: Run automated tests on every change and require them to pass before a container image is deployed to Cloud Run
  - Why: Implements the testing and deployment gate of NFR-013.
  - Justified by: NFR-013, AG-007
- TR-017: Provide the administrative dashboard as a Django page for the Administrator role only, reading clinic activity and the double-booked slot count from PostgreSQL and showing an unavailable notice instead of a wrong figure
  - Why: Implements the first-release administrative dashboard with role-limited access.
  - Justified by: NFR-005, NFR-006

### EP-DATA: Data foundation

**Business Value**: Every feature reads and writes the same well-defined records, so information stays correct and consistent as the product grows.

**Description**: Defines and stores the shared data that the feature epics read and write. It delivers 11 data requirements, beginning with: keep exactly one patient record per patient holding all their details and history, reject registration with incomplete input, and warn when a matching record already exists.

**Priority**: Critical

**Mapped Requirements**: DR-001, DR-002, DR-003, DR-004, DR-005, DR-006, DR-007, DR-008, DR-009, DR-011, DR-012

**UI Impact**: Not stated in the source.

**Screen References**: N/A

**Key Deliverables**:
- Keep exactly one patient record per patient holding all their details and history, reject registration with incomplete input, and warn when a matching record already exists.
- Store each appointment once, linking one patient, one dentist and one slot in the single shared booking calendar, with the states booked, changed and cancelled, and release the slot when the appointment is moved or cancelled.
- Store each availability slot as a bookable time of one dentist, replace the dentist's bookable times when availability is saved, and flag to the dentist any change that affects an existing appointment.
- Store each reminder as a record of one appointment and one channel (SMS or email) in a database-backed outbox, end it as delivered, skipped or failed, keep failures and skips visible to the receptionist, and send no reminder for the original slot of a moved appointment.
- Record each treatment in one patient's history with the dentist and the date, show the history to the dentist, and reject an incomplete treatment entry without saving anything.
- Save each prescription in the patient's record, keep it saved when printing fails, reject an incomplete prescription, and print from a server-rendered prescription page.
- Create each bill for the treatments of one patient, carry its paid state so paid bills can be identified, and reject an invalid bill.
- Record each payment as an amount against one bill, reject an invalid payment, and use the recorded payments to decide whether the bill is marked paid.

**Dependent EPICs**: N/A

**Requirement Details**:
- DR-001: Keep exactly one patient record per patient holding all their details and history, reject registration with incomplete input, and warn when a matching record already exists
  - Why: Rests on the persistence decision AD-004 (PostgreSQL) and the Django backend AD-003, serving FR-001 to FR-004.
  - Justified by: AG-001
- DR-002: Store each appointment once, linking one patient, one dentist and one slot in the single shared booking calendar, with the states booked, changed and cancelled, and release the slot when the appointment is moved or cancelled
  - Why: Rests on persistence AD-004 and the double-booking decision AD-007, serving FR-005 to FR-008.
  - Justified by: AG-002
- DR-003: Store each availability slot as a bookable time of one dentist, replace the dentist's bookable times when availability is saved, and flag to the dentist any change that affects an existing appointment
  - Why: Rests on persistence AD-004 and booking concurrency AD-007, serving FR-009 to FR-011.
  - Justified by: AG-003
- DR-004: Store each reminder as a record of one appointment and one channel (SMS or email) in a database-backed outbox, end it as delivered, skipped or failed, keep failures and skips visible to the receptionist, and send no reminder for the original slot of a moved appointment
  - Why: Rests on the outbox decision AD-009 and persistence AD-004, serving FR-012 to FR-016.
  - Justified by: AG-004
- DR-005: Record each treatment in one patient's history with the dentist and the date, show the history to the dentist, and reject an incomplete treatment entry without saving anything
  - Why: Rests on persistence AD-004, serving FR-017 to FR-019.
  - Justified by: AG-005
- DR-006: Save each prescription in the patient's record, keep it saved when printing fails, reject an incomplete prescription, and print from a server-rendered prescription page
  - Why: Rests on the print decision AD-010 and persistence AD-004, serving FR-020 to FR-023.
  - Justified by: AG-005
- DR-007: Create each bill for the treatments of one patient, carry its paid state so paid bills can be identified, and reject an invalid bill
  - Why: Rests on persistence AD-004 and the owner's answer that billing is in the first release, serving FR-024, FR-026 and FR-027.
  - Justified by: AG-006
- DR-008: Record each payment as an amount against one bill, reject an invalid payment, and use the recorded payments to decide whether the bill is marked paid
  - Why: Rests on persistence AD-004 and the owner's answer that payment tracking is in the first release, serving FR-025, FR-026 and FR-028.
  - Justified by: AG-006
- DR-009: Enforce a database unique constraint on dentist and slot so two concurrent bookings can never take the same slot, leave stored data unchanged when a write is refused or rejected, and run related writes such as moving an appointment in one transaction
  - Why: Rests on decision AD-007 and the no-double-booking quality target, serving FR-008, FR-006 and FR-033.
  - Justified by: AG-002, NFR-001
- DR-011: Back up the database automatically with point-in-time recovery, a recovery point of at most 5 minutes and a restore within 1 hour, and test a restore at least once before cutover
  - Why: Inferred, to confirm: Derived from the owner's 99.9% availability answer (about 43 minutes of downtime a month) and the managed PostgreSQL on Google Cloud decision.
  - Justified by: NFR-002
- DR-012: Apply schema changes through versioned Django migrations that run at deploy time without losing data, and load existing paper-diary data with a staff-entered Django import tool during the parallel-running weeks before the set cutover date, under the same uniqueness and validation rules as normal entry
  - Why: Rests on the migration decision AD-011, the Django backend AD-003 and the parallel-running constraint, serving FR-001, FR-005 and FR-008.
  - Justified by: AG-007

### EP-001: Role-based access and responsive layout

**Business Value**: Patient data stays limited to the people who need it, and the app works at the front desk and on a phone.

**Description**: Limit each role (dentist, receptionist, patient, administrator) to the functions and data it needs, refuse and report out-of-role attempts, and make every screen usable on computer and phone. Covers service targets, accessibility targets, audit events for reads and decisions, retention schedules and the test strategy.

**Priority**: Critical

**Mapped Requirements**: FR-032, FR-033, FR-034, FR-035, UC-012, CR-016, CR-019, CR-022, CR-023, CR-024, CR-030, CR-033

**UI Impact**: Not stated in the source.

**Screen References**: N/A

**Key Deliverables**:
- Role-based limits on functions and data with refusal message
- Administrator role with dashboard access
- Field allowlist and role access matrix
- Layouts usable on computer and phone with measurable accessibility criteria
- Audit event schema for record reads and decisions
- Retention schedules, service targets and test strategy

**Dependent EPICs**: EP-TECH

- EP-TECH: Role enforcement and responsive delivery build on the platform foundation.

**Requirement Details**:
- FR-032: Limit each role to the functions and data its role needs
  - System MUST limit each role to the functions and data its role needs
- FR-033: Refuse the attempt and tell the user it is refused
  - a user attempts a function or record outside the access of their role: System MUST refuse the attempt and tell the user it is refused
- FR-034: Provide an Administrator role with access to the administrative…
  - System MUST provide an Administrator role with access to the administrative dashboard
- FR-035: Present every screen in a layout usable on both a computer and a phone
  - System MUST present every screen in a layout usable on both a computer and a phone
- UC-012: Work in the app within a role
  - Actors: Receptionist at the front desk, Dentist, Patient, Administrator
  - Goal: A user works in the app using only the functions and data their role allows, on a computer or a phone.
  - Preconditions: The user has an account with an assigned role.
  - Main flow:
    1. The user opens the app on a computer or a phone.
    2. The System presents the screens in a layout usable on that device.
    3. The user selects a function.
    4. The System checks the function against the role of the user.
    5. The System allows the function and shows the data the role needs.
    6. The user completes the work.
  - Exceptions and alternatives:
    - 4a. The role has no access to the function or record
      - The System refuses the attempt and tells the user it is not authorized.
    - 5a. The user is an Administrator
      - The System also allows access to the administrative dashboard.
  - Outcome: The user has worked only within their role, and any refused attempt left the data unchanged.
  - Covers: FR-032, FR-033, FR-034, FR-035
- CR-016: Specify read and decision events [hc:A-AUD-01 | healthcare@0.1.0 | MANDATORY]: When a user reads a patient record, treatment history or prescription, or a decision is made on a booking, treatment, prescription, bill or payment, System MUST record an audit event with the actor, source and a defined event schema. Evidence required: actor, source and event schema
- CR-019: Minimum necessary PHI [hc:A-PHI-03 | healthcare@0.1.0 | MANDATORY]: System MUST limit each role (Dentist, Receptionist, Patient, Administrator) to the fields and functions in a field allowlist and role access matrix, and MUST refuse any access outside it. Evidence required: Field allowlist and role access matrix
- CR-022: Set retention [hc:A-RET-01 | healthcare@0.1.0 | MANDATORY]: System MUST have an approved retention schedule that sets an explicit retention period for patient, treatment, prescription, billing and audit records. Evidence required: approved schedule
- CR-023: Specify service targets [hc:B-NFR-01 | healthcare@0.1.0 | MANDATORY]: System MUST have measurable availability and throughput objectives in the specification, each verifiable by test. Evidence required: availability and throughput objectives
- CR-024: Set accessibility targets [hc:B-NFR-05 | healthcare@0.1.0 | MANDATORY]: System MUST meet stated accessibility targets with measurable criteria on every screen, desktop and mobile, and each criterion MUST be verifiable by test. Evidence required: measurable accessibility criteria
- CR-030: Define test strategy [hc:E-TST-01 | healthcare@0.1.0 | MANDATORY]: System MUST have a verification test strategy with a functional plan, an accessibility plan and a recovery plan, covering booking, prescriptions, billing and role access. Evidence required: functional, accessibility and recovery plan
- CR-033: Set store retention [hcgr:GR-RET-01 | healthcare@0.1.0 | WARN_GUARDRAIL]: System MUST have a per-store retention schedule that sets retention rules for every datastore holding regulated records. Evidence required: per-store schedule

### EP-002: Patient registration and records

**Business Value**: Every patient has one reliable record that the front desk and dentists work from.

**Description**: Register patients into one record that holds all their details, reject incomplete registrations and warn when a new patient matches an existing record. Covers PHI classification, patient-facing exposure review and the security review that must finish before real patient data is processed.

**Priority**: High

**Mapped Requirements**: FR-001, FR-002, FR-003, FR-004, UC-001, CR-017, CR-018, CR-020

**UI Impact**: Not stated in the source.

**Screen References**: N/A

**Key Deliverables**:
- Patient registration that creates one record per patient
- Rejection of registrations missing required details
- Warning when a new patient matches an existing record
- PHI classification sheet and patient-facing applicability decision
- Client security review completed before real patient data is used

**Dependent EPICs**: EP-TECH, EP-DATA

- EP-TECH: Registration needs the platform base and sign-in in place.
- EP-DATA: Patient records need the data store defined by the data foundation.

**Requirement Details**:
- FR-001: Create a record for that patient
  - a new patient is registered: System MUST create a record for that patient.
- FR-002: Keep all of a patient's details in one record
  - System MUST keep all of a patient's details in one record.
- FR-003: Reject the registration
  - a registration lacks the required details: System MUST reject the registration.
- FR-004: Warn the user about the matching record
  - a new patient matches an existing record: System MUST warn the user about the matching record.
- UC-001: Register a patient
  - Actors: Receptionist at the front desk
  - Goal: The receptionist registers a patient so the patient has one record.
  - Preconditions: The receptionist is signed in and the patient has no record yet.
  - Main flow:
    1. The receptionist opens patient registration.
    2. The receptionist enters the patient's details.
    3. The receptionist submits the registration.
    4. The System checks that the required details are present.
    5. The System checks for an existing record that matches the patient.
    6. The System creates the patient record and confirms the registration.
  - Exceptions and alternatives:
    - 4a. The registration is rejected because required details are missing; the System rejects it and the receptionist completes the details.
    - 5a. The System warns that the patient matches an existing record; the receptionist opens the existing record instead or confirms the patient is new.
  - Outcome: The patient has one record holding all their details.
  - Covers: FR-001, FR-002, FR-003, FR-004
- CR-017: Complete client security review [hc:A-CON-05 | healthcare@0.1.0 | MANDATORY]: System MUST NOT process real patient data until the client security review is completed and the completed questionnaire is captured. Evidence required: questionnaire
- CR-018: Classify PHI [hc:A-PHI-01 | healthcare@0.1.0 | MANDATORY]: System MUST maintain a classification sheet that classifies each PHI element it handles, including patient details, treatment history, prescriptions, and billing and payment data. Evidence required: classification sheet
- CR-020: Review patient-facing use [hc:A-PHI-07 | healthcare@0.1.0 | MANDATORY]: System MUST record an applicability decision stating that patient-facing workflows (registration, booking, reminders, viewing records) expose patient data or actions, and which data and actions each exposes. Evidence required: applicability decision

### EP-003: Shared appointment booking calendar

**Business Value**: Replaces the paper diary so each slot is given out once and every appointment is recorded in one place.

**Description**: One shared calendar tied to each dentist's availability, where receptionists book, move and cancel appointments and a slot is never double-booked. Dentists set availability and are warned when a change would remove a booked slot.

**Priority**: Critical

**Mapped Requirements**: FR-005, FR-006, FR-007, FR-008, FR-009, FR-010, FR-011, UC-002, UC-003, UC-004

**UI Impact**: Not stated in the source.

**Screen References**: N/A

**Key Deliverables**:
- Booking of an appointment in an open dentist slot
- Move and cancel with the previous slot released
- Rejection of any booking or change to a taken or closed slot
- Dentist availability entry with warning when an appointment would be affected
- Display of a dentist's bookable times to staff and patients

**Dependent EPICs**: EP-002, EP-001, EP-DATA

- EP-002: A booking needs an existing patient record.
- EP-001: Receptionist and dentist functions need role-based sign-in.
- EP-DATA: Slots and appointments must be stored once and consistently.

**Requirement Details**:
- FR-005: Record the appointment for that patient in that slot
  - a booking is confirmed for a patient in an open dentist slot: System MUST record the appointment for that patient in that slot
- FR-006: Move the appointment to the new slot and release the previous slot
  - a change of an existing appointment to another open slot is confirmed: System MUST move the appointment to the new slot and release the previous slot
- FR-007: Cancel the appointment and make its slot open again
  - an appointment is cancelled: System MUST cancel the appointment and make its slot open again
- FR-008: Reject the booking or change so that no slot is double-booked
  - a booking or change targets a slot that is already taken or is not open: System MUST reject the booking or change so that no slot is double-booked
- FR-009: Save those times as the dentist's availability
  - a dentist submits the times they can be booked: System MUST save those times as the dentist's availability
- FR-010: Show that dentist's bookable times
  - staff or a patient views a dentist's availability: System MUST show that dentist's bookable times
- FR-011: Warn the dentist about the affected appointment
  - a dentist saves new availability that would remove a slot already holding an appointment: System MUST warn the dentist about the affected appointment
- UC-002: Book an appointment
  - Actors: Receptionist at the front desk
  - Goal: Book an appointment for a patient in an open slot of a dentist.
  - Preconditions: The patient has a record and the dentist has open slots.
  - Main flow:
    1. The Receptionist at the front desk selects the dentist.
    2. The System shows the dentist's bookable times.
    3. The Receptionist selects an open slot for the patient.
    4. The Receptionist confirms the booking.
    5. The System records the appointment once and marks the slot as taken.
  - Exceptions and alternatives:
    - 3a. The selected slot is taken or not open
      - The System rejects the selection and the Receptionist chooses another slot.
    - 4a. The slot is taken before confirmation
      - The System rejects the booking as a double-booking.
  - Outcome: The appointment is recorded once and the slot is taken.
  - Covers: FR-005, FR-008, FR-010
- UC-003: Change or cancel an appointment
  - Actors: Receptionist at the front desk
  - Goal: Move an appointment to another open slot or cancel it.
  - Preconditions: An appointment exists for the patient.
  - Main flow:
    1. The Receptionist at the front desk opens the patient's appointment.
    2. The Receptionist chooses to move or cancel it.
    3. The System shows open slots when a move is chosen.
    4. The Receptionist selects a new open slot and confirms, or confirms the cancellation.
    5. The System saves the change and releases the previous slot.
  - Exceptions and alternatives:
    - 4a. The new slot is taken or not open
      - The System rejects the change and keeps the original appointment.
  - Outcome: The appointment is at the new slot or cancelled, and the old slot is open.
  - Covers: FR-006, FR-007, FR-008
- UC-004: Set dentist availability
  - Actors: Dentist
  - Goal: Set the times the dentist can be booked.
  - Preconditions: The Dentist is signed in.
  - Main flow:
    1. The Dentist opens their availability.
    2. The Dentist enters the times they can be booked.
    3. The Dentist saves the availability.
    4. The System stores it and shows the bookable times.
  - Exceptions and alternatives:
    - 3a. The new availability would remove a slot that holds an appointment
      - The System warns the Dentist and the Dentist revises the times.
    - 3b. The entered times are invalid or overlap each other
      - The System rejects the save, keeps the previous availability and the Dentist corrects the times.
  - Outcome: The dentist's bookable times are saved and visible.
  - Covers: FR-009, FR-011, FR-010

### EP-004: Treatment history and prescriptions

**Business Value**: Treatments and prescriptions are kept in the patient's record with an accountable dentist.

**Description**: Dentists review a patient's treatment history, add treatments, and write, save and print prescriptions, with rejection of incomplete entries and a kept prescription when printing fails. Covers accountable approval, prohibited uses, clinical review, terminology and retention for these records, plus the AI-related compliance items that bear on prescriptions, treatments and reminders.

**Priority**: High

**Mapped Requirements**: FR-017, FR-018, FR-019, FR-020, FR-021, FR-022, FR-023, UC-006, UC-007, UC-008, CR-001, CR-002, CR-003, CR-004, CR-005, CR-006, CR-007, CR-008, CR-009, CR-013, CR-025, CR-026, CR-028, CR-029

**UI Impact**: Not stated in the source.

**Screen References**: N/A

**Key Deliverables**:
- Treatment history view with empty and unavailable cases
- Treatment entry saved with rejection of incomplete details
- Prescription saved, with rejection of incomplete details
- Prescription printing that keeps the saved prescription on failure
- Dentist approval and prohibited-use statements, clinical reviewer and code-set register
- Intended-use, evaluation, cost and value records for any AI capability

**Dependent EPICs**: EP-002, EP-001

- EP-002: Treatments and prescriptions are written in a patient's record.
- EP-001: Only dentists may write treatments and prescriptions.

**Requirement Details**:
- FR-017: Show the treatments the patient has received to the dentist
  - a dentist opens a patient's treatment history: System MUST show the treatments the patient has received to the dentist
- FR-018: Save the treatment in that patient's history
  - a dentist adds a treatment to a patient's history: System MUST save the treatment in that patient's history
- FR-019: Reject the treatment entry
  - a treatment entry lacks the required details: System MUST reject the treatment entry
- FR-020: Save the prescription in the app
  - a dentist writes a prescription for a patient: System MUST save the prescription in the app
- FR-021: Reject the prescription
  - a prescription lacks the required details: System MUST reject the prescription
- FR-022: Print the prescription
  - a dentist requests printing of a saved prescription: System MUST print the prescription
- FR-023: Keep the prescription saved and tell the dentist that printing failed
  - printing a saved prescription fails: System MUST keep the prescription saved and tell the dentist that printing failed
- UC-006: Review a patient's treatment history
  - Actors: Dentist
  - Goal: The dentist reviews the treatments a patient has received.
  - Preconditions: The dentist is signed in and the patient has a record.
  - Main flow:
    1. The dentist opens the patient's record.
    2. The dentist opens the treatment history.
    3. The System shows the patient's past treatments to the dentist.
  - Exceptions and alternatives:
    - 3a. The patient has no treatment history
      - The System tells the dentist that no treatments are recorded.
    - 2a. The System cannot retrieve the treatment history
      - The System tells the dentist that the history cannot be shown and displays no treatments.
  - Outcome: The patient's treatment history has been shown to the dentist and is unchanged.
  - Covers: FR-017
- UC-007: Record a treatment
  - Actors: Dentist
  - Goal: The dentist records a treatment in the patient's history.
  - Preconditions: The dentist is signed in and the patient has a record.
  - Main flow:
    1. The dentist opens the patient's treatment history.
    2. The dentist chooses to add a treatment.
    3. The dentist enters the treatment details.
    4. The dentist submits the treatment.
    5. The System saves the treatment in the patient's history.
    6. The System shows the updated history including the new treatment.
  - Exceptions and alternatives:
    - 4a. The treatment details are incomplete
      - The System rejects the entry and the dentist must complete the details.
  - Outcome: The treatment is part of the patient's history.
  - Covers: FR-018, FR-019, FR-017
- UC-008: Issue a prescription
  - Actors: Dentist
  - Goal: The dentist writes a prescription and prints it for the patient.
  - Preconditions: The dentist is signed in and the patient has a record.
  - Main flow:
    1. The dentist opens the patient's record.
    2. The dentist chooses to write a prescription.
    3. The dentist enters the prescription details.
    4. The dentist submits the prescription.
    5. The System saves the prescription.
    6. The dentist requests printing of the prescription.
    7. The System prints the prescription.
  - Exceptions and alternatives:
    - 4a. The prescription details are incomplete
      - The System rejects the prescription.
    - 7a. Printing fails
      - The System keeps the prescription saved and tells the dentist that printing failed.
  - Outcome: The prescription is saved in the patient's record and has been printed.
  - Covers: FR-020, FR-021, FR-022, FR-023
- CR-001: Agree acceptance thresholds [ai:E-DEF-01 | agentic-ai@0.1.0 | MANDATORY]: Where any AI capability is enabled in the dental clinic application, System MUST NOT release that capability until signed evaluation criteria state quantitative acceptance thresholds for its output quality, and MUST record the sign-off. Evidence required: signed evaluation criteria
- CR-002: Weight errors by harm [ai:E-DEF-02 | agentic-ai@0.1.0 | MANDATORY]: Where any AI capability is enabled, System MUST have an outcome cost matrix that weights false positives, false negatives and failure modes by harm (for example a missed or wrongly sent appointment reminder, or an incorrect billing figure) before release. Evidence required: outcome cost matrix
- CR-003: Specify limits [ai:G-RAI-01 | agentic-ai@0.1.0 | MANDATORY]: Where any AI capability is enabled, System MUST have an intended-use card that states its operational boundaries and out-of-scope uses, including that it does not make diagnoses, prescribing decisions or billing decisions. Evidence required: intended-use card
- CR-004: Budget response time [ai:S-NFR-01 | agentic-ai@0.1.0 | MANDATORY]: Where any AI capability is enabled, System MUST have a measurable end-to-end latency objective for each AI response, stated in the specification and verifiable by test. Evidence required: latency objective
- CR-005: Compare manual cost [ai:T-EST-04 | agentic-ai@0.1.0 | MANDATORY]: Where any AI capability is enabled, System MUST have a cost comparison that sets the projected AI operating cost against the manual clinic process it replaces (for example manual reminder calls) before release. Evidence required: cost comparison
- CR-006: State expected value [ai:V-HAI-02 | agentic-ai@0.1.0 | MANDATORY]: Where any AI capability is enabled, System MUST have a documented statement of expected business value with quantified ROI assumptions, reviewed by the owner before release. Evidence required: ROI assumptions
- CR-007: Keep people accountable [hcgr:GR-AI-02 | agentic-ai@0.1.0 | BLOCK_GUARDRAIL]: Where an AI output would affect a prescription, treatment record or bill, System MUST require a named authenticated Dentist or Administrator to approve it before it is saved, and MUST record the approver and decision. Evidence required: decision approval flow
- CR-008: List protected attributes [hcgr:GR-AI-04 | agentic-ai@0.1.0 | WARN_GUARDRAIL]: System MUST have an input declaration that lists each protected attribute (for example age, sex, ethnicity, disability) present in any AI model input, or states explicitly that there are none. Evidence required: input declaration including none
- CR-009: Document overrides [bfgr:GR-MRM-01 | bfsi@0.1.0 | WARN_GUARDRAIL]: When a user overrides or discards an AI recommendation, System MUST record an override event with the user, time, the recommendation and the reason, according to defined override event criteria. Evidence required: override event criteria
- CR-013: Measure unequal outcomes [bfsi:MRM-04 | bfsi@0.1.0 | MANDATORY]: Where an AI model influences an outcome for patients, System MUST measure outcome differences across protected groups and compare them to defined validation thresholds before release and at each review. Evidence required: validation thresholds
- CR-025: Bound intended use [hc:C-RSK-01 | healthcare@0.1.0 | MANDATORY]: System MUST state prohibited uses, including that it must not diagnose conditions, choose treatments or prescribe medication without a Dentist's decision. Evidence required: prohibited uses
- CR-026: Screen clinical decision support [hc:C-RSK-03 | healthcare@0.1.0 | MANDATORY]: System MUST record an FDA CDS and ACA Section 1557 determination for any US workflow that offers clinical decision support, such as treatment or prescription suggestions. Evidence required: FDA CDS and ACA 1557 determination
- CR-028: Assign domain reviewer [hc:C-RSK-06 | healthcare@0.1.0 | MANDATORY]: System MUST have a named qualified clinical domain reviewer (SME) with a defined review remit covering treatment and prescription content. Evidence required: named SME and review remit
- CR-029: Version terminology [hc:D-TRM-01 | healthcare@0.1.0 | MANDATORY]: System MUST keep a code-set register that names and versions every clinical terminology system used for treatments and prescriptions. Evidence required: code-set register

### EP-005: Billing and payment tracking

**Business Value**: The clinic can bill treatments and see what has been paid, with a trustworthy financial trail.

**Description**: Create bills for a patient's treatments, record payments against bills and track which are paid, rejecting bills with no treatment and payments above the remaining balance. Adds audit history, reconciliation, maker-checker separation and change ledger for financial records.

**Priority**: High

**Mapped Requirements**: FR-024, FR-025, FR-026, FR-027, FR-028, UC-009, UC-010, CR-010, CR-011, CR-012, CR-014, CR-015, CR-031

**UI Impact**: Not stated in the source.

**Screen References**: N/A

**Key Deliverables**:
- Bill creation for selected treatments, shown as unpaid
- Payment recording with paid or unpaid status
- Rejection of bills with no treatment and of overpayments
- Append-only audit history and change ledger for bills and payments
- Reconciliation exceptions flagged for Administrator review
- Maker-checker approval separation, and reason codes where an AI model assists a billing or payment outcome

**Dependent EPICs**: EP-004, EP-001

- EP-004: Bills are created for recorded treatments.
- EP-001: Billing actions need authenticated individual actors and roles.

**Requirement Details**:
- FR-024: Create the bill for the treatments of that patient
  - a bill is created for a patient: System MUST create the bill for the treatments of that patient
- FR-025: Record the payment against that bill
  - a payment is received for a bill: System MUST record the payment against that bill
- FR-026: Record which bills have been paid
  - System MUST record which bills have been paid
- FR-027: Reject the bill
  - a bill is submitted with no treatment attached: System MUST reject the bill
- FR-028: Reject the payment
  - a payment amount is above the remaining balance of the bill: System MUST reject the payment
- UC-009: Bill a treatment
  - Actors: Receptionist at the front desk
  - Goal: The receptionist creates a bill for a patient's treatments.
  - Preconditions: The receptionist is signed in and the patient has at least one recorded treatment.
  - Main flow:
    1. The receptionist opens the patient's record.
    2. The receptionist chooses to create a bill.
    3. The receptionist selects the treatments to bill.
    4. The system creates the bill for those treatments.
    5. The system shows the bill as unpaid.
  - Exceptions and alternatives:
    - 3a. No treatment is selected
      - The system rejects the bill and tells the receptionist a treatment is required.
  - Outcome: A bill with at least one treatment exists and is shown as unpaid.
  - Covers: FR-024, FR-027, FR-026
- UC-010: Record a payment
  - Actors: Receptionist at the front desk
  - Goal: The receptionist records a payment against a bill.
  - Preconditions: The receptionist is signed in and an unpaid bill exists.
  - Main flow:
    1. The receptionist opens the bill.
    2. The receptionist enters the payment amount.
    3. The system checks the amount against the bill balance.
    4. The system records the payment against the bill.
    5. The system shows whether the bill is paid or unpaid.
  - Exceptions and alternatives:
    - 3a. The amount is invalid, such as above the balance
      - The system rejects the payment and leaves the bill unchanged.
  - Outcome: The payment is recorded and the bill status reflects it.
  - Covers: FR-025, FR-028, FR-026
- CR-010: Protect audit history [bfsi:AUD-01 | bfsi@0.1.0 | MANDATORY]: System MUST record every bill creation and payment event in an append-only audit history that no role, including Administrator, can alter or delete. Evidence required: immutable event specification
- CR-011: Reconcile transactions [bfsi:AUD-02 | bfsi@0.1.0 | MANDATORY]: When a payment is recorded, System MUST reconcile it against its bill, and if the amounts do not match or no bill exists, System MUST flag the transaction as an exception for Administrator review. Evidence required: exception criteria
- CR-012: Explain decisions [bfsi:MRM-03 | bfsi@0.1.0 | MANDATORY]: Where an AI model assists a billing or payment outcome, System MUST show the user the reason codes for that outcome, drawn from defined reason code criteria. Evidence required: reason code criteria
- CR-014: Separate approval duties [bfsi:SOX-01 | bfsi@0.1.0 | MANDATORY]: System MUST follow a maker-checker matrix under which the user who creates a bill, or changes a bill or payment record, is not the user who approves it. Evidence required: maker-checker matrix
- CR-015: Retain financial changes [bfsi:SOX-02 | bfsi@0.1.0 | MANDATORY]: When a bill, payment or financial configuration record is created or changed, System MUST retain the complete change history, with prior value, new value, actor and time, in a change ledger. Evidence required: change ledger requirements
- CR-031: Identify approvers [hcgr:GR-IAM-01 | healthcare@0.1.0 | BLOCK_GUARDRAIL]: When a user performs a regulated action (issuing a prescription, recording a treatment, billing, recording a payment), System MUST require an authenticated individual actor and MUST record that actor as the accountable approver. Evidence required: authenticated actor requirement

### EP-006: Appointment reminders

**Business Value**: Patients are reminded of their visits, which reduces missed appointments.

**Description**: Remind patients of upcoming appointments, skip and flag reminders when no contact detail exists, record and show failed deliveries to the receptionist, and send none for cancelled or moved appointments. Includes the limits on disclosed fields and on PHI use in reminders.

**Priority**: Medium

**Mapped Requirements**: FR-012, FR-013, FR-014, FR-015, FR-016, UC-005, CR-021, CR-032

**UI Impact**: Not stated in the source.

**Screen References**: N/A

**Key Deliverables**:
- Reminder sent for an upcoming appointment
- Skip and flag to receptionist when contact detail is missing
- Failure recording and display to the receptionist
- No reminder for cancelled or moved appointments
- Reviewed disclosure field list and restrictions register for reminders

**Dependent EPICs**: EP-003, EP-002

- EP-003: Reminders are driven by booked, cancelled and moved appointments.
- EP-002: Reminders need patient contact details.

**Requirement Details**:
- FR-012: Send the patient a reminder of that appointment
  - a patient has an upcoming appointment: System MUST send the patient a reminder of that appointment.
- FR-013: Deliver the reminder through SMS, email, or both, as the owner chose
  - a reminder is sent: System MUST deliver the reminder through SMS, email, or both, as the owner chose.
- FR-014: Skip the reminder and flag it to the receptionist
  - the patient has no contact detail for the reminder channel: System MUST skip the reminder and flag it to the receptionist.
- FR-015: Record the failure and show it to the receptionist
  - a reminder delivery fails: System MUST record the failure and show it to the receptionist.
- FR-016: Not send a reminder for the original appointment
  - an appointment has been cancelled or moved: System MUST not send a reminder for the original appointment.
- UC-005: Remind a patient of an upcoming appointment
  - Actors: Patient, Receptionist at the front desk
  - Goal: The patient is reminded of an upcoming appointment.
  - Preconditions: An appointment is booked and upcoming, and the patient has a record with contact details.
  - Main flow:
    1. The System finds an appointment that is upcoming and due a reminder.
    2. The System checks that the appointment is not cancelled or moved.
    3. The System checks the patient's contact detail for the chosen channel.
    4. The System sends the reminder by SMS, email, or both.
    5. The Patient receives the reminder.
    6. The System records the reminder as delivered.
  - Exceptions and alternatives:
    - 2a. The appointment is cancelled or moved
      - The System does not send a reminder.
    - 3a. The patient has no contact detail for the channel
      - The System skips the reminder and flags it to the Receptionist at the front desk.
    - 4a. Delivery fails
      - The System records the failure and shows it to the Receptionist at the front desk.
  - Outcome: The reminder is recorded as delivered, skipped or failed, and any skipped or failed reminder is visible to the receptionist.
  - Covers: FR-012, FR-013, FR-014, FR-015, FR-016
- CR-021: Screen Part 2, research and marketing [hc:A-PHI-08 | healthcare@0.1.0 | MANDATORY]: System MUST keep a restrictions register that records the screening of US PHI workflows for 42 CFR Part 2, research and marketing limits, and MUST NOT use PHI for research or marketing, including in reminders, unless the register records a permitted basis. Evidence required: restrictions register
- CR-032: Minimize disclosed fields [hcgr:GR-PHI-03 | healthcare@0.1.0 | WARN_GUARDRAIL]: When patient data is disclosed outside the system (for example printed prescriptions or reminders), System MUST disclose only fields on a reviewed disclosure field list, and MUST remove all other fields. Evidence required: Reviewed disclosure field list

### EP-007: Administrative dashboard

**Business Value**: Lets the clinic see activity and check that double-booking is falling.

**Description**: Give the Administrator a summary of clinic activity and a list of double-booked slots, and say when a figure is unavailable instead of showing a wrong value.

**Priority**: Medium

**Mapped Requirements**: FR-029, FR-030, FR-031, UC-011, CR-027

**UI Impact**: Not stated in the source.

**Screen References**: N/A

**Key Deliverables**:
- Summary of clinic activity
- List of double-booked slots
- Unavailable-figure message in place of a wrong value
- Approved business KPI for clinical or coverage outcomes

**Dependent EPICs**: EP-003, EP-001

- EP-003: The dashboard reports on appointments and double-booked slots.
- EP-001: Only the Administrator role may open it.

**Requirement Details**:
- FR-029: Show a summary of clinic activity
  - the Administrator opens the administrative dashboard: System MUST show a summary of clinic activity
- FR-030: List the double-booked slots
  - the Administrator opens the administrative dashboard: System MUST list the double-booked slots
- FR-031: Tell the Administrator that the figure is unavailable instead of…
  - a summary figure on the dashboard cannot be loaded: System MUST tell the Administrator that the figure is unavailable instead of showing a wrong value
- UC-011: Review clinic activity on the administrative dashboard
  - Actors: Administrator
  - Goal: The Administrator reviews clinic activity and spots double-booked slots.
  - Preconditions: The Administrator is signed in and holds the administrator role.
  - Main flow:
    1. The Administrator opens the administrative dashboard.
    2. The System shows a summary of clinic activity.
    3. The System lists the double-booked slots.
    4. The Administrator reviews the summary and the double-booked slots.
  - Exceptions and alternatives:
    - 2a. A summary figure cannot be loaded
      - The System tells the Administrator that the figure is unavailable and shows no value for it.
    - 3a. The double-booked slots cannot be loaded
      - The System tells the Administrator that the list is unavailable.
  - Outcome: The Administrator has seen the current clinic activity summary, or has been told which figures are unavailable.
  - Covers: FR-029, FR-030, FR-031
- CR-027: Agree clinical outcomes [hc:C-RSK-05 | healthcare@0.1.0 | MANDATORY]: System MUST have an approved business KPI that states target clinical or coverage outcomes, for example reduced missed appointments, with a named approver. Evidence required: approved business KPI

## Constraints and Assumptions

Context for the epics. None of these is scope.

- **Constraint C-001**: Appointments are tracked in a paper diary or wall calendar today, and the app must replace it with one shared booking calendar.
- **Constraint C-002**: Billing and payment tracking are required in the first release, as the owner answered.
- **Constraint C-003**: Every screen must work on a computer and on a phone
- **Constraint C-004**: Each role gets access to only what its role needs
- **Constraint C-005**: The paper diary and the app run side by side for a fixed number of weeks, then cut over on a set date.
- **Assumption A-001**: Prescriptions are in the first release. _Rationale: The owner's answer said prescriptions are written and printed in the app._
- **Assumption A-002**: Success target for double-booked slots: a monthly count in the app, compared with the paper-diary baseline. _Rationale: Success Criteria gives the measure, and the target is not yet confirmed._
- **Assumption A-003**: Open issue: the paper-diary baseline figure and the target value are undecided. The practice owner decides.
- **Assumption A-004**: Reminders go by SMS and email. _Rationale: The owner's answer lists both channels (block a-q-reminders-channel)._
- **Assumption A-005**: Open issue: the BRD does not decide the lead time for reminders. The practice owner decides.
- **Assumption A-006**: Open issue: the BRD does not decide which country's health-data privacy rules apply. The practice owner decides.
- **Assumption A-007**: Open issue: the BRD does not state the number of weeks of parallel running or the cutover date. The practice owner decides.
- **Assumption A-008**: Open issue: the BRD does not decide whether administrator access is limited to the dashboard. The practice owner decides.
- **Assumption A-009**: The administrative dashboard is in the first release. _Rationale: The owner confirmed only billing and payments, and the BRD scope lists the dashboard as in scope._

**Conflicts acknowledged at plan approval** (not resolved):

- A-005 may contradict FR-013: Open issue: the BRD does not decide the lead time for reminders. The practice owner decides.
- A-005 may contradict TR-010: Open issue: the BRD does not decide the lead time for reminders. The practice owner decides.
- A-007 may contradict CR-006: Open issue: the BRD does not state the number of weeks of parallel running or the cutover date. The practice owner decides.
- A-007 may contradict DR-011: Open issue: the BRD does not state the number of weeks of parallel running or the cutover date. The practice owner decides.
- A-007 may contradict TR-013: Open issue: the BRD does not state the number of weeks of parallel running or the cutover date. The practice owner decides.
- A-008 may contradict CR-019: Open issue: the BRD does not decide whether administrator access is limited to the dashboard. The practice owner decides.
- A-008 may contradict DR-008: Open issue: the BRD does not decide whether administrator access is limited to the dashboard. The practice owner decides.
- A-008 may contradict FR-029: Open issue: the BRD does not decide whether administrator access is limited to the dashboard. The practice owner decides.
- A-008 may contradict FR-030: Open issue: the BRD does not decide whether administrator access is limited to the dashboard. The practice owner decides.
- A-008 may contradict FR-034: Open issue: the BRD does not decide whether administrator access is limited to the dashboard. The practice owner decides.
- A-008 may contradict TR-017: Open issue: the BRD does not decide whether administrator access is limited to the dashboard. The practice owner decides.

## Backlog Refinement Required

| Requirement | Source | Why it is here | Statement |
|---|---|---|---|
| DR-010 | Design | Clarify before assigning to an epic | Keep patient, treatment, prescription, billing and reminder records for a retention period that the owner must confirm, including any legal minimum for clinical and financial records |
| Unnumbered | Spec | Decide whether this is a requirement | Part of the BRD could not be turned into requirements, so nothing from it is in the spec yet. Affected BRD sections: Dental Clinic Management Web Application, Description, Problems & Solutions, Problem 1: Double-booked or lost appointments, Key Features and 6 more. |
| Unnumbered | Spec | Decide whether this is a requirement | The spec section "Appointment reminders" did not pass its quality check: FR-013:F2: The owner's answer names SMS and email as channels. It does not say the owner chose one channel or either one; the item's 'SMS, email, or both, as the owner chose' is not shown. |
| Unnumbered | Spec | Decide whether this is a requirement | The BRD asks whether billing, payment tracking and the administrative dashboard are in the first release; the Practice owner must decide. |
| Unnumbered | Spec | Decide whether this is a requirement | The BRD does not say through which channel reminders reach patients or how far ahead; the Practice owner must decide. |
| Unnumbered | Spec | Decide whether this is a requirement | The BRD does not say which country's health-data privacy rules apply to patient records and prescriptions; the Practice owner must decide. |
| Unnumbered | Spec | Decide whether this is a requirement | The target and baseline figure are undecided; the Practice owner must decide them. |
| Unnumbered | Spec | Decide whether this is a requirement | The BRD's Out list is empty; the Practice owner must confirm whether any item, such as billing, payment tracking or the dashboard, waits for a later release. |
| Unnumbered | Spec | Decide whether this is a requirement | The BRD does not decide the reminder channel. The owner answer lists SMS (an SMS gateway) and email (an email touchpoint) without choosing one. The clinic owner must decide, and until then no external messaging system is listed as an actor. |
