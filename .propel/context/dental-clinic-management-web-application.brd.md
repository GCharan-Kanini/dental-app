# Dental Clinic Management Web Application

## Description

A web application for dentists, receptionists and patients that manages registration, appointments, treatment records, prescriptions and billing for a dental clinic. It exists to stop double-booked and lost appointments, which the clinic currently tracks in a paper diary or wall calendar.

## Problems & Solutions

### Problem 1: Double-booked or lost appointments

**Who is affected:** The receptionist at the front desk first, and then the dentists and patients whose visits are affected.

**Impact:** Appointments tracked in a paper diary or wall calendar get booked twice for the same slot or lost, and the receptionist has to deal with the result.

**How this product solves it:** One shared booking calendar tied to each dentist's availability, so a slot cannot be given out twice and every appointment is recorded in one place.

## Key Features

- **Patient registration:** Register a patient and keep their details in one record.
- **Appointment booking:** Book, change and cancel appointments against a dentist's open slots.
- **Dentist availability:** Set and view when each dentist can be booked.
- **Appointment reminders:** Remind patients of their upcoming appointments.
- **Treatment history:** View and add the treatments a patient has received.
- **Prescriptions:** Write a prescription in the app and print it.
- **Billing and payment tracking:** Create bills for treatments and record which have been paid.
- **Administrative dashboard:** See a summary of clinic activity, including double-booked slots.
- **Role-based access:** Give dentists, receptionists, patients and administrators access to only what their role needs.
- **Desktop and mobile layouts:** Use every screen comfortably on a computer or a phone.

### User journeys

#### Journey 1: Receptionist books an appointment

![Receptionist books an appointment](diagrams/dental-clinic-management-web-application.brd/journey-1.svg)

**Actor:** Receptionist at the front desk

**Trigger:** A patient asks for an appointment.

1. Open the booking calendar.
2. Find the patient's record or register them.
3. Choose the dentist and view their available slots.
4. Select a free slot.
5. Confirm the booking.
6. Tell the patient the appointment is set.

**Outcome:** The appointment is recorded once in the shared calendar and cannot be double-booked.

#### Journey 2: Dentist prescribes after a treatment

![Dentist prescribes after a treatment](diagrams/dental-clinic-management-web-application.brd/journey-2.svg)

**Actor:** Dentist

**Trigger:** A patient has finished a treatment and needs a prescription.

1. Open the patient's record.
2. Review the treatment history.
3. Add the treatment performed.
4. Write the prescription.
5. Print the prescription for the patient.

**Outcome:** The treatment and prescription are saved in the patient's record and the patient has a printed copy.

## Success Criteria

- Double-booked slots recorded in a period fall compared with the paper-diary baseline, measured by count of double-booked slots per month in the app, compared with the paper-diary baseline. Target: To be confirmed

## Scope

**In:**

- Patient registration
- Appointment booking and dentist availability
- Appointment reminders
- Treatment history
- Prescriptions written and printed in the app
- Billing and payment tracking
- Administrative dashboard
- Role-based access for dentists, receptionists and patients
- Responsive layouts for desktop and mobile
- Paper diary and app running side by side for a set period after go-live

**Out:**

- Retiring the paper diary on go-live day (The owner chose to run the paper diary and the app side by side for a set period.)

## Assumptions & Open Questions

| # | Item | Risk / Impact | Owner |
|---|---|---|---|
| 1 | Question: What monthly number of double-booked or lost appointments counts as the app working, and what is the paper-diary baseline figure? | Without a target and baseline, success cannot be judged. | Practice owner |
| 2 | Question: How long will the paper diary and the app run side by side, and who decides when the paper diary stops? | A period that is too short or has no end leaves two sources of truth and keeps double-booking possible. | Practice owner |
| 3 | Question: Which country's health-data privacy rules must patient records and prescriptions follow in the first release? | Wrong rules could make the design non-compliant. | Practice owner |
| 4 | Question: Do you want billing, payment tracking and the administrative dashboard in the first release, or can any of them wait? | The answer given covered only prescriptions, so the first release scope for the rest is unclear. | Practice owner |
| 5 | Question: Should lost appointments be measured as well as double-booked slots, and if so how is a lost appointment recorded? | The chosen count covers only double-booked slots, so lost appointments would go unmeasured. | Practice owner |
| 6 | Question: Through what channel should appointment reminders reach patients, and how far ahead? | Reminders may not reach patients or may not reduce missed visits. | Practice owner |
| 7 | Question: Who besides the dentists, receptionists and patients needs access, such as an administrator for the dashboard? | Roles and permissions may be incomplete. | Practice owner |
| 8 | Assumption: Prescriptions are assumed to be in the first release, since the owner's answer said they are written and printed in the app. | If prescriptions are meant to be left out, scope is wrong. | Practice owner |
