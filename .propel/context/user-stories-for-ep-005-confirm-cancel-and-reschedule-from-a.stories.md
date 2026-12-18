# User stories for EP-005: Confirm, cancel and reschedule from a reminder

## US-044: Patient confirms an upcoming appointment directly from its reminder

| Points | Epic | Requirements |
| --- | --- | --- |
| 3 | EP-005 | UC-018, FR-059, FR-066 |

As a patient, I want to confirm my upcoming appointment from the reminder I received, so that the clinic knows I will attend and staff see my appointment as confirmed.

### Acceptance criteria

**AC-1**  
Given a patient has received a reminder for an upcoming appointment that is not cancelled  
When the patient chooses to confirm the appointment from the reminder  
Then the appointment is marked as confirmed in the booking records and shows as confirmed where staff view the appointment

**AC-2**  
Given a patient has received a reminder for an upcoming appointment that is not cancelled  
When the patient's confirmation is applied  
Then the patient receives an acknowledgement that the appointment is confirmed

**AC-3**  
Given a confirmation response does not match the reminder sent for the patient's appointment  
When the response is received  
Then the confirmation is rejected and the appointment's status is unchanged in the booking records

**AC-4**  
Given the appointment named in the reminder has already been cancelled  
When the patient chooses to confirm it  
Then the confirmation is rejected, the appointment stays cancelled, and the patient is told the appointment is cancelled

**AC-5**  
Given the appointment named in the reminder is in the past  
When the patient chooses to confirm it  
Then the confirmation is rejected, the appointment is unchanged, and the patient is told the appointment has already passed

**AC-6**  
Given a patient confirms an upcoming appointment and the booking record update fails  
When the system tries to record the confirmation  
Then the appointment's status is unchanged in the booking records and the patient is told the confirmation was not applied

### Edge cases

- The response does not match the reminder sent for the patient's appointment, so it is rejected and nothing changes
- The appointment was cancelled after the reminder was sent
- The appointment time has passed before the patient confirms
- The booking record update fails, so the appointment stays unchanged and the patient is told the confirmation was not applied

## US-045: Patient is told why a cancelled or past appointment cannot be confirmed

| Points | Epic | Requirements |
| --- | --- | --- |
| 2 | EP-005 | UC-018, FR-060 |

As a patient, I want to be told why my confirmation was rejected when the appointment is already cancelled or in the past, so that I understand the appointment cannot be confirmed and am not misled into thinking I am booked.

### Acceptance criteria

**AC-1**  
Given a patient has a reminder for an appointment that has since been cancelled  
When the patient chooses to confirm the appointment from the reminder  
Then the confirmation is rejected, the appointment stays cancelled in the booking records, and the patient is told it cannot be confirmed because it is cancelled

**AC-2**  
Given a patient has a reminder for an appointment whose date and time have already passed  
When the patient chooses to confirm the appointment from the reminder  
Then the confirmation is rejected, the appointment is not marked as confirmed in the booking records, and the patient is told it cannot be confirmed because it is in the past

**AC-3**  
Given a patient has a reminder for an upcoming appointment that is not cancelled  
When the patient chooses to confirm the appointment from the reminder  
Then no rejection reason is shown and the appointment is recorded as confirmed in the booking records

### Edge cases

- The appointment is cancelled after the reminder was sent but before the patient confirms.
- The appointment time passes between the reminder being sent and the patient confirming.
- An appointment that is both cancelled and in the past is still rejected with a reason given to the patient.
- A rejected confirmation never changes the appointment's status in the booking records.

Depends on: US-044

## US-046: Cancel an appointment from its reminder and free the slot

| Points | Epic | Requirements |
| --- | --- | --- |
| 3 | EP-005 | UC-019, FR-061, FR-066 |

As a patient, I want to cancel my upcoming appointment directly from its reminder, so that the time slot is freed for others and the clinic sees I will not attend.

### Acceptance criteria

**AC-1**  
Given a patient has an upcoming appointment that is not cancelled and has received a reminder for it  
When the patient chooses to cancel the appointment from that reminder  
Then the appointment is recorded as cancelled in the booking records

**AC-2**  
Given a patient has cancelled an upcoming appointment from its reminder  
When another booking is attempted for the same time slot  
Then the time slot is offered as available for booking

**AC-3**  
Given a patient has an upcoming appointment that is not cancelled and has received a reminder for it  
When the patient cancels the appointment from that reminder  
Then the patient receives an acknowledgement that the appointment was cancelled

**AC-4**  
Given a patient has cancelled an appointment from its reminder  
When clinic staff view the appointment in the existing booking records  
Then the appointment shows the status cancelled

**AC-5**  
Given a patient sends a cancellation response that does not match the reminder sent for their appointment  
When the system receives the response  
Then the cancellation is rejected and the appointment status is unchanged

**AC-6**  
Given a patient's appointment is already cancelled or is in the past  
When the patient chooses to cancel it from the reminder  
Then the cancellation is rejected and the patient is told whether the appointment is already cancelled or past

**AC-7**  
Given a patient cancels an upcoming appointment from its reminder and the booking record update fails  
When the system tries to apply the cancellation  
Then the appointment remains unchanged with its slot still held and the patient is told the cancellation was not applied

### Edge cases

- The cancellation response does not match the reminder sent for the patient's appointment
- The appointment is already cancelled
- The appointment is in the past
- The booking record update fails, so the appointment and its slot stay unchanged

## US-047: Refuse cancelling an appointment that is already cancelled or past

| Points | Epic | Requirements |
| --- | --- | --- |
| 2 | EP-005 | UC-019, FR-062 |

As a patient, I want to be told when an appointment I try to cancel from a reminder can no longer be cancelled, so that I know my cancellation was not applied and why, and the clinic's booking records stay accurate.

### Acceptance criteria

**AC-1**  
Given a patient has a reminder for an appointment that is already recorded as cancelled  
When the patient chooses to cancel the appointment from the reminder  
Then the appointment remains recorded as cancelled with no change, and the patient is told this appointment can no longer be cancelled

**AC-2**  
Given a patient has a reminder for an appointment whose date and time have already passed  
When the patient chooses to cancel the appointment from the reminder  
Then the appointment record is unchanged, no slot is released, and the patient is told this appointment can no longer be cancelled

**AC-3**  
Given a patient has a reminder for an upcoming appointment that is not cancelled  
When the patient chooses to cancel the appointment from the reminder  
Then the cancellation is not refused as no longer cancellable, and the appointment is recorded as cancelled

### Edge cases

- The appointment is already cancelled, for example by staff, before the patient responds to the reminder.
- The appointment time passes between the reminder being sent and the patient asking to cancel.
- The patient asks to cancel the same appointment a second time after a successful cancellation.

Depends on: US-046

## US-048: Patient picks a new appointment time from a reminder

| Points | Epic | Requirements |
| --- | --- | --- |
| 3 | EP-005 | UC-020, FR-063 |

As a patient, I want to choose another available time for my appointment directly from the reminder, so that I can move my appointment to a time that suits me without contacting the clinic.

### Acceptance criteria

**AC-1**  
Given a patient has received a reminder for an upcoming appointment  
When the patient chooses to reschedule from that reminder  
Then the available appointment slots are shown to the patient

**AC-2**  
Given a patient who chose to reschedule from a reminder is shown the available slots  
When the patient selects an available slot  
Then the booking records show the appointment at the selected time, the original slot is available for booking, and the patient receives an acknowledgement stating the new appointment time

**AC-3**  
Given a patient sends a reschedule response that does not match the reminder sent for their appointment  
When the response is received  
Then the response is rejected and the appointment remains at its original time in the booking records

**AC-4**  
Given a patient has selected a slot that has since become unavailable  
When the patient submits the selection  
Then the selection is rejected, the original appointment is kept, and the patient is asked to choose another slot

**AC-5**  
Given a patient has selected an available slot  
When the booking record update fails  
Then the appointment remains at its original time and the patient is told the reschedule was not applied

### Edge cases

- The reschedule response does not match the reminder sent for the patient's appointment.
- The selected slot is taken by another change before the appointment is moved.
- The booking record update fails partway, which must leave the appointment unchanged.

## US-049: Patient's appointment moves to the newly chosen slot

| Points | Epic | Requirements |
| --- | --- | --- |
| 3 | EP-005 | UC-020, FR-064, FR-066 |

As a patient, I want my appointment moved to the available slot I selected from the reminder, so that I can attend at a time that suits me while the clinic's booking records show the new time.

### Acceptance criteria

**AC-1**  
Given A patient has selected an available slot to reschedule their appointment from a reminder  
When The reschedule is applied  
Then The appointment is recorded at the selected slot in the booking records

**AC-2**  
Given A patient has selected an available slot to reschedule their appointment  
When The reschedule is applied  
Then The original slot is shown as available for booking

**AC-3**  
Given A patient's appointment has been moved to the selected slot  
When The move completes  
Then The patient receives an acknowledgement stating the new appointment time

**AC-4**  
Given A patient's reschedule has been applied  
When Staff view the appointment in the existing booking records  
Then The appointment shows the new time and its rescheduled status

**AC-5**  
Given A patient has selected a slot that has since been taken  
When The reschedule is attempted  
Then The selection is rejected, the original appointment is kept, and the patient is asked to choose another slot

**AC-6**  
Given A patient has selected an available slot  
When The booking record update fails  
Then The appointment stays at its original time and the patient is told the reschedule was not applied

### Edge cases

- The selected slot becomes unavailable between selection and the move; the original appointment is kept and the patient is asked for another slot.
- The booking record update fails; the appointment is unchanged and the patient is told the reschedule was not applied.
- The original slot must not be released unless the appointment has moved to the new slot.

Depends on: US-048

## US-050: Keep my appointment when my chosen new slot is taken

| Points | Epic | Requirements |
| --- | --- | --- |
| 2 | EP-005 | UC-020, FR-065 |

As a patient, I want to keep my current appointment and be asked to pick another slot when the slot I selected is no longer available, so that I never lose my booking because someone else took the time I chose.

### Acceptance criteria

**AC-1**  
Given a patient is rescheduling a booked appointment from a matching reminder and has been shown the available slots  
When the patient selects a slot that is no longer available  
Then the system rejects the selection and the appointment stays in the booking records at its original time

**AC-2**  
Given a patient's selected reschedule slot has been rejected because it is no longer available  
When the rejection is shown to the patient  
Then the patient is asked to choose another slot

**AC-3**  
Given a patient's first selected slot was rejected as no longer available and the patient was asked to choose another slot  
When the patient selects a different slot that is still available  
Then the appointment moves to the newly selected slot and the original slot is released

### Edge cases

- The slot becomes unavailable between the patient seeing the list of available slots and selecting it.
- The original slot must not be released when the selected slot is rejected.
- The patient's second choice may also be taken, and the original appointment must still be kept.

Depends on: US-049

## US-051: No slot is booked twice when patient and staff change bookings together

| Points | Epic | Requirements |
| --- | --- | --- |
| 5 | EP-005 | NFR-061, TR-058, TR-060 |

As a patient, I want my cancellation or reschedule to follow the clinic's own booking rules and never take a slot someone else already holds, so that my appointment is either moved safely or left as it was, and the clinic never has two patients in one slot.

### Acceptance criteria

**AC-1**  
Given a patient has a booked appointment and a free slot is shown to them for reschedule  
When the patient reschedules to that slot while a staff member books the same slot for another patient at the same moment  
Then only one of the two changes holds the slot, and the slot shows exactly one appointment in the clinic's booking records

**AC-2**  
Given a patient is rescheduling and the chosen slot is taken by a staff change before the patient's change completes  
When the patient's reschedule is applied  
Then the patient's original appointment stays at its original time with its original status, and the new slot is not assigned to the patient

**AC-3**  
Given a patient reschedules to a free slot and no other change competes for it  
When the reschedule is applied  
Then the appointment shows at the new time and the original slot shows as free, with no moment where the patient holds both or neither

**AC-4**  
Given a patient's cancellation or reschedule would break a booking rule that also applies to staff changes  
When the patient's response is applied  
Then the change is refused and the original appointment is left unchanged, the same as when staff attempt that change

**AC-5**  
Given a patient cancels or reschedules an appointment from a reminder  
When the change is applied successfully  
Then clinic staff see the resulting status and time in the appointment view they already use

**AC-6**  
Given a patient cancels an appointment while a staff member changes the same appointment at the same moment  
When both changes are applied  
Then the appointment ends in the state of only one of the two changes, and its slot is never shown as both free and booked

### Edge cases

- A patient reschedule and a staff booking compete for the same slot at the same time
- The newly chosen slot is claimed by someone else before the patient's reschedule completes
- A patient cancellation runs alongside a staff change to the same appointment
- A patient change breaks a booking rule that also applies to staff changes
- The claim of the new slot fails after the patient has chosen it, so the original slot must not be released

Depends on: US-046, US-049

## US-052: Reject a patient response that does not match the reminder

| Points | Epic | Requirements |
| --- | --- | --- |
| 2 | EP-005 | FR-058 |

As a patient, I want my reminder response to be rejected when it does not match the reminder sent for my appointment, so that no appointment is changed by a response that was not meant for it.

### Acceptance criteria

**AC-1**  
Given a patient has been sent a reminder for an upcoming appointment  
When the patient sends a confirmation that does not match that reminder  
Then the response is rejected and the appointment's status is the same as before the response

**AC-2**  
Given a patient has been sent a reminder for an upcoming appointment  
When the patient sends a cancellation that does not match that reminder  
Then the response is rejected and the appointment and its time slot stay booked as before

**AC-3**  
Given a patient has been sent a reminder for an upcoming appointment  
When the patient sends a reschedule request that does not match that reminder  
Then the response is rejected and the appointment keeps its original time with no new slot claimed

**AC-4**  
Given a patient has been sent a reminder for an upcoming appointment and staff can see the booking records  
When a response that does not match the reminder is rejected  
Then no appointment in the booking records shows any change from that response

### Edge cases

- A response that refers to a different patient's appointment is rejected and neither appointment changes.
- A response that refers to an appointment other than the one the reminder was sent for is rejected and no appointment changes.
- A rejected mismatched response does not release, claim or move any time slot.

Depends on: US-044, US-046, US-048

## US-053: Patient is told when their reminder response could not be applied

| Points | Epic | Requirements |
| --- | --- | --- |
| 3 | EP-005 | FR-067 |

As a patient, I want to be told when my confirmation, cancellation or reschedule from a reminder could not be applied, so that I know my appointment is unchanged and do not wrongly believe my response took effect.

### Acceptance criteria

**AC-1**  
Given a patient has an upcoming appointment and the booking record cannot be updated  
When the patient confirms the appointment from its reminder  
Then the appointment's status in the booking records is the same as before the response, and the patient is told the response was not applied

**AC-2**  
Given a patient has an upcoming appointment and the booking record cannot be updated  
When the patient cancels the appointment from its reminder  
Then the appointment remains booked at its original time with its slot still held, and the patient is told the response was not applied

**AC-3**  
Given a patient has an upcoming appointment, has chosen an available new slot, and the booking record cannot be updated  
When the patient submits the reschedule from the reminder  
Then the appointment remains at its original time in the booking records, and the patient is told the response was not applied

**AC-4**  
Given a patient's response could not be applied because the booking record could not be updated  
When clinic staff view the appointment in the booking records  
Then staff see the appointment exactly as it was before the patient's response

### Edge cases

- The booking record cannot be updated during a confirmation: the appointment is not marked confirmed
- The booking record cannot be updated during a cancellation: the slot is not released and the appointment stays booked
- The booking record cannot be updated during a reschedule: the original appointment and slot are kept and the new slot is not left booked
- The patient must never receive a success acknowledgement for a response that was not applied

Depends on: US-044, US-046, US-049

## Stories

| Story ID | Title | Points | Status | Ready |
|---|---|---|---|---|
| US-044 | Patient confirms an upcoming appointment directly from its reminder | 3 | passed | Yes |
| US-045 | Patient is told why a cancelled or past appointment cannot be confirmed | 2 | passed | Yes |
| US-046 | Cancel an appointment from its reminder and free the slot | 3 | passed | Yes |
| US-047 | Refuse cancelling an appointment that is already cancelled or past | 2 | passed | Yes |
| US-048 | Patient picks a new appointment time from a reminder | 3 | passed | Yes |
| US-049 | Patient's appointment moves to the newly chosen slot | 3 | passed | Yes |
| US-050 | Keep my appointment when my chosen new slot is taken | 2 | passed | Yes |
| US-051 | No slot is booked twice when patient and staff change bookings together | 5 | passed | Yes |
| US-052 | Reject a patient response that does not match the reminder | 2 | passed | Yes |
| US-053 | Patient is told when their reminder response could not be applied | 3 | passed | Yes |

## Coverage

| Requirement | Stories |
|---|---|
| FR-058 | US-052 |
| FR-059 | US-044 |
| FR-060 | US-045 |
| FR-061 | US-046 |
| FR-062 | US-047 |
| FR-063 | US-048 |
| FR-064 | US-049 |
| FR-065 | US-050 |
| FR-066 | US-044, US-046, US-049 |
| FR-067 | US-053 |
| UC-018 | US-044, US-045 |
| UC-019 | US-046, US-047 |
| UC-020 | US-048, US-049, US-050 |
| NFR-061 | US-051 |
| TR-058 | US-051 |
| TR-060 | US-051 |

## Delivery order

1. US-044, US-046, US-048
2. US-045, US-047, US-049, US-052
3. US-050, US-051, US-053

## Not ready

Every story is ready.

## Dropped

None.

## Unresolved ids

None.

## Likely duplicates (advisory)

None.
