# Requirements Specification

_Generated 2026-12-17T17:10:51Z_

## 1. Feature Goal

### 1.1 Summary

A web application for dentists, receptionists and patients that manages patient registration, appointments, treatment records, prescriptions and billing for a dental clinic. Appointments are held in one shared booking calendar tied to each dentist's availability, so a slot cannot be given out twice and every appointment is recorded in one place.

### 1.2 Current state

Today the clinic tracks appointments in a paper diary or wall calendar, where they get double-booked or lost.

## 2. Business Justification

### 2.1 Value and impact

- **Problem and who has it**: Appointments tracked in a paper diary or wall calendar get booked twice for the same slot or lost, and the receptionist at the front desk has to deal with the result. Dentists and patients whose visits are affected also suffer.
- **Business value and user impact**: One shared booking calendar tied to each dentist's availability means a double-booked slot cannot be given out and every appointment is recorded once.
- **Fit with existing work**: The app replaces the paper diary, and the two are to run side by side for a set period after go-live. The owner answered that the cutover is on a set date after a fixed number of weeks. Open issue: the BRD does not give the number of weeks or the cutover date; the Practice owner must decide.
- **Measurement notes**: Double-booked slots per month: measured by count of double-booked slots per month in the app, compared with the paper-diary baseline. Open issue: the BRD gives neither the baseline figure nor the target; the Practice owner must decide both.
- **Measurement notes**: Open issue: the BRD asks whether lost appointments should also be measured and how one is recorded; the Practice owner must decide.

### 2.2 Integrations

- **System actors**: Named in the actors section.

### 2.3 Problems solved

- **Receptionist at the front desk**
  - Book appointments without double-booking or losing them.
  - Key constraint: the receptionist works from one shared calendar and must deal with any double-booking that occurs.
- **Dentist**
  - See the patient's record, add treatments and write and print prescriptions after a treatment.
  - Key constraint: access limited to what the dentist role needs.
- **Patient**
  - Have appointments recorded correctly and receive reminders and a printed prescription.
  - Key constraint: access limited to what the patient role needs.
- **Administrator**
  - See a summary of clinic activity, including double-booked slots.
  - Key constraint: the BRD does not state one.
  - Open issue: the BRD asks whether other roles such as an administrator need access; the Practice owner must decide.
- **Practice owner**
  - Decide the open questions in the BRD.
  - Key constraint: none is stated in the BRD.

## 3. Feature Scope

### 3.1 User-visible behaviour

#### Scope summary

- The app lets the receptionist at the front desk, dentists, patients and administrators work in one place. The BRD lists these in scope: patient registration; appointment booking and dentist availability; appointment reminders; treatment history; prescriptions written and printed in the app; billing and payment tracking; the administrative dashboard; role-based access for dentists, receptionists and patients; responsive layouts for desktop and mobile; and the paper diary and app running side by side for a set period after go-live. Prescriptions are taken as in the first release because the owner's answer said they are written and printed in the app.

### 3.2 Core workflows

#### Patient registration

![Patient registration](diagrams/requirements-specification.spec/dgm-workflow-1.svg)

1. Register a patient

#### Appointment booking and availability

![Appointment booking and availability](diagrams/requirements-specification.spec/dgm-workflow-2.svg)

1. Book an appointment
2. Change or cancel an appointment
3. Set dentist availability

#### Appointment reminders

![Appointment reminders](diagrams/requirements-specification.spec/dgm-workflow-3.svg)

1. Remind a patient of an upcoming appointment

#### Treatment history and prescriptions

![Treatment history and prescriptions](diagrams/requirements-specification.spec/dgm-workflow-4.svg)

1. Review a patient's treatment history
2. Record a treatment
3. Issue a prescription

#### Billing and payment tracking

![Billing and payment tracking](diagrams/requirements-specification.spec/dgm-workflow-5.svg)

1. Bill a treatment
2. Record a payment

#### Administrative dashboard

![Administrative dashboard](diagrams/requirements-specification.spec/dgm-workflow-6.svg)

1. Review clinic activity on the administrative dashboard

#### Role-based access and responsive layout

![Role-based access and responsive layout](diagrams/requirements-specification.spec/dgm-workflow-7.svg)

1. Work in the app within a role

### 3.3 Success criteria

- A patient can be registered and their details kept in one record.
- A receptionist can book, change and cancel an appointment against a dentist's open slots, and the appointment is recorded once in the shared calendar and cannot be double-booked.
- A dentist can add a treatment and write a prescription in a patient's record and print it, and both are saved in the record.
- Bills can be created for treatments and marked as paid.
- The administrative dashboard shows a summary of clinic activity, including double-booked slots.
- Each role reaches only what its role needs, and every screen works on a computer and on a phone.
- Double-booked slots per month in the app fall compared with the paper-diary baseline.

### 3.4 Out of scope

- The BRD lists no items as out of scope.

## 4. Functional Requirements

### 4.1 Requirements summary

| ID | Requirement | AI tag |
| --- | --- | --- |
| FR-001 | Create a record for that patient | DETERMINISTIC |
| FR-002 | Keep all of a patient's details in one record | DETERMINISTIC |
| FR-003 | Reject the registration | DETERMINISTIC |
| FR-004 | Warn the user about the matching record | DETERMINISTIC |
| FR-005 | Record the appointment for that patient in that slot | DETERMINISTIC |
| FR-006 | Move the appointment to the new slot and release the previous slot | DETERMINISTIC |
| FR-007 | Cancel the appointment and make its slot open again | DETERMINISTIC |
| FR-008 | Reject the booking or change so that no slot is double-booked | DETERMINISTIC |
| FR-009 | Save those times as the dentist's availability | DETERMINISTIC |
| FR-010 | Show that dentist's bookable times | DETERMINISTIC |
| FR-011 | Warn the dentist about the affected appointment | DETERMINISTIC |
| FR-012 | Send the patient a reminder of that appointment | DETERMINISTIC |
| FR-013 | Deliver the reminder through SMS, email, or both, as the owner chose | DETERMINISTIC |
| FR-014 | Skip the reminder and flag it to the receptionist | DETERMINISTIC |
| FR-015 | Record the failure and show it to the receptionist | DETERMINISTIC |
| FR-016 | Not send a reminder for the original appointment | DETERMINISTIC |
| FR-017 | Show the treatments the patient has received to the dentist | DETERMINISTIC |
| FR-018 | Save the treatment in that patient's history | DETERMINISTIC |
| FR-019 | Reject the treatment entry | DETERMINISTIC |
| FR-020 | Save the prescription in the app | DETERMINISTIC |
| FR-021 | Reject the prescription | DETERMINISTIC |
| FR-022 | Print the prescription | DETERMINISTIC |
| FR-023 | Keep the prescription saved and tell the dentist that printing failed | DETERMINISTIC |
| FR-024 | Create the bill for the treatments of that patient | DETERMINISTIC |
| FR-025 | Record the payment against that bill | DETERMINISTIC |
| FR-026 | Record which bills have been paid | DETERMINISTIC |
| FR-027 | Reject the bill | DETERMINISTIC |
| FR-028 | Reject the payment | DETERMINISTIC |
| FR-029 | Show a summary of clinic activity | DETERMINISTIC |
| FR-030 | List the double-booked slots | DETERMINISTIC |
| FR-031 | Tell the Administrator that the figure is unavailable instead of… | DETERMINISTIC |
| FR-032 | Limit each role to the functions and data its role needs | DETERMINISTIC |
| FR-033 | Refuse the attempt and tell the user it is refused | DETERMINISTIC |
| FR-034 | Provide an Administrator role with access to the administrative… | DETERMINISTIC |
| FR-035 | Present every screen in a layout usable on both a computer and a phone | DETERMINISTIC |

### 4.2 Patient registration

#### FR-001: Create a record for that patient

- **AI tag**: DETERMINISTIC
- **Priority**: MUST
- **Basis**: The BRD lists patient registration as registering a patient and keeping their details in one record
- **Obligations**:
  - **FR-001.B1** [INPUT] When a new patient is registered, System MUST create a record for that patient. _Evidence: BRD Key Features (b0010)_

#### FR-002: Keep all of a patient's details in one record

- **AI tag**: DETERMINISTIC
- **Priority**: MUST
- **Basis**: The BRD says patient details are kept in one record
- **Obligations**:
  - **FR-002.B1** [INPUT] System MUST keep all of a patient's details in one record. _Evidence: BRD Key Features (b0010)_

#### FR-003: Reject the registration

- **AI tag**: DETERMINISTIC
- **Priority**: MUST
- **Basis**: Registering a patient with a single complete record implies incomplete registrations are refused, but the BRD does not state this or name the required details. Confirmed by the product owner during the inferred review (block o-FR-003)
- **Obligations**:
  - **FR-003.B1** [INFERRED] When a registration lacks the required details, System MUST reject the registration. _Evidence: BRD Key Features (b0010)_

#### FR-004: Warn the user about the matching record

- **AI tag**: DETERMINISTIC
- **Priority**: SHOULD
- **Basis**: Keeping each patient's details in one record implies duplicates should be flagged, though the BRD does not ask for a warning. Confirmed by the product owner during the inferred review (block o-FR-004)
- **Obligations**:
  - **FR-004.B1** [INFERRED] When a new patient matches an existing record, System MUST warn the user about the matching record. _Evidence: BRD Key Features (b0010)_

### 4.3 Appointment booking and availability

#### FR-005: Record the appointment for that patient in that slot

- **AI tag**: DETERMINISTIC
- **Priority**: MUST
- **Basis**: The BRD says appointments are booked against a dentist's open slots
- **Obligations**:
  - **FR-005.B1** [INPUT] When a booking is confirmed for a patient in an open dentist slot, System MUST record the appointment for that patient in that slot _Evidence: BRD Key Features (b0011)_

#### FR-006: Move the appointment to the new slot and release the previous slot

- **AI tag**: DETERMINISTIC
- **Priority**: MUST
- **Basis**: The BRD says appointments can be changed against a dentist's open slots
- **Obligations**:
  - **FR-006.B1** [INPUT] When a change of an existing appointment to another open slot is confirmed, System MUST move the appointment to the new slot and release the previous slot _Evidence: BRD Key Features (b0011)_

#### FR-007: Cancel the appointment and make its slot open again

- **AI tag**: DETERMINISTIC
- **Priority**: MUST
- **Basis**: The BRD says appointments can be cancelled against a dentist's open slots
- **Obligations**:
  - **FR-007.B1** [INPUT] When an appointment is cancelled, System MUST cancel the appointment and make its slot open again _Evidence: BRD Key Features (b0011)_

#### FR-008: Reject the booking or change so that no slot is double-booked

- **AI tag**: DETERMINISTIC
- **Priority**: MUST
- **Basis**: Booking and changing are against open slots, and the BRD defines a double-booked slot as one given out twice for the same time
- **Obligations**:
  - **FR-008.B1** [INPUT] When a booking or change targets a slot that is already taken or is not open, System MUST reject the booking or change so that no slot is double-booked _Evidence: BRD Key Features (b0011)_

#### FR-009: Save those times as the dentist's availability

- **AI tag**: DETERMINISTIC
- **Priority**: MUST
- **Basis**: The BRD says the clinic can set when each dentist can be booked
- **Obligations**:
  - **FR-009.B1** [INPUT] When a dentist submits the times they can be booked, System MUST save those times as the dentist's availability _Evidence: BRD Key Features (b0012)_

#### FR-010: Show that dentist's bookable times

- **AI tag**: DETERMINISTIC
- **Priority**: MUST
- **Basis**: The BRD says the clinic can view when each dentist can be booked
- **Obligations**:
  - **FR-010.B1** [INPUT] When staff or a patient views a dentist's availability, System MUST show that dentist's bookable times _Evidence: BRD Key Features (b0012)_

#### FR-011: Warn the dentist about the affected appointment

- **AI tag**: DETERMINISTIC
- **Priority**: SHOULD
- **Basis**: Changing availability can clash with booked slots, which the BRD wants to avoid; the BRD is silent on this case. Confirmed by the product owner during the inferred review (block o-FR-011)
- **Obligations**:
  - **FR-011.B1** [INFERRED] When a dentist saves new availability that would remove a slot already holding an appointment, System MUST warn the dentist about the affected appointment _Evidence: BRD Key Features (b0012)_

### 4.4 Appointment reminders

#### FR-012: Send the patient a reminder of that appointment

- **AI tag**: DETERMINISTIC
- **Priority**: MUST
- **Basis**: The BRD lists reminding patients of their upcoming appointments as a key feature
- **Obligations**:
  - **FR-012.B1** [INPUT] When a patient has an upcoming appointment, System MUST send the patient a reminder of that appointment. _Evidence: BRD Key Features (b0013)_

#### FR-013: Deliver the reminder through SMS, email, or both, as the owner chose

- **AI tag**: DETERMINISTIC
- **Priority**: MUST
- **Basis**: The owner answered that reminders go through SMS and email
- **Obligations**:
  - **FR-013.B1** [INPUT] When a reminder is sent, System MUST deliver the reminder through SMS, email, or both, as the owner chose. _Evidence: BRD Owner answers (a-q-reminders-channel)_

#### FR-014: Skip the reminder and flag it to the receptionist

- **AI tag**: DETERMINISTIC
- **Priority**: SHOULD
- **Basis**: A reminder cannot be delivered without a contact detail, so skipping and flagging follows from the reminder feature. Confirmed by the product owner during the inferred review (block o-FR-014)
- **Obligations**:
  - **FR-014.B1** [INFERRED] When the patient has no contact detail for the reminder channel, System MUST skip the reminder and flag it to the receptionist. _Evidence: BRD Key Features (b0013)_

#### FR-015: Record the failure and show it to the receptionist

- **AI tag**: DETERMINISTIC
- **Priority**: SHOULD
- **Basis**: Reminders are sent to patients and delivery can fail, so the failure must be visible to staff handling appointments; the BRD is silent on it. Confirmed by the product owner during the inferred review (block o-FR-015)
- **Obligations**:
  - **FR-015.B1** [INFERRED] When a reminder delivery fails, System MUST record the failure and show it to the receptionist. _Evidence: BRD Key Features (b0013)_

#### FR-016: Not send a reminder for the original appointment

- **AI tag**: DETERMINISTIC
- **Priority**: SHOULD
- **Basis**: The reminder is for an upcoming appointment, and a cancelled or moved one is no longer upcoming. Confirmed by the product owner during the inferred review (block o-FR-016)
- **Obligations**:
  - **FR-016.B1** [INFERRED] When an appointment has been cancelled or moved, System MUST not send a reminder for the original appointment. _Evidence: BRD Key Features (b0013)_

### 4.5 Treatment history and prescriptions

#### FR-017: Show the treatments the patient has received to the dentist

- **AI tag**: DETERMINISTIC
- **Priority**: MUST
- **Basis**: The BRD lists viewing the treatments a patient has received as a feature
- **Obligations**:
  - **FR-017.B1** [INPUT] When a dentist opens a patient's treatment history, System MUST show the treatments the patient has received to the dentist _Evidence: BRD Key Features (b0014)_

#### FR-018: Save the treatment in that patient's history

- **AI tag**: DETERMINISTIC
- **Priority**: MUST
- **Basis**: The BRD lists adding the treatments a patient has received as a feature
- **Obligations**:
  - **FR-018.B1** [INPUT] When a dentist adds a treatment to a patient's history, System MUST save the treatment in that patient's history _Evidence: BRD Key Features (b0014)_

#### FR-019: Reject the treatment entry

- **AI tag**: DETERMINISTIC
- **Priority**: MUST
- **Basis**: Adding treatments to a record implies the entry must be complete, but the BRD names no required details. Confirmed by the product owner during the inferred review (block o-FR-019)
- **Obligations**:
  - **FR-019.B1** [INFERRED] When a treatment entry lacks the required details, System MUST reject the treatment entry _Evidence: BRD Key Features (b0014)_

#### FR-020: Save the prescription in the app

- **AI tag**: DETERMINISTIC
- **Priority**: MUST
- **Basis**: The BRD says a prescription is written in the app
- **Obligations**:
  - **FR-020.B1** [INPUT] When a dentist writes a prescription for a patient, System MUST save the prescription in the app _Evidence: BRD Key Features (b0015)_

#### FR-021: Reject the prescription

- **AI tag**: DETERMINISTIC
- **Priority**: MUST
- **Basis**: Writing a prescription implies it must be complete, but the BRD names no required details. Confirmed by the product owner during the inferred review (block o-FR-021)
- **Obligations**:
  - **FR-021.B1** [INFERRED] When a prescription lacks the required details, System MUST reject the prescription _Evidence: BRD Key Features (b0015)_

#### FR-022: Print the prescription

- **AI tag**: DETERMINISTIC
- **Priority**: MUST
- **Basis**: The BRD says a prescription is written in the app and printed
- **Obligations**:
  - **FR-022.B1** [INPUT] When a dentist requests printing of a saved prescription, System MUST print the prescription _Evidence: BRD Key Features (b0015)_

#### FR-023: Keep the prescription saved and tell the dentist that printing failed

- **AI tag**: DETERMINISTIC
- **Priority**: SHOULD
- **Basis**: Printing can fail, and the dentist needs to know the saved prescription is not lost; the BRD is silent. Confirmed by the product owner during the inferred review (block o-FR-023)
- **Obligations**:
  - **FR-023.B1** [INFERRED] When printing a saved prescription fails, System MUST keep the prescription saved and tell the dentist that printing failed _Evidence: BRD Key Features (b0015)_

### 4.6 Billing and payment tracking

#### FR-024: Create the bill for the treatments of that patient

- **AI tag**: DETERMINISTIC
- **Priority**: MUST
- **Basis**: The BRD lists creating bills for treatments as a key feature
- **Obligations**:
  - **FR-024.B1** [INPUT] When a bill is created for a patient, System MUST create the bill for the treatments of that patient _Evidence: BRD Key Features (b0016)_

#### FR-025: Record the payment against that bill

- **AI tag**: DETERMINISTIC
- **Priority**: MUST
- **Basis**: The BRD lists recording which bills have been paid as a key feature
- **Obligations**:
  - **FR-025.B1** [INPUT] When a payment is received for a bill, System MUST record the payment against that bill _Evidence: BRD Key Features (b0016)_

#### FR-026: Record which bills have been paid

- **AI tag**: DETERMINISTIC
- **Priority**: MUST
- **Basis**: The BRD requires recording which bills have been paid, which implies showing paid status
- **Obligations**:
  - **FR-026.B1** [INPUT] System MUST record which bills have been paid _Evidence: BRD Key Features (b0016)_

#### FR-027: Reject the bill

- **AI tag**: DETERMINISTIC
- **Priority**: MUST
- **Basis**: The BRD defines bills as being for treatments, so a bill without a treatment does not fit that definition. Confirmed by the product owner during the inferred review (block o-FR-027)
- **Obligations**:
  - **FR-027.B1** [INFERRED] When a bill is submitted with no treatment attached, System MUST reject the bill _Evidence: BRD Key Features (b0016)_

#### FR-028: Reject the payment

- **AI tag**: DETERMINISTIC
- **Priority**: MUST
- **Basis**: Accurate payment tracking against a bill requires refusing amounts the bill cannot take, though the BRD is silent on it. Confirmed by the product owner during the inferred review (block o-FR-028)
- **Obligations**:
  - **FR-028.B1** [INFERRED] When a payment amount is above the remaining balance of the bill, System MUST reject the payment _Evidence: BRD Key Features (b0016)_

### 4.7 Administrative dashboard

#### FR-029: Show a summary of clinic activity

- **AI tag**: DETERMINISTIC
- **Priority**: SHOULD
- **Basis**: The BRD lists an administrative dashboard that shows a summary of clinic activity
- **Obligations**:
  - **FR-029.B1** [INPUT] When the Administrator opens the administrative dashboard, System MUST show a summary of clinic activity _Evidence: BRD Key Features (b0017)_

#### FR-030: List the double-booked slots

- **AI tag**: DETERMINISTIC
- **Priority**: SHOULD
- **Basis**: The BRD says the dashboard summary includes double-booked slots
- **Obligations**:
  - **FR-030.B1** [INPUT] When the Administrator opens the administrative dashboard, System MUST list the double-booked slots _Evidence: BRD Key Features (b0017)_

#### FR-031: Tell the Administrator that the figure is unavailable instead of…

- **AI tag**: DETERMINISTIC
- **Priority**: SHOULD
- **Basis**: The BRD is silent on failures; a dashboard that shows wrong figures would defeat the summary the BRD asks for, so a failure notice follows from it. Confirmed by the product owner during the inferred review (block o-FR-031)
- **Obligations**:
  - **FR-031.B1** [INFERRED] When a summary figure on the dashboard cannot be loaded, System MUST tell the Administrator that the figure is unavailable instead of showing a wrong value _Evidence: BRD Key Features (b0017)_

### 4.8 Role-based access and responsive layout

#### FR-032: Limit each role to the functions and data its role needs

- **AI tag**: DETERMINISTIC
- **Priority**: MUST
- **Basis**: The BRD gives dentists, receptionists, patients and administrators access to only what their role needs
- **Obligations**:
  - **FR-032.B1** [INPUT] System MUST limit each role to the functions and data its role needs _Evidence: BRD Key Features (b0018)_

#### FR-033: Refuse the attempt and tell the user it is refused

- **AI tag**: DETERMINISTIC
- **Priority**: MUST
- **Basis**: The BRD limits each role to only what its role needs, so an attempt outside that access must be refused
- **Obligations**:
  - **FR-033.B1** [INPUT] When a user attempts a function or record outside the access of their role, System MUST refuse the attempt and tell the user it is refused _Evidence: BRD Key Features (b0018)_

#### FR-034: Provide an Administrator role with access to the administrative…

- **AI tag**: DETERMINISTIC
- **Priority**: MUST
- **Basis**: The owner answer adds an administrator actor for the dashboard, and the BRD lists the dashboard as a feature. Confirmed by the product owner during the inferred review (block o-FR-034)
- **Obligations**:
  - **FR-034.B1** [INFERRED] System MUST provide an Administrator role with access to the administrative dashboard _Evidence: BRD Owner answers (a-q-access-extra-roles, b0017)_

#### FR-035: Present every screen in a layout usable on both a computer and a phone

- **AI tag**: DETERMINISTIC
- **Priority**: SHOULD
- **Basis**: The BRD asks that every screen can be used comfortably on a computer or a phone
- **Obligations**:
  - **FR-035.B1** [INPUT] System MUST present every screen in a layout usable on both a computer and a phone _Evidence: BRD Key Features (b0019)_

## 5. Use Case Analysis

### 5.1 Actors & System Boundary

#### Primary actors

- **Dentist**: Sets and views their own availability, opens the patient's record, reviews the treatment history, adds the treatment performed, and writes and prints the prescription (blocks b0012, b0032 to b0038).
- **Patient**: Has a record in the app, receives appointment reminders and receives the printed prescription (blocks b0010, b0013, b0038).
- **Administrator**: Sees the administrative dashboard, including double-booked slots. The owner named this role in answer a-q-access-extra-roles (blocks b0017, a-q-access-extra-roles).
- **Receptionist at the front desk**

#### Secondary actors

- **Secondary actors**: None are named in the BRD.

#### System actors

- **System actors**: None are named in the BRD.

#### System boundary

**Includes**

- Receptionist at the front desk (primary actor): Books, changes and cancels appointments against a dentist's open slots, finds or registers the patient's record, and tells the patient the appointment is set.
- The Dental Clinic Management Web Application covers patient registration, appointment booking, dentist availability, appointment reminders, treatment history, prescriptions, billing and payment tracking, the administrative dashboard, role-based access, and desktop and mobile layouts (blocks b0003, b0010 to b0019).

_Evidence: BRD Journey 1 (b0022, b0029)_

### 5.2 System Context Diagram

![System context](diagrams/requirements-specification.spec/dgm-context.svg)

- **People**: Dentist, Patient, Administrator, Receptionist at the front desk, Secondary actors
- **External systems**: System actors

### 5.3 Use Case Specifications

#### 5.3.1 Patient registration

![Patient registration](diagrams/requirements-specification.spec/dgm-patient-registration.svg)

##### UC-001: Register a patient

- **Actors**: Receptionist at the front desk
- **Parent requirements**: FR-001, FR-002, FR-003, FR-004
- **Goal**: The receptionist registers a patient so the patient has one record.
- **Preconditions**: The receptionist is signed in and the patient has no record yet.
- **Success scenario**:
  1. The receptionist opens patient registration.
  2. The receptionist enters the patient's details.
  3. The receptionist submits the registration.
  4. The System checks that the required details are present.
     - **4a** (exception) The registration is rejected because required details are missing; the System rejects it and the receptionist completes the details.
  5. The System checks for an existing record that matches the patient.
     - **5a** (alternative) The System warns that the patient matches an existing record; the receptionist opens the existing record instead or confirms the patient is new.
  6. The System creates the patient record and confirms the registration.
- **Postconditions**: The patient has one record holding all their details.
- **Source**: INFERRED
- **Basis**: The BRD gives patient registration and its journey has the receptionist registering a patient, but it does not detail the steps. Confirmed by the product owner during the inferred review (block o-UC-001)

_Evidence: BRD Key Features (b0010)_

#### 5.3.2 Appointment booking and availability

![Appointment booking and availability](diagrams/requirements-specification.spec/dgm-appointment-booking-and-availability.svg)

##### UC-002: Book an appointment

- **Actors**: Receptionist at the front desk
- **Parent requirements**: FR-005, FR-008, FR-010
- **Goal**: Book an appointment for a patient in an open slot of a dentist.
- **Preconditions**: The patient has a record and the dentist has open slots.
- **Success scenario**:
  1. The Receptionist at the front desk selects the dentist.
  2. The System shows the dentist's bookable times.
  3. The Receptionist selects an open slot for the patient.
     - **3a** (exception) The selected slot is taken or not open
       - **3a1** The System rejects the selection and the Receptionist chooses another slot.
  4. The Receptionist confirms the booking.
     - **4a** (exception) The slot is taken before confirmation
       - **4a1** The System rejects the booking as a double-booking.
  5. The System records the appointment once and marks the slot as taken.
- **Postconditions**: The appointment is recorded once and the slot is taken.
- **Source**: INPUT
- **Basis**: The BRD says appointments are booked against a dentist's open slots

_Evidence: BRD Key Features (b0011)_

##### UC-003: Change or cancel an appointment

- **Actors**: Receptionist at the front desk
- **Parent requirements**: FR-006, FR-007, FR-008
- **Goal**: Move an appointment to another open slot or cancel it.
- **Preconditions**: An appointment exists for the patient.
- **Success scenario**:
  1. The Receptionist at the front desk opens the patient's appointment.
  2. The Receptionist chooses to move or cancel it.
  3. The System shows open slots when a move is chosen.
  4. The Receptionist selects a new open slot and confirms, or confirms the cancellation.
     - **4a** (exception) The new slot is taken or not open
       - **4a1** The System rejects the change and keeps the original appointment.
  5. The System saves the change and releases the previous slot.
- **Postconditions**: The appointment is at the new slot or cancelled, and the old slot is open.
- **Source**: INPUT
- **Basis**: The BRD says appointments are changed and cancelled against open slots

_Evidence: BRD Key Features (b0011)_

##### UC-004: Set dentist availability

- **Actors**: Dentist
- **Parent requirements**: FR-009, FR-011, FR-010
- **Goal**: Set the times the dentist can be booked.
- **Preconditions**: The Dentist is signed in.
- **Success scenario**:
  1. The Dentist opens their availability.
  2. The Dentist enters the times they can be booked.
  3. The Dentist saves the availability.
     - **3a** (alternative) The new availability would remove a slot that holds an appointment
       - **3a1** The System warns the Dentist and the Dentist revises the times.
     - **3b** (exception) The entered times are invalid or overlap each other
       - **3b1** The System rejects the save, keeps the previous availability and the Dentist corrects the times.
  4. The System stores it and shows the bookable times.
- **Postconditions**: The dentist's bookable times are saved and visible.
- **Source**: INPUT
- **Basis**: The BRD says the clinic can set and view when each dentist can be booked

_Evidence: BRD Key Features (b0012)_

#### 5.3.3 Appointment reminders

![Appointment reminders](diagrams/requirements-specification.spec/dgm-appointment-reminders.svg)

##### UC-005: Remind a patient of an upcoming appointment

- **Actors**: Patient (supporting: Receptionist at the front desk)
- **Parent requirements**: FR-012, FR-013, FR-014, FR-015, FR-016
- **Goal**: The patient is reminded of an upcoming appointment.
- **Preconditions**: An appointment is booked and upcoming, and the patient has a record with contact details.
- **Success scenario**:
  1. The System finds an appointment that is upcoming and due a reminder.
  2. The System checks that the appointment is not cancelled or moved.
     - **2a** (exception) The appointment is cancelled or moved
       - **2a1** The System does not send a reminder.
  3. The System checks the patient's contact detail for the chosen channel.
     - **3a** (exception) The patient has no contact detail for the channel
       - **3a1** The System skips the reminder and flags it to the Receptionist at the front desk.
  4. The System sends the reminder by SMS, email, or both.
     - **4a** (exception) Delivery fails
       - **4a1** The System records the failure and shows it to the Receptionist at the front desk.
  5. The Patient receives the reminder.
  6. The System records the reminder as delivered.
- **Postconditions**: The reminder is recorded as delivered, skipped or failed, and any skipped or failed reminder is visible to the receptionist.
- **Source**: INPUT
- **Basis**: The BRD lists appointment reminders as a feature and the owner chose SMS and email

_Evidence: BRD Key Features (b0013, a-q-reminders-channel)_

#### 5.3.4 Treatment history and prescriptions

![Treatment history and prescriptions](diagrams/requirements-specification.spec/dgm-treatment-history-and-prescriptions.svg)

##### UC-006: Review a patient's treatment history

- **Actors**: Dentist
- **Parent requirements**: FR-017
- **Goal**: The dentist reviews the treatments a patient has received.
- **Preconditions**: The dentist is signed in and the patient has a record.
- **Success scenario**:
  1. The dentist opens the patient's record.
  2. The dentist opens the treatment history.
     - **2a** (exception) The System cannot retrieve the treatment history
       - **2a1** The System tells the dentist that the history cannot be shown and displays no treatments.
  3. The System shows the patient's past treatments to the dentist.
     - **3a** (exception) The patient has no treatment history
       - **3a1** The System tells the dentist that no treatments are recorded.
- **Postconditions**: The patient's treatment history has been shown to the dentist and is unchanged.
- **Source**: INPUT
- **Basis**: The BRD lists viewing treatments a patient has received and the dentist reviews the history

_Evidence: BRD Key Features (b0014)_

##### UC-007: Record a treatment

- **Actors**: Dentist
- **Parent requirements**: FR-018, FR-019, FR-017
- **Goal**: The dentist records a treatment in the patient's history.
- **Preconditions**: The dentist is signed in and the patient has a record.
- **Success scenario**:
  1. The dentist opens the patient's treatment history.
  2. The dentist chooses to add a treatment.
  3. The dentist enters the treatment details.
  4. The dentist submits the treatment.
     - **4a** (exception) The treatment details are incomplete
       - **4a1** The System rejects the entry and the dentist must complete the details.
  5. The System saves the treatment in the patient's history.
  6. The System shows the updated history including the new treatment.
- **Postconditions**: The treatment is part of the patient's history.
- **Source**: INPUT
- **Basis**: The BRD lists adding the treatments a patient has received

_Evidence: BRD Key Features (b0014)_

##### UC-008: Issue a prescription

- **Actors**: Dentist
- **Parent requirements**: FR-020, FR-021, FR-022, FR-023
- **Goal**: The dentist writes a prescription and prints it for the patient.
- **Preconditions**: The dentist is signed in and the patient has a record.
- **Success scenario**:
  1. The dentist opens the patient's record.
  2. The dentist chooses to write a prescription.
  3. The dentist enters the prescription details.
  4. The dentist submits the prescription.
     - **4a** (exception) The prescription details are incomplete
       - **4a1** The System rejects the prescription.
  5. The System saves the prescription.
  6. The dentist requests printing of the prescription.
  7. The System prints the prescription.
     - **7a** (exception) Printing fails
       - **7a1** The System keeps the prescription saved and tells the dentist that printing failed.
- **Postconditions**: The prescription is saved in the patient's record and has been printed.
- **Source**: INPUT
- **Basis**: The BRD says the dentist writes a prescription in the app and prints it

_Evidence: BRD Key Features (b0015)_

#### 5.3.5 Billing and payment tracking

![Billing and payment tracking](diagrams/requirements-specification.spec/dgm-billing-and-payment-tracking.svg)

##### UC-009: Bill a treatment

- **Actors**: Receptionist at the front desk
- **Parent requirements**: FR-024, FR-027, FR-026
- **Goal**: The receptionist creates a bill for a patient's treatments.
- **Preconditions**: The receptionist is signed in and the patient has at least one recorded treatment.
- **Success scenario**:
  1. The receptionist opens the patient's record.
  2. The receptionist chooses to create a bill.
  3. The receptionist selects the treatments to bill.
     - **3a** (exception) No treatment is selected
       - **3a1** The system rejects the bill and tells the receptionist a treatment is required.
  4. The system creates the bill for those treatments.
  5. The system shows the bill as unpaid.
- **Postconditions**: A bill with at least one treatment exists and is shown as unpaid.
- **Source**: INFERRED
- **Basis**: The BRD requires bills for treatments; the receptionist as actor is taken from the plan, not stated in the BRD. Confirmed by the product owner during the inferred review (block o-UC-009)

_Evidence: BRD Key Features (b0016)_

##### UC-010: Record a payment

- **Actors**: Receptionist at the front desk
- **Parent requirements**: FR-025, FR-028, FR-026
- **Goal**: The receptionist records a payment against a bill.
- **Preconditions**: The receptionist is signed in and an unpaid bill exists.
- **Success scenario**:
  1. The receptionist opens the bill.
  2. The receptionist enters the payment amount.
  3. The system checks the amount against the bill balance.
     - **3a** (exception) The amount is invalid, such as above the balance
       - **3a1** The system rejects the payment and leaves the bill unchanged.
  4. The system records the payment against the bill.
  5. The system shows whether the bill is paid or unpaid.
- **Postconditions**: The payment is recorded and the bill status reflects it.
- **Source**: INFERRED
- **Basis**: The BRD requires recording which bills are paid; the receptionist as actor is taken from the plan, not stated in the BRD. Confirmed by the product owner during the inferred review (block o-UC-010)

_Evidence: BRD Key Features (b0016)_

#### 5.3.6 Administrative dashboard

![Administrative dashboard](diagrams/requirements-specification.spec/dgm-administrative-dashboard.svg)

##### UC-011: Review clinic activity on the administrative dashboard

- **Actors**: Administrator
- **Parent requirements**: FR-029, FR-030, FR-031
- **Goal**: The Administrator reviews clinic activity and spots double-booked slots.
- **Preconditions**: The Administrator is signed in and holds the administrator role.
- **Success scenario**:
  1. The Administrator opens the administrative dashboard.
  2. The System shows a summary of clinic activity.
     - **2a** (exception) A summary figure cannot be loaded
       - **2a1** The System tells the Administrator that the figure is unavailable and shows no value for it.
  3. The System lists the double-booked slots.
     - **3a** (exception) The double-booked slots cannot be loaded
       - **3a1** The System tells the Administrator that the list is unavailable.
  4. The Administrator reviews the summary and the double-booked slots.
- **Postconditions**: The Administrator has seen the current clinic activity summary, or has been told which figures are unavailable.
- **Source**: INPUT
- **Basis**: The BRD says the administrative dashboard shows a summary of clinic activity including double-booked slots

_Evidence: BRD Key Features (b0017)_

#### 5.3.7 Role-based access and responsive layout

![Role-based access and responsive layout](diagrams/requirements-specification.spec/dgm-role-based-access-and-responsive-layout.svg)

##### UC-012: Work in the app within a role

- **Actors**: Receptionist at the front desk (supporting: Dentist, Patient, Administrator)
- **Parent requirements**: FR-032, FR-033, FR-034, FR-035
- **Goal**: A user works in the app using only the functions and data their role allows, on a computer or a phone.
- **Preconditions**: The user has an account with an assigned role.
- **Success scenario**:
  1. The user opens the app on a computer or a phone.
  2. The System presents the screens in a layout usable on that device.
  3. The user selects a function.
  4. The System checks the function against the role of the user.
     - **4a** (exception) The role has no access to the function or record
       - **4a1** The System refuses the attempt and tells the user it is not authorized.
  5. The System allows the function and shows the data the role needs.
     - **5a** (alternative) The user is an Administrator
       - **5a1** The System also allows access to the administrative dashboard.
  6. The user completes the work.
- **Postconditions**: The user has worked only within their role, and any refused attempt left the data unchanged.
- **Source**: INPUT
- **Basis**: The BRD gives each role access to only what it needs and asks for desktop and mobile use of every screen

_Evidence: BRD Key Features (b0018, b0019)_

## 6. Risks & Mitigations

| ID | Risk | Likelihood | Impact | Mitigation | Evidence |
| --- | --- | --- | --- | --- | --- |
| R-001 | Double-booked or lost appointments continue during parallel running with the paper diary |  |  | the owner chose a fixed number of weeks with cutover on a set date, so the paper diary has an end. |  |
| R-002 | Open issue |  |  | the BRD does not give the number of weeks or the cutover date. The practice owner must decide. |  |
| R-003 | Success cannot be judged without a target and baseline for double-booked slots |  |  | the practice owner must confirm the paper-diary baseline and the target. |  |
| R-004 | Lost appointments go unmeasured because the chosen count covers only double-booked slots |  |  | the practice owner must decide whether to measure them and how one is recorded. |  |
| R-005 | Patient records and prescriptions may breach health-data privacy rules |  |  | the practice owner must name the country whose rules apply. |  |
| R-006 | Reminders may not reach patients |  |  | the owner named SMS and email as channels. Open issue: the BRD does not decide how far ahead reminders are sent, and the practice owner must decide. |  |
| R-007 | Roles and permissions may be incomplete |  |  | the owner added the Administrator actor, and role-based access limits each role to what it needs. |  |
| R-008 | Prescriptions may be out of scope if the assumption is wrong |  |  | the practice owner must confirm they are in the first release. |  |

## 7. Constraints

- **C-001** Appointments are tracked in a paper diary or wall calendar today, and the app must replace it with one shared booking calendar.
- **C-002** Billing and payment tracking are required in the first release, as the owner answered.
- **C-003** Every screen must work on a computer and on a phone
- **C-004** Each role gets access to only what its role needs
- **C-005** The paper diary and the app run side by side for a fixed number of weeks, then cut over on a set date.

## 8. Assumptions

- **A-001** Prescriptions are in the first release. Basis: The owner's answer said prescriptions are written and printed in the app (block b0057).
- **A-002** Success target for double-booked slots: a monthly count in the app, compared with the paper-diary baseline. Basis: Success Criteria gives the measure, and the target is not yet confirmed (block b0041).
- **A-003** Open issue: the paper-diary baseline figure and the target value are undecided. The practice owner decides.
- **A-004** Reminders go by SMS and email. Basis: The owner's answer lists both channels (block a-q-reminders-channel).
- **A-005** Open issue: the BRD does not decide the lead time for reminders. The practice owner decides.
- **A-006** Open issue: the BRD does not decide which country's health-data privacy rules apply. The practice owner decides.
- **A-007** Open issue: the BRD does not state the number of weeks of parallel running or the cutover date. The practice owner decides.
- **A-008** Open issue: the BRD does not decide whether administrator access is limited to the dashboard. The practice owner decides.
- **A-009** The administrative dashboard is in the first release. Basis: The owner confirmed only billing and payments, and the BRD scope lists the dashboard as in scope.

## 9. AI Triage

| Tag | Requirements |
| --- | --- |
| Deterministic | 35 |
| AI candidate | 0 |
| Hybrid | 0 |
| Unclear | 0 |

- **DETERMINISTIC**: 35 requirements across Patient registration, Appointment booking and availability, Appointment reminders, Treatment history and prescriptions and 3 more

## 10. Glossary

- **Double-booked slot**: An appointment slot given out twice for the same time.

## 11. Compliance & Regulatory Controls

| ID | Control | Pack | Theme | Enforcement | Regions | Frameworks | Requirement | Mapped | Evidence Required | Status |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| CR-001 | ai:E-DEF-01: Agree acceptance thresholds | agentic-ai@0.1.0 | AI | mandatory | APAC, EMEA, US | none | Where any AI capability is enabled in the dental clinic application, System MUST NOT release that capability until signed evaluation criteria state quantitative acceptance thresholds for its output quality, and MUST record the sign-off. | none | signed evaluation criteria | covered |
| CR-002 | ai:E-DEF-02: Weight errors by harm | agentic-ai@0.1.0 | AI | mandatory | APAC, EMEA, US | none | Where any AI capability is enabled, System MUST have an outcome cost matrix that weights false positives, false negatives and failure modes by harm (for example a missed or wrongly sent appointment reminder, or an incorrect billing figure) before release. | FR-012, FR-014, FR-031, UC-005, UC-011 | outcome cost matrix | covered |
| CR-003 | ai:G-RAI-01: Specify limits | agentic-ai@0.1.0 | AI | mandatory | APAC, EMEA, US | none | Where any AI capability is enabled, System MUST have an intended-use card that states its operational boundaries and out-of-scope uses, including that it does not make diagnoses, prescribing decisions or billing decisions. | none | intended-use card | covered |
| CR-004 | ai:S-NFR-01: Budget response time | agentic-ai@0.1.0 | Operations | mandatory | APAC, EMEA, US | none | Where any AI capability is enabled, System MUST have a measurable end-to-end latency objective for each AI response, stated in the specification and verifiable by test. | none | latency objective | covered |
| CR-005 | ai:T-EST-04: Compare manual cost | agentic-ai@0.1.0 | Financial | mandatory | APAC, EMEA, US | none | Where any AI capability is enabled, System MUST have a cost comparison that sets the projected AI operating cost against the manual clinic process it replaces (for example manual reminder calls) before release. | FR-012, FR-013, UC-005 | cost comparison | covered |
| CR-006 | ai:V-HAI-02: State expected value | agentic-ai@0.1.0 | Financial | mandatory | APAC, EMEA, US | none | Where any AI capability is enabled, System MUST have a documented statement of expected business value with quantified ROI assumptions, reviewed by the owner before release. | none | ROI assumptions | covered |
| CR-007 | hcgr:GR-AI-02: Keep people accountable | agentic-ai@0.1.0 | AI | block_guardrail (never waivable) | APAC, EMEA, US | none | Where an AI output would affect a prescription, treatment record or bill, System MUST require a named authenticated Dentist or Administrator to approve it before it is saved, and MUST record the approver and decision. | FR-018, FR-020, FR-024, FR-032, UC-007, UC-008, UC-009 | decision approval flow | covered |
| CR-008 | hcgr:GR-AI-04: List protected attributes | agentic-ai@0.1.0 | AI | warn_guardrail | APAC, EMEA, US | none | System MUST have an input declaration that lists each protected attribute (for example age, sex, ethnicity, disability) present in any AI model input, or states explicitly that there are none. | none | input declaration including none | covered |
| CR-009 | bfgr:GR-MRM-01: Document overrides | bfsi@0.1.0 | AI | warn_guardrail | APAC, EMEA, US | Model risk management | When a user overrides or discards an AI recommendation, System MUST record an override event with the user, time, the recommendation and the reason, according to defined override event criteria. | none | override event criteria | covered |
| CR-010 | bfsi:AUD-01: Protect audit history | bfsi@0.1.0 | Audit | mandatory | APAC, EMEA, US | Internal control | System MUST record every bill creation and payment event in an append-only audit history that no role, including Administrator, can alter or delete. | FR-024, FR-025, FR-026, UC-009, UC-010 | immutable event specification | covered |
| CR-011 | bfsi:AUD-02: Reconcile transactions | bfsi@0.1.0 | Audit | mandatory | APAC, EMEA, US | Internal control | When a payment is recorded, System MUST reconcile it against its bill, and if the amounts do not match or no bill exists, System MUST flag the transaction as an exception for Administrator review. | FR-024, FR-025, FR-026, FR-027, FR-028, UC-009, UC-010 | exception criteria | covered |
| CR-012 | bfsi:MRM-03: Explain decisions | bfsi@0.1.0 | AI | mandatory | APAC, EMEA, US | Model risk management | Where an AI model assists a billing or payment outcome, System MUST show the user the reason codes for that outcome, drawn from defined reason code criteria. | FR-024, FR-027, FR-028, UC-009, UC-010 | reason code criteria | covered |
| CR-013 | bfsi:MRM-04: Measure unequal outcomes | bfsi@0.1.0 | AI | mandatory | APAC, EMEA, US | Model risk management | Where an AI model influences an outcome for patients, System MUST measure outcome differences across protected groups and compare them to defined validation thresholds before release and at each review. | none | validation thresholds | covered |
| CR-014 | bfsi:SOX-01: Separate approval duties | bfsi@0.1.0 | Audit | mandatory | US | SOX | System MUST follow a maker-checker matrix under which the user who creates a bill, or changes a bill or payment record, is not the user who approves it. | FR-024, FR-025, FR-032, FR-033, UC-009, UC-010, UC-012 | maker-checker matrix | covered |
| CR-015 | bfsi:SOX-02: Retain financial changes | bfsi@0.1.0 | Audit | mandatory | US | SOX | When a bill, payment or financial configuration record is created or changed, System MUST retain the complete change history, with prior value, new value, actor and time, in a change ledger. | FR-024, FR-025, FR-026, UC-009, UC-010 | change ledger requirements | covered |
| CR-016 | hc:A-AUD-01: Specify read and decision events | healthcare@0.1.0 | Audit | mandatory | APAC, EMEA, US | none | When a user reads a patient record, treatment history or prescription, or a decision is made on a booking, treatment, prescription, bill or payment, System MUST record an audit event with the actor, source and a defined event schema. | FR-002, FR-017, FR-018, FR-020, FR-024, FR-025, UC-006, UC-007, UC-008, UC-009, UC-010 | actor, source and event schema | covered |
| CR-017 | hc:A-CON-05: Complete client security review | healthcare@0.1.0 | Security | mandatory | APAC, EMEA, US | none | System MUST NOT process real patient data until the client security review is completed and the completed questionnaire is captured. | none | questionnaire | covered |
| CR-018 | hc:A-PHI-01: Classify PHI | healthcare@0.1.0 | Privacy | mandatory | APAC, EMEA, US | GDPR Art. 9, HIPAA 164.514 | System MUST maintain a classification sheet that classifies each PHI element it handles, including patient details, treatment history, prescriptions, and billing and payment data. | FR-001, FR-002, FR-017, FR-018, FR-020, FR-024, FR-025, UC-001, UC-006, UC-007, UC-008, UC-009, UC-010 | classification sheet | covered |
| CR-019 | hc:A-PHI-03: Minimum necessary PHI | healthcare@0.1.0 | Privacy | mandatory | APAC, EMEA, US | GDPR Art. 5(1)(c), HIPAA 164.502(b) | System MUST limit each role (Dentist, Receptionist, Patient, Administrator) to the fields and functions in a field allowlist and role access matrix, and MUST refuse any access outside it. | FR-032, FR-033, UC-012 | Field allowlist and role access matrix | covered |
| CR-020 | hc:A-PHI-07: Review patient-facing use | healthcare@0.1.0 | Privacy | mandatory | APAC, EMEA, US | GDPR Art. 15, HIPAA 164.524 | System MUST record an applicability decision stating that patient-facing workflows (registration, booking, reminders, viewing records) expose patient data or actions, and which data and actions each exposes. | FR-001, FR-005, FR-012, FR-032, UC-001, UC-002, UC-005, UC-012 | applicability decision | covered |
| CR-021 | hc:A-PHI-08: Screen Part 2, research and marketing | healthcare@0.1.0 | Privacy | mandatory | US | 42 CFR Part 2, HIPAA 164.508 | System MUST keep a restrictions register that records the screening of US PHI workflows for 42 CFR Part 2, research and marketing limits, and MUST NOT use PHI for research or marketing, including in reminders, unless the register records a permitted basis. | FR-012, FR-013, UC-005 | restrictions register | covered |
| CR-022 | hc:A-RET-01: Set retention | healthcare@0.1.0 | Privacy | mandatory | APAC, EMEA, US | GDPR Art. 5(1)(e), HIPAA 164.530(j) | System MUST have an approved retention schedule that sets an explicit retention period for patient, treatment, prescription, billing and audit records. | FR-002, FR-018, FR-020, FR-024 | approved schedule | covered |
| CR-023 | hc:B-NFR-01: Specify service targets | healthcare@0.1.0 | Operations | mandatory | APAC, EMEA, US | none | System MUST have measurable availability and throughput objectives in the specification, each verifiable by test. | none | availability and throughput objectives | covered |
| CR-024 | hc:B-NFR-05: Set accessibility targets | healthcare@0.1.0 | Operations | mandatory | APAC, EMEA, US | none | System MUST meet stated accessibility targets with measurable criteria on every screen, desktop and mobile, and each criterion MUST be verifiable by test. | FR-035, UC-012 | measurable accessibility criteria | covered |
| CR-025 | hc:C-RSK-01: Bound intended use | healthcare@0.1.0 | AI | mandatory | APAC, EMEA, US | none | System MUST state prohibited uses, including that it must not diagnose conditions, choose treatments or prescribe medication without a Dentist's decision. | FR-018, FR-020, UC-007, UC-008 | prohibited uses | covered |
| CR-026 | hc:C-RSK-03: Screen clinical decision support | healthcare@0.1.0 | AI | mandatory | US | ACA Section 1557, FDA CDS | System MUST record an FDA CDS and ACA Section 1557 determination for any US workflow that offers clinical decision support, such as treatment or prescription suggestions. | FR-017, FR-020, UC-006, UC-008 | FDA CDS and ACA 1557 determination | covered |
| CR-027 | hc:C-RSK-05: Agree clinical outcomes | healthcare@0.1.0 | AI | mandatory | APAC, EMEA, US | none | System MUST have an approved business KPI that states target clinical or coverage outcomes, for example reduced missed appointments, with a named approver. | FR-012, FR-029, UC-005, UC-011 | approved business KPI | covered |
| CR-028 | hc:C-RSK-06: Assign domain reviewer | healthcare@0.1.0 | AI | mandatory | APAC, EMEA, US | none | System MUST have a named qualified clinical domain reviewer (SME) with a defined review remit covering treatment and prescription content. | FR-018, FR-020, UC-007, UC-008 | named SME and review remit | covered |
| CR-029 | hc:D-TRM-01: Version terminology | healthcare@0.1.0 | Interop | mandatory | APAC, EMEA, US | none | System MUST keep a code-set register that names and versions every clinical terminology system used for treatments and prescriptions. | FR-018, FR-020, UC-007, UC-008 | code-set register | covered |
| CR-030 | hc:E-TST-01: Define test strategy | healthcare@0.1.0 | Operations | mandatory | APAC, EMEA, US | none | System MUST have a verification test strategy with a functional plan, an accessibility plan and a recovery plan, covering booking, prescriptions, billing and role access. | none | functional, accessibility and recovery plan | covered |
| CR-031 | hcgr:GR-IAM-01: Identify approvers | healthcare@0.1.0 | Security | block_guardrail (never waivable) | APAC, EMEA, US | none | When a user performs a regulated action (issuing a prescription, recording a treatment, billing, recording a payment), System MUST require an authenticated individual actor and MUST record that actor as the accountable approver. | FR-018, FR-020, FR-024, FR-025, FR-032, UC-007, UC-008, UC-009, UC-010, UC-012 | authenticated actor requirement | covered |
| CR-032 | hcgr:GR-PHI-03: Minimize disclosed fields | healthcare@0.1.0 | Privacy | warn_guardrail | APAC, EMEA, US | HIPAA 164.502(b) | When patient data is disclosed outside the system (for example printed prescriptions or reminders), System MUST disclose only fields on a reviewed disclosure field list, and MUST remove all other fields. | FR-013, FR-022, UC-005, UC-008 | Reviewed disclosure field list | covered |
| CR-033 | hcgr:GR-RET-01: Set store retention | healthcare@0.1.0 | Privacy | warn_guardrail | APAC, EMEA, US | GDPR Art. 5(1)(e), HIPAA 164.530(j) | System MUST have a per-store retention schedule that sets retention rules for every datastore holding regulated records. | none | per-store schedule | covered |

## 12. Traceability Matrix

| Requirement | Module | Priority | Use cases | BRD blocks | Source |
| --- | --- | --- | --- | --- | --- |
| FR-001 | Patient registration | MUST | UC-001 | b0010 | INPUT |
| FR-002 | Patient registration | MUST | UC-001 | b0010 | INPUT |
| FR-003 | Patient registration | MUST | UC-001 | none | INFERRED |
| FR-004 | Patient registration | SHOULD | UC-001 | none | INFERRED |
| FR-005 | Appointment booking and availability | MUST | UC-002 | b0011 | INPUT |
| FR-006 | Appointment booking and availability | MUST | UC-003 | b0011 | INPUT |
| FR-007 | Appointment booking and availability | MUST | UC-003 | b0011 | INPUT |
| FR-008 | Appointment booking and availability | MUST | UC-002, UC-003 | b0011 | INPUT |
| FR-009 | Appointment booking and availability | MUST | UC-004 | b0012 | INPUT |
| FR-010 | Appointment booking and availability | MUST | UC-002, UC-004 | b0012 | INPUT |
| FR-011 | Appointment booking and availability | SHOULD | UC-004 | none | INFERRED |
| FR-012 | Appointment reminders | MUST | UC-005 | b0013 | INPUT |
| FR-013 | Appointment reminders | MUST | UC-005 | a-q-reminders-channel | INPUT |
| FR-014 | Appointment reminders | SHOULD | UC-005 | none | INFERRED |
| FR-015 | Appointment reminders | SHOULD | UC-005 | none | INFERRED |
| FR-016 | Appointment reminders | SHOULD | UC-005 | none | INFERRED |
| FR-017 | Treatment history and prescriptions | MUST | UC-006, UC-007 | b0014 | INPUT |
| FR-018 | Treatment history and prescriptions | MUST | UC-007 | b0014 | INPUT |
| FR-019 | Treatment history and prescriptions | MUST | UC-007 | none | INFERRED |
| FR-020 | Treatment history and prescriptions | MUST | UC-008 | b0015 | INPUT |
| FR-021 | Treatment history and prescriptions | MUST | UC-008 | none | INFERRED |
| FR-022 | Treatment history and prescriptions | MUST | UC-008 | b0015 | INPUT |
| FR-023 | Treatment history and prescriptions | SHOULD | UC-008 | none | INFERRED |
| FR-024 | Billing and payment tracking | MUST | UC-009 | b0016 | INPUT |
| FR-025 | Billing and payment tracking | MUST | UC-010 | b0016 | INPUT |
| FR-026 | Billing and payment tracking | MUST | UC-009, UC-010 | b0016 | INPUT |
| FR-027 | Billing and payment tracking | MUST | UC-009 | none | INFERRED |
| FR-028 | Billing and payment tracking | MUST | UC-010 | none | INFERRED |
| FR-029 | Administrative dashboard | SHOULD | UC-011 | b0017 | INPUT |
| FR-030 | Administrative dashboard | SHOULD | UC-011 | b0017 | INPUT |
| FR-031 | Administrative dashboard | SHOULD | UC-011 | none | INFERRED |
| FR-032 | Role-based access and responsive layout | MUST | UC-012 | b0018 | INPUT |
| FR-033 | Role-based access and responsive layout | MUST | UC-012 | b0018 | INPUT |
| FR-034 | Role-based access and responsive layout | MUST | UC-012 | none | INFERRED |
| FR-035 | Role-based access and responsive layout | SHOULD | UC-012 | b0019 | INPUT |

## 13. Open Issues

- Part of the BRD could not be turned into requirements, so nothing from it is in the spec yet. 40 spans, by section: Dental Clinic Management Web Application: "Dental Clinic Management Web Application"; Description: "Description"; Problems & Solutions: "Problems & Solutions"; Problem 1: Double-booked or lost appointments: "Problem 1: Double-booked or lost appointments", "**Who is affected:** The receptionist at the front desk first, and then the...", "**How this product solves it:** One shared booking calendar tied to each..."; Key Features: "Key Features"; User journeys: "User journeys"; Journey 1: Receptionist books an appointment: "Journey 1: Receptionist books an appointment", "**Trigger:** A patient asks for an appointment.", "Open the booking calendar.", "Find the patient's record or register them.", "Choose the dentist and view their available slots.", "Select a free slot.", "Confirm the booking.", "Tell the patient the appointment is set.", "**Outcome:** The appointment is recorded once in the shared calendar and..."; Journey 2: Dentist prescribes after a treatment: "Journey 2: Dentist prescribes after a treatment", "**Trigger:** A patient has finished a treatment and needs a prescription.", "Open the patient's record.", "Review the treatment history.", "Add the treatment performed.", "Write the prescription.", "Print the prescription for the patient.", "**Outcome:** The treatment and prescription are saved in the patient's record..."; Success Criteria: "Success Criteria"; Scope: "Scope", "**In:**", "Patient registration", "Appointment booking and dentist availability", "Appointment reminders", "Treatment history", "Prescriptions written and printed in the app", "Billing and payment tracking", "Administrative dashboard", "Role-based access for dentists, receptionists and patients", "Responsive layouts for desktop and mobile", "Paper diary and app running side by side for a set period after go-live", "**Out:**"; Assumptions & Open Questions: "Assumptions & Open Questions". (open (not decided, nobody was asked): The spec does not say which reading holds until the owner decides.)
- Failed section "Appointment reminders": blocking finding criterion.judge.FR-013:F2 at FR-013: FR-013:F2: The owner's answer names SMS and email as channels. It does not say the owner chose one channel or either one; the item's 'SMS, email, or both, as the owner chose' is not shown.
- The BRD asks whether billing, payment tracking and the administrative dashboard are in the first release; the Practice owner must decide.
- The BRD does not say through which channel reminders reach patients or how far ahead; the Practice owner must decide.
- The BRD does not say which country's health-data privacy rules apply to patient records and prescriptions; the Practice owner must decide.
- The target and baseline figure are undecided; the Practice owner must decide them.
- The BRD's Out list is empty; the Practice owner must confirm whether any item, such as billing, payment tracking or the dashboard, waits for a later release.
- The BRD does not decide the reminder channel. The owner answer lists SMS (an SMS gateway) and email (an email touchpoint) without choosing one. The clinic owner must decide, and until then no external messaging system is listed as an actor.

## References

### Sources

- BRD (version 1)

### BRD references

- BRD Key Features: b0010, b0011, b0012, b0013, b0014, b0015, b0016, b0017, b0018, b0019, a-q-reminders-channel
- BRD Owner answers: a-q-reminders-channel, a-q-access-extra-roles, b0017
- BRD Journey 1: b0022, b0029
