# Requirements Specification

_Generated 2026-12-18T08:37:45Z_

## 1. Feature Goal

### 1.1 Summary

The Dental Clinic Management System will send patients automated reminders of upcoming appointments by email and by SMS, with no one at the clinic sending them (b0014, b0015). From a reminder, a Patient can confirm, cancel or reschedule the appointment, and the system updates the appointment to match the Patient's choice (b0016, b0017, b0018, b0027, b0028). That contrast is INFERRED from the BRD problem headings (b0005, b0009). All existing functionality of the Dental Clinic Management System stays working and consistent with the signed requirements and architecture (b0039, b0040).

### 1.2 Current state

Today the system offers neither automated reminders nor a way for patients to act on an appointment from a reminder.

## 2. Business Justification

### 2.1 Value and impact

- Patients learn of an upcoming appointment from an email and a text message that the clinic does not have to send by hand (b0014, b0015).
- Patients can confirm, cancel or move an appointment directly from the reminder, and the booking in the Dental Clinic Management System reflects that choice (b0025, b0027, b0028).
- The feature extends the existing Dental Clinic Management System and keeps all its current functionality working, consistent with the signed requirements and architecture (b0039, b0040).
- **Measurement notes**: Open issue: the BRD's Success Criteria measures (missed appointments and patient use of reminder actions) could not be read into this spec, so their baselines and targets are undecided. The run owner must confirm them.

### 2.2 Integrations

- **Patient**: Used in: Patient is reminded of an upcoming appointment, Patient confirms an appointment, Patient cancels an appointment.

### 2.3 Problems solved

- **Patient**
  - Receive reminders of upcoming appointments and confirm, cancel or reschedule them from a reminder.
  - Key constraint: reminders go only to channels for which the Patient's consent has been recorded (stated assumption).
- **Open issue**
  - The BRD's statement of who is affected could not be read into this spec, so stakeholders beyond the Patient are undecided.
  - The run owner must confirm them.

## 3. Feature Scope

### 3.1 User-visible behaviour

#### Scope summary

- When a Patient has an upcoming appointment booked in the Dental Clinic Management System, the system sends the Patient a reminder by email and by SMS (b0022, b0023). The Patient opens the reminder, reads the appointment details and chooses to confirm, cancel or reschedule (b0024, b0025). When rescheduling, the Patient picks another time (b0026). The system then updates the appointment so that it is confirmed, cancelled or moved according to the Patient's choice (b0027, b0028). Reminders go only to channels for which the Patient's consent has been recorded (stated assumption).

### 3.2 Core workflows

#### Automated appointment reminders

![Automated appointment reminders](diagrams/requirements-specification.spec/dgm-workflow-1.svg)

1. Patient is reminded of an upcoming appointment

#### Patient confirm, cancel and reschedule

1. Patient confirms an appointment
2. Patient cancels an appointment
3. Patient reschedules an appointment

### 3.3 Success criteria

- A Patient with an upcoming booked appointment and recorded consent receives an email reminder with no clinic staff action.
- A Patient with an upcoming booked appointment and recorded consent receives an SMS reminder with no clinic staff action.
- A Patient's confirmation from a reminder shows the appointment as confirmed in the Dental Clinic Management System.
- A Patient's cancellation from a reminder shows the appointment as cancelled in the Dental Clinic Management System.
- A Patient's reschedule from a reminder shows the appointment at the newly picked time in the Dental Clinic Management System.
- All existing functionality of the Dental Clinic Management System works as before the feature.

### 3.4 Out of scope

- Changes to existing functionality of the Dental Clinic Management System, which must be preserved (b0042).
- Reminder channels other than email and SMS (INFERRED: the BRD names only these two, b0034, b0035).

## 4. Functional Requirements

### 4.1 Requirements summary

| ID | Requirement | AI tag |
| --- | --- | --- |
| FR-052 | Send the patient an email reminder of that appointment without any… | DETERMINISTIC |
| FR-053 | Send the patient an SMS reminder of that appointment without any… | DETERMINISTIC |
| FR-054 | Skip the email reminder and record the reason it was skipped against… | DETERMINISTIC |
| FR-055 | Skip the SMS reminder and record the reason it was skipped against… | DETERMINISTIC |
| FR-056 | Record the failed email delivery against the appointment so that… | DETERMINISTIC |
| FR-057 | Record the failed SMS delivery against the appointment so that… | DETERMINISTIC |
| FR-058 | Reject the response without changing any appointment | DETERMINISTIC |
| FR-059 | Mark the appointment as confirmed and acknowledge the confirmation… | DETERMINISTIC |
| FR-060 | Reject the confirmation and tell the patient the reason it was… | DETERMINISTIC |
| FR-061 | Cancel the appointment, release its time slot for booking and… | DETERMINISTIC |
| FR-062 | Keep the appointment unchanged and tell the patient that this… | DETERMINISTIC |
| FR-063 | Allow the patient to pick another time for the appointment | DETERMINISTIC |
| FR-064 | Move the appointment to the selected slot, release the original slot… | DETERMINISTIC |
| FR-065 | Keep the original appointment and ask the patient to choose another… | DETERMINISTIC |
| FR-066 | Record the new appointment status in the existing appointment… | DETERMINISTIC |
| FR-067 | Leave the appointment unchanged and tell the patient the response… | DETERMINISTIC |
| FR-068 | Produce the same appointment outcome the Dental Clinic Management… | DETERMINISTIC |
| FR-069 | Reject the cancellation or reschedule in the same way it rejects a… | DETERMINISTIC |
| FR-070 | Leave the existing appointment and patient records unchanged | DETERMINISTIC |

### 4.2 Automated appointment reminders

#### FR-052: Send the patient an email reminder of that appointment without any…

- **AI tag**: DETERMINISTIC
- **Priority**: MUST
- **Basis**: The BRD says patients receive an email reminding them of their upcoming appointment without anyone at the clinic sending it
- **Obligations**:
  - **FR-052.B1** [INPUT] When a patient has an upcoming appointment, System MUST send the patient an email reminder of that appointment without any clinic staff action _Evidence: BRD Key Features (b0014)_

#### FR-053: Send the patient an SMS reminder of that appointment without any…

- **AI tag**: DETERMINISTIC
- **Priority**: MUST
- **Basis**: The BRD says patients receive a text message reminding them of their upcoming appointment without anyone at the clinic sending it
- **Obligations**:
  - **FR-053.B1** [INPUT] When a patient has an upcoming appointment, System MUST send the patient an SMS reminder of that appointment without any clinic staff action _Evidence: BRD Key Features (b0015)_

#### FR-054: Skip the email reminder and record the reason it was skipped against…

- **AI tag**: DETERMINISTIC
- **Priority**: SHOULD
- **Basis**: An email reminder (block b0014) cannot be sent without an email address, so the system must handle and record that case; the BRD is silent on it. Confirmed by the product owner during the inferred review (block o-FR-054)
- **Obligations**:
  - **FR-054.B1** [INFERRED] When the patient has no usable email address on file when an email reminder is due, System MUST skip the email reminder and record the reason it was skipped against the appointment _Evidence: BRD Key Features (b0014)_

#### FR-055: Skip the SMS reminder and record the reason it was skipped against…

- **AI tag**: DETERMINISTIC
- **Priority**: SHOULD
- **Basis**: An SMS reminder (block b0015) cannot be sent without a mobile number, so the system must handle and record that case; the BRD is silent on it. Confirmed by the product owner during the inferred review (block o-FR-055)
- **Obligations**:
  - **FR-055.B1** [INFERRED] When the patient has no usable mobile number on file when an SMS reminder is due, System MUST skip the SMS reminder and record the reason it was skipped against the appointment _Evidence: BRD Key Features (b0015)_

#### FR-056: Record the failed email delivery against the appointment so that…

- **AI tag**: DETERMINISTIC
- **Priority**: SHOULD
- **Basis**: The email channel can fail to deliver, and staff need to know a patient was not reminded; the BRD does not state this. Confirmed by the product owner during the inferred review (block o-FR-056)
- **Obligations**:
  - **FR-056.B1** [INFERRED] When delivery of an email reminder fails, System MUST record the failed email delivery against the appointment so that clinic staff can see the patient was not reminded by email

#### FR-057: Record the failed SMS delivery against the appointment so that…

- **AI tag**: DETERMINISTIC
- **Priority**: SHOULD
- **Basis**: The SMS channel can fail to deliver, and staff need to know a patient was not reminded; the BRD does not state this. Confirmed by the product owner during the inferred review (block o-FR-057)
- **Obligations**:
  - **FR-057.B1** [INFERRED] When delivery of an SMS reminder fails, System MUST record the failed SMS delivery against the appointment so that clinic staff can see the patient was not reminded by SMS

### 4.3 Patient confirm, cancel and reschedule

#### FR-058: Reject the response without changing any appointment

- **AI tag**: DETERMINISTIC
- **Priority**: MUST
- **Basis**: Responses act on an appointment from a reminder (b0016), so only a response tied to the reminder sent for that patient's appointment can safely change it. Confirmed by the product owner during the inferred review (block o-FR-058)
- **Obligations**:
  - **FR-058.B1** [INFERRED] When a patient response to a reminder does not match the reminder sent for that patient's appointment, System MUST reject the response without changing any appointment _Evidence: BRD Key Features (b0016)_

#### FR-059: Mark the appointment as confirmed and acknowledge the confirmation…

- **AI tag**: DETERMINISTIC
- **Priority**: MUST
- **Basis**: The BRD lets a patient confirm from a reminder and has the system update the appointment to confirmed (b0016, b0027, b0028); the acknowledgement is added so the patient knows the outcome. Confirmed by the product owner during the inferred review (block o-FR-059)
- **Obligations**:
  - **FR-059.B1** [INFERRED] When the patient confirms an appointment from a reminder, System MUST mark the appointment as confirmed and acknowledge the confirmation to the patient _Evidence: BRD Key Features Journey 1 (b0016, b0027, b0028)_

#### FR-060: Reject the confirmation and tell the patient the reason it was…

- **AI tag**: DETERMINISTIC
- **Priority**: SHOULD
- **Basis**: Confirming attendance (b0016) is meaningful only for an upcoming, active appointment, so other confirmations are rejected with a reason. Confirmed by the product owner during the inferred review (block o-FR-060)
- **Obligations**:
  - **FR-060.B1** [INFERRED] When the patient confirms an appointment that is already cancelled or in the past, System MUST reject the confirmation and tell the patient the reason it was rejected _Evidence: BRD Key Features (b0016)_

#### FR-061: Cancel the appointment, release its time slot for booking and…

- **AI tag**: DETERMINISTIC
- **Priority**: MUST
- **Basis**: The BRD lets a patient cancel from a reminder and has the appointment cancelled (b0017, b0028); releasing the slot and acknowledging follow from a cancelled booking. Confirmed by the product owner during the inferred review (block o-FR-061)
- **Obligations**:
  - **FR-061.B1** [INFERRED] When the patient cancels an appointment from a reminder, System MUST cancel the appointment, release its time slot for booking and acknowledge the cancellation to the patient _Evidence: BRD Key Features Journey 1 (b0017, b0028)_

#### FR-062: Keep the appointment unchanged and tell the patient that this…

- **AI tag**: DETERMINISTIC
- **Priority**: SHOULD
- **Basis**: Cancelling (b0017) applies only to an upcoming, active appointment, so other cancellations are rejected with a reason. Confirmed by the product owner during the inferred review (block o-FR-062)
- **Obligations**:
  - **FR-062.B1** [INFERRED] When the patient asks to cancel, from a reminder, an appointment that is already cancelled or in the past, System MUST keep the appointment unchanged and tell the patient that this appointment can no longer be cancelled _Evidence: BRD Key Features (b0017)_

#### FR-063: Allow the patient to pick another time for the appointment

- **AI tag**: DETERMINISTIC
- **Priority**: MUST
- **Basis**: The BRD says a patient can move the appointment to another time from a reminder and picks another time when rescheduling
- **Obligations**:
  - **FR-063.B1** [INPUT] When the patient chooses to reschedule an appointment from a reminder, System MUST allow the patient to pick another time for the appointment _Evidence: BRD Key Features; Journey 1 (b0018, b0026)_

#### FR-064: Move the appointment to the selected slot, release the original slot…

- **AI tag**: DETERMINISTIC
- **Priority**: MUST
- **Basis**: The BRD has the appointment moved to the time the patient picks (b0018, b0026, b0028); releasing the old slot and acknowledging follow from the move. Confirmed by the product owner during the inferred review (block o-FR-064)
- **Obligations**:
  - **FR-064.B1** [INFERRED] When the patient selects an available slot to reschedule an appointment, System MUST move the appointment to the selected slot, release the original slot and acknowledge the new time to the patient _Evidence: BRD Key Features Journey 1 (b0018, b0026, b0028)_

#### FR-065: Keep the original appointment and ask the patient to choose another…

- **AI tag**: DETERMINISTIC
- **Priority**: SHOULD
- **Basis**: Slots shown for rescheduling (b0018) can be taken meanwhile, so the original booking is kept and another choice requested. Confirmed by the product owner during the inferred review (block o-FR-065)
- **Obligations**:
  - **FR-065.B1** [INFERRED] When the slot the patient selects to reschedule is no longer available, System MUST keep the original appointment and ask the patient to choose another slot _Evidence: BRD Key Features (b0018)_

#### FR-066: Record the new appointment status in the existing appointment…

- **AI tag**: DETERMINISTIC
- **Priority**: MUST
- **Basis**: The booking-update touchpoint and the owner's instruction to preserve the existing system imply responses update the existing booking records staff use. Confirmed by the product owner during the inferred review (block o-FR-066)
- **Obligations**:
  - **FR-066.B1** [INFERRED] When a patient confirmation, cancellation or reschedule is applied, System MUST record the new appointment status in the existing appointment booking records where staff see it _Evidence: BRD Journey 1 (b0027)_

#### FR-067: Leave the appointment unchanged and tell the patient the response…

- **AI tag**: DETERMINISTIC
- **Priority**: SHOULD
- **Basis**: The booking-update touchpoint can fail, and the patient must not believe a change was made when the booking record was not updated. Confirmed by the product owner during the inferred review (block o-FR-067)
- **Obligations**:
  - **FR-067.B1** [INFERRED] When the booking record cannot be updated for a patient response, System MUST leave the appointment unchanged and tell the patient the response was not applied _Evidence: BRD Journey 1 (b0027)_

### 4.4 Existing system functionality preservation

#### FR-068: Produce the same appointment outcome the Dental Clinic Management…

- **AI tag**: DETERMINISTIC
- **Priority**: MUST
- **Basis**: The BRD puts keeping all existing functionality working in scope, which implies existing staff appointment functions behave as before, though it does not name those functions. Confirmed by the product owner during the inferred review (block o-FR-068)
- **Obligations**:
  - **FR-068.B1** [INFERRED] When staff book, edit or cancel an appointment, System MUST produce the same appointment outcome the Dental Clinic Management System produced for that staff action before reminders and patient responses were added _Evidence: BRD Scope (b0039)_

#### FR-069: Reject the cancellation or reschedule in the same way it rejects a…

- **AI tag**: DETERMINISTIC
- **Priority**: MUST
- **Basis**: The BRD requires consistency with the existing signed requirements, which implies patient changes follow the same booking rules as staff changes, though it does not list those rules. Confirmed by the product owner during the inferred review (block o-FR-069)
- **Obligations**:
  - **FR-069.B1** [INFERRED] When a patient cancellation or reschedule from a reminder breaks a booking rule of the signed requirements, System MUST reject the cancellation or reschedule in the same way it rejects a staff change that breaks that booking rule _Evidence: BRD Scope (b0040)_

#### FR-070: Leave the existing appointment and patient records unchanged

- **AI tag**: DETERMINISTIC
- **Priority**: MUST
- **Basis**: Keeping existing functionality working, as the BRD scope requires, implies that a failed reminder or patient response does not alter existing records. Confirmed by the product owner during the inferred review (block o-FR-070)
- **Obligations**:
  - **FR-070.B1** [INFERRED] When sending a reminder or processing a patient response fails to complete, System MUST leave the existing appointment and patient records unchanged _Evidence: BRD Scope (b0039)_

## 5. Use Case Analysis

### 5.1 Actors & System Boundary

#### System actors

- **Patient**: the primary actor. The Patient has an upcoming appointment booked in the Dental Clinic Management System. The Patient receives automated appointment reminders by email and SMS, opens a reminder and reads the appointment details. From the reminder, the Patient chooses to confirm, cancel or reschedule the appointment, and when rescheduling picks another time. _Evidence: BRD Journey 1 (b0021, b0026)_

#### System boundary

**Includes**

- the boundary covers the reminders and the Patient's confirm, cancel and reschedule actions on an existing appointment. Existing functionality of the Dental Clinic Management System stays inside the system unchanged, consistent with the existing signed requirements and architecture. Changes to that functionality are out of scope.

_Evidence: BRD Scope (b0039, b0040, b0042)_

### 5.2 System Context Diagram

![System context](diagrams/requirements-specification.spec/dgm-context.svg)

- **External systems**: Patient

### 5.3 Use Case Specifications

#### 5.3.1 Automated appointment reminders

![Automated appointment reminders](diagrams/requirements-specification.spec/dgm-automated-appointment-reminders.svg)

##### UC-017: Patient is reminded of an upcoming appointment

- **Actors**: Patient
- **Parent requirements**: FR-052, FR-053, FR-054, FR-055, FR-056, FR-057
- **Goal**: The patient is reminded of an upcoming appointment by email and SMS without any clinic staff action.
- **Preconditions**: The patient has an upcoming appointment booked in the Dental Clinic Management System, with an email address and mobile number on file.
- **Success scenario**:
  1. The System identifies an upcoming appointment that is due a reminder.
  2. The System checks the patient's email address and mobile number on file.
     - **2a** (exception) The patient's email address is missing or invalid
       - **2a1** The System skips the email reminder, records the reason, and continues with the SMS reminder.
     - **2b** (exception) The patient's mobile number is missing or invalid
       - **2b1** The System skips the SMS reminder, records the reason, and continues with the email reminder.
  3. The System sends the patient an email reminder with the appointment details.
     - **3a** (exception) Email delivery fails
       - **3a1** The System records the failed email delivery so staff can see the patient was not reminded by email.
  4. The System sends the patient an SMS reminder with the appointment details.
     - **4a** (exception) SMS delivery fails
       - **4a1** The System records the failed SMS delivery so staff can see the patient was not reminded by SMS.
  5. The System records that both reminders were sent for the appointment.
  6. The Patient receives the reminders and reads the appointment details.
- **Postconditions**: The appointment records which reminders were sent, skipped or failed, for each channel.
- **Source**: INPUT
- **Basis**: The BRD says patients receive email and SMS reminders of upcoming appointments without anyone at the clinic sending them

_Evidence: BRD Key Features (b0014, b0015)_

#### 5.3.2 Patient confirm, cancel and reschedule

![Patient confirm, cancel and reschedule](diagrams/requirements-specification.spec/dgm-patient-confirm-cancel-and-reschedule.svg)

##### UC-018: Patient confirms an appointment

- **Actors**: Patient
- **Parent requirements**: FR-058, FR-059, FR-060, FR-066, FR-067
- **Goal**: The patient confirms from a reminder that they will attend the appointment.
- **Preconditions**: The patient has an upcoming, active appointment and a reminder for it has been sent.
- **Success scenario**:
  1. The patient opens the reminder and reads the appointment details.
  2. The patient chooses to confirm the appointment.
  3. The system checks that the response matches the reminder sent for the patient's appointment.
     - **3a** (exception) The response does not match the reminder; the system rejects it and the appointment is unchanged.
  4. The system checks that the appointment is upcoming and not cancelled.
     - **4a** (exception) The appointment is already cancelled or past; the system rejects the confirmation and tells the patient why.
  5. The system marks the appointment as confirmed in the booking records.
     - **5a** (exception) The booking record update fails; the system leaves the appointment unchanged and tells the patient the confirmation was not applied.
  6. The system acknowledges the confirmation to the patient.
- **Postconditions**: The appointment is recorded as confirmed in the booking records where staff see it.
- **Source**: INPUT
- **Basis**: The BRD says a patient can confirm attendance from a reminder and the system updates the appointment

_Evidence: BRD Key Features; Journey 1 (b0016, b0025, b0027)_

##### UC-019: Patient cancels an appointment

- **Actors**: Patient
- **Parent requirements**: FR-058, FR-061, FR-062, FR-066, FR-067
- **Goal**: The patient cancels the appointment from a reminder.
- **Preconditions**: The patient has an upcoming, active appointment and a reminder for it has been sent.
- **Success scenario**:
  1. The patient opens the reminder and reads the appointment details.
  2. The patient chooses to cancel the appointment.
  3. The system checks that the response matches the reminder sent for the patient's appointment.
     - **3a** (exception) The response does not match the reminder; the system rejects it and the appointment is unchanged.
  4. The system checks that the appointment is upcoming and not already cancelled.
     - **4a** (exception) The appointment is already cancelled or past; the system rejects the cancellation and tells the patient why.
  5. The system cancels the appointment and releases its slot in the booking records.
     - **5a** (exception) The booking record update fails; the system leaves the appointment unchanged and tells the patient the cancellation was not applied.
  6. The system acknowledges the cancellation to the patient.
- **Postconditions**: The appointment is recorded as cancelled and its slot is available for booking.
- **Source**: INPUT
- **Basis**: The BRD says a patient can cancel the appointment from a reminder and the system updates it

_Evidence: BRD Key Features; Journey 1 (b0017, b0025, b0027)_

##### UC-020: Patient reschedules an appointment

- **Actors**: Patient
- **Parent requirements**: FR-058, FR-063, FR-064, FR-065, FR-066, FR-067
- **Goal**: The patient moves the appointment to another available time from a reminder.
- **Preconditions**: The patient has an upcoming, active appointment and a reminder for it has been sent.
- **Success scenario**:
  1. The patient opens the reminder and reads the appointment details.
  2. The patient chooses to reschedule the appointment.
  3. The system checks that the response matches the reminder sent for the patient's appointment.
     - **3a** (exception) The response does not match the reminder; the system rejects it and the appointment is unchanged.
  4. The system shows the patient the available appointment slots.
  5. The patient selects a new slot.
  6. The system moves the appointment to the selected slot and releases the original slot in the booking records.
     - **6a** (exception) The selected slot is no longer available; the system rejects it, keeps the original appointment and asks the patient to choose another slot.
     - **6b** (exception) The booking record update fails; the system leaves the appointment unchanged and tells the patient the reschedule was not applied.
  7. The system acknowledges the new appointment time to the patient.
- **Postconditions**: The appointment is recorded at the new time and the original slot is available for booking.
- **Source**: INPUT
- **Basis**: The BRD says a patient can move the appointment to another time from a reminder by picking a new time, and the system updates it

_Evidence: BRD Key Features; Journey 1 (b0018, b0026, b0027)_

## 6. Risks & Mitigations

| ID | Risk | Likelihood | Impact | Mitigation | Evidence |
| --- | --- | --- | --- | --- | --- |
| R-001 | Reminder changes break existing Dental Clinic Management System functionality |  |  | keep all existing functionality working and check it against the signed requirements and architecture (BRD Scope, b0039, b0040). |  |
| R-002 | A patient's cancel or reschedule from a reminder does not update the appointment in the Dental Clinic Management System |  |  | the system updates the appointment so it is confirmed, cancelled or moved according to the patient's choice (BRD Journey 1, b0027, b0028). |  |
| R-003 | A patient gets a reminder on a channel they have not consented to |  |  | send reminders only on channels for which consent has been recorded. |  |
| R-004 | Front desk staff do not learn of cancellations or reschedules made from a reminder. Open issue |  |  | the BRD does not decide whether or how the front desk is notified; the run owner must decide. |  |
| R-005 | The patient reschedules to a time that is no longer free |  |  | the patient picks another time for the appointment, and the system updates the booking only for the chosen time (BRD Journey 1, b0026, b0027). |  |

## 7. Constraints

- **C-001** All existing functionality of the Dental Clinic Management System must keep working (BRD Scope, b0039).
- **C-002** The feature must stay consistent with the existing signed requirements and architecture (BRD Scope, b0040).
- **C-003** Changes to existing functionality of the Dental Clinic Management System are out of scope, because existing functionality must be preserved (BRD Scope, b0042).
- **C-004** Reminders are sent by email and by SMS (BRD Scope, b0034, b0035)

## 8. Assumptions

- **A-001** Patients receive reminders only on channels for which consent has been recorded. Basis: The open questions state this as a rule, and the spec treats it as expected behaviour.
- **A-002** Each patient receives one reminder per appointment on each consented channel, sent ahead of the appointment. Basis: The BRD leaves reminder timing and frequency open, and the owner chose to skip the question.
- **A-003** Open issue: the BRD does not decide how far ahead of an appointment reminders are sent; the run owner must decide.
- **A-004** Cancellations and reschedules made from a reminder are visible to the front desk through the updated appointment in the Dental Clinic Management System. Basis: The BRD leaves front desk notification open, and journey step b0027 updates the appointment in the system.

## 9. AI Triage

| Tag | Requirements |
| --- | --- |
| Deterministic | 19 |
| AI candidate | 0 |
| Hybrid | 0 |
| Unclear | 0 |

- **DETERMINISTIC**: 19 requirements across Automated appointment reminders, Patient confirm, cancel and reschedule, Existing system functionality preservation

## 10. Glossary

_Not stated._

## 11. Traceability Matrix

| Requirement | Module | Priority | Use cases | BRD blocks | Source |
| --- | --- | --- | --- | --- | --- |
| FR-052 | Automated appointment reminders | MUST | UC-017 | b0014 | INPUT |
| FR-053 | Automated appointment reminders | MUST | UC-017 | b0015 | INPUT |
| FR-054 | Automated appointment reminders | SHOULD | UC-017 | none | INFERRED |
| FR-055 | Automated appointment reminders | SHOULD | UC-017 | none | INFERRED |
| FR-056 | Automated appointment reminders | SHOULD | UC-017 | none | INFERRED |
| FR-057 | Automated appointment reminders | SHOULD | UC-017 | none | INFERRED |
| FR-058 | Patient confirm, cancel and reschedule | MUST | UC-018, UC-019, UC-020 | none | INFERRED |
| FR-059 | Patient confirm, cancel and reschedule | MUST | UC-018 | none | INFERRED |
| FR-060 | Patient confirm, cancel and reschedule | SHOULD | UC-018 | none | INFERRED |
| FR-061 | Patient confirm, cancel and reschedule | MUST | UC-019 | none | INFERRED |
| FR-062 | Patient confirm, cancel and reschedule | SHOULD | UC-019 | none | INFERRED |
| FR-063 | Patient confirm, cancel and reschedule | MUST | UC-020 | b0018, b0026 | INPUT |
| FR-064 | Patient confirm, cancel and reschedule | MUST | UC-020 | none | INFERRED |
| FR-065 | Patient confirm, cancel and reschedule | SHOULD | UC-020 | none | INFERRED |
| FR-066 | Patient confirm, cancel and reschedule | MUST | UC-018, UC-019, UC-020 | none | INFERRED |
| FR-067 | Patient confirm, cancel and reschedule | SHOULD | UC-018, UC-019, UC-020 | none | INFERRED |
| FR-068 | Existing system functionality preservation | MUST | none | none | INFERRED |
| FR-069 | Existing system functionality preservation | MUST | none | none | INFERRED |
| FR-070 | Existing system functionality preservation | MUST | none | none | INFERRED |

## 12. Open Issues

- Part of the BRD could not be turned into requirements, so nothing from it is in the spec yet. 19 spans, by section: Problem 1: Patients are not reminded of upcoming appointments automatically: "**Who is affected:** Patients of the dental clinic and the clinic that books...", "**Impact:** The existing Dental Clinic Management System offers no automated...", "**How this product solves it:** The system sends each patient automated..."; Problem 2: Patients cannot act on an appointment from a reminder: "**Who is affected:** Patients of the dental clinic", "**Impact:** The existing Dental Clinic Management System gives patients no...", "**How this product solves it:** Each reminder lets the patient confirm,..."; Journey 1: Patient responds to an appointment reminder: "Journey 1: Patient responds to an appointment reminder", "**Trigger:** The patient has an upcoming appointment booked in the Dental...", "The system sends the patient a reminder of the appointment by email and SMS.", "The patient opens the reminder and reads the appointment details.", "The patient chooses to confirm, cancel or reschedule the appointment.", "If rescheduling, the patient picks another time for the appointment.", "**Outcome:** The appointment in the system is confirmed, cancelled or moved..."; Success Criteria: "Patients miss fewer appointments after reminders go live, measured by count...", "Patients use reminders to confirm, cancel or reschedule their appointments,..."; Scope: "Patients confirming an appointment from a reminder.", "Patients cancelling an appointment from a reminder.", "Patients rescheduling an appointment from a reminder."; Assumptions & Open Questions: "#; Item; Risk / Impact; Owner 1; Question: Beyond email and SMS reminders and...". (open (not decided, nobody was asked): The spec does not say which reading holds until the owner decides.)
- The BRD does not decide how far ahead of an appointment reminders are sent or how many reminders each Patient receives. The run owner must decide.
- The BRD does not decide whether or how the front desk is notified when a Patient cancels or reschedules from a reminder. The run owner must decide.
- The BRD does not say whether the clinic front desk is notified when a Patient cancels or reschedules from a reminder, so no secondary actor is defined for it. The run owner must decide this.
- The BRD names email and SMS as channels but names no external email or SMS delivery system, so no system actor is defined for them. The run owner must decide whether one is to be named.

## References

### Sources

- BRD (version 1)

### BRD references

- BRD Key Features: b0014, b0015, b0016, b0017, b0018
- BRD Key Features Journey 1: b0016, b0027, b0028, b0017, b0018, b0026
- BRD Key Features; Journey 1: b0018, b0026, b0016, b0025, b0027, b0017
- BRD Journey 1: b0027, b0021, b0026
- BRD Scope: b0039, b0040, b0042
