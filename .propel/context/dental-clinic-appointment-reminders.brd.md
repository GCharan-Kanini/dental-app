# Dental Clinic Appointment Reminders

## Description

An enhancement to the existing Dental Clinic Management System that sends patients automated appointment reminders by email and SMS. Patients can confirm, cancel or reschedule their appointments from those reminders. It builds on the existing signed requirements and architecture and keeps existing functionality working.

## Problems & Solutions

### Problem 1: Patients are not reminded of upcoming appointments automatically

**Who is affected:** Patients of the dental clinic and the clinic that books their appointments

**Impact:** The existing Dental Clinic Management System offers no automated email or SMS reminders for upcoming appointments.

**How this product solves it:** The system sends each patient automated reminders of their upcoming appointment by email and SMS.

### Problem 2: Patients cannot act on an appointment from a reminder

**Who is affected:** Patients of the dental clinic

**Impact:** The existing Dental Clinic Management System gives patients no way to confirm, cancel or reschedule an appointment from a reminder.

**How this product solves it:** Each reminder lets the patient confirm, cancel or reschedule the appointment, and the booking in the system is updated.

## Key Features

- **Automated email reminders:** Patients receive an email reminding them of their upcoming appointment without anyone at the clinic sending it.
- **Automated SMS reminders:** Patients receive a text message reminding them of their upcoming appointment without anyone at the clinic sending it.
- **Confirm appointment:** A patient can confirm from a reminder that they will attend their appointment.
- **Cancel appointment:** A patient can cancel their appointment from a reminder.
- **Reschedule appointment:** A patient can move their appointment to another time from a reminder.

### User journeys

#### Journey 1: Patient responds to an appointment reminder

![Patient responds to an appointment reminder](diagrams/dental-clinic-appointment-reminders.brd/journey-1.svg)

**Actor:** Patient

**Trigger:** The patient has an upcoming appointment booked in the Dental Clinic Management System.

1. The system sends the patient a reminder of the appointment by email and SMS.
2. The patient opens the reminder and reads the appointment details.
3. The patient chooses to confirm, cancel or reschedule the appointment.
4. If rescheduling, the patient picks another time for the appointment.
5. The system updates the appointment in the Dental Clinic Management System.

**Outcome:** The appointment in the system is confirmed, cancelled or moved according to the patient's choice.

## Success Criteria

- Patients miss fewer appointments after reminders go live, measured by count of missed appointments recorded in the Dental Clinic Management System. Target: To be confirmed
- Patients use reminders to confirm, cancel or reschedule their appointments, measured by count of confirmations, cancellations and reschedules made from reminders. Target: To be confirmed

## Scope

**In:**

- Automated appointment reminders sent to patients by email.
- Automated appointment reminders sent to patients by SMS.
- Patients confirming an appointment from a reminder.
- Patients cancelling an appointment from a reminder.
- Patients rescheduling an appointment from a reminder.
- Keeping all existing functionality of the Dental Clinic Management System working.
- Consistency with the existing signed requirements and architecture.

**Out:**

- Changes to existing functionality of the Dental Clinic Management System (The idea requires existing functionality to be preserved.)

## Assumptions & Open Questions

| # | Item | Risk / Impact | Owner |
|---|---|---|---|
| 1 | Question: Beyond email and SMS reminders and confirming, cancelling or rescheduling, what else should this enhancement include, and what should it leave out or leave for a later phase? | Without agreed boundaries the work may grow beyond what was intended or miss something expected. | Idea owner |
| 2 | Assumption: The main pain to fix first is patients missing appointments without notice, rather than staff time spent confirming appointments by phone; is that right? | If staff time is the real pain, the features and success measures would point the wrong way. | Idea owner |
| 3 | Assumption: Today the front desk phones patients before their appointments; is that how the clinic handles reminders now? | A wrong picture of today's process could miss what the reminders replace or must work alongside. | Idea owner |
| 4 | Assumption: Success is judged by the number of missed appointments per month; is that the figure the clinic will track? | Tracking the wrong figure would leave no agreed way to tell whether reminders worked. | Idea owner |
| 5 | Assumption: Phone numbers and emails in patient records are often out of date, which could stop reminders reaching patients; is that the biggest risk? | If contact details are stale, reminders will not arrive and missed appointments will not fall. | Idea owner |
| 6 | Assumption: The practice manager is the one who decides on and pays for adding automated reminders; is that correct? | Approval and sign-off could stall if the wrong person is treated as the decision maker. | Idea owner |
| 7 | Assumption: Both SMS and email reminders belong in the first release rather than one channel waiting for a later phase; is that right? | Building both channels at once may delay the release if only one was needed first. | Idea owner |
| 8 | Assumption: Each patient's consent for each channel must be recorded before any reminder is sent on that channel; is that the rule the clinic must follow? | Sending without the required consent could breach messaging rules; requiring consent that is not needed could block reminders. | Idea owner |
| 9 | Assumption: Only the consent and messaging rules of the one country where the clinic is based apply; is that so, and which country is it? | Applying the wrong country's rules could make reminders non-compliant. | Idea owner |
| 10 | Assumption: The monthly missed-appointment count will be compared with the same month last year; is that the right comparison? | A poor baseline could make the result look better or worse than it is. | Idea owner |
| 11 | Assumption: Any drop below last year's same-month missed count counts as success; is that the target, or should a larger fall be required? | Without an agreed target the clinic cannot say whether the reminders succeeded. | Idea owner |
| 12 | Question: How many confirmations, cancellations and reschedules made from reminders would show patients are using them? | Without a target the uptake of the reply options cannot be judged. | Idea owner |
| 13 | Question: How long before an appointment should reminders be sent, and how many reminders should each patient get? | Reminders sent too early, too late or too often may fail to prevent missed appointments or annoy patients. | Idea owner |
| 14 | Question: When a patient cancels or reschedules from a reminder, should the front desk be told, and how? | Staff may not know about changes and the freed or moved slot may be mishandled. | Idea owner |
