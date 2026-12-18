# User stories for EP-003: Secure patient links and staff access

## US-028: Patient responds once to an appointment through a signed reminder link

| Points | Epic | Requirements |
| --- | --- | --- |
| 5 | EP-003 | NFR-063, TR-061 |

As a patient with an upcoming appointment, I want to act on my appointment once by opening the signed link in my reminder, without creating an account, so that I can respond to my booking easily while no one else can change it.

### Acceptance criteria

**AC-1**  
Given a patient has received a reminder with a signed link tied to that reminder and their appointment, and the appointment has not started  
When the patient opens the link and submits a response  
Then the response is applied to that appointment and to no other appointment

**AC-2**  
Given a patient has already submitted one response through the signed link for their appointment  
When a second response is submitted through the same link  
Then the response is rejected and the appointment is unchanged

**AC-3**  
Given a signed link for an appointment whose start time has passed  
When a response is submitted through that link  
Then the response is rejected and the appointment is unchanged

**AC-4**  
Given a link whose signature does not verify or that is not tied to the reminder for that appointment  
When a response is submitted through that link  
Then the response is rejected and no appointment is changed

**AC-5**  
Given the response links are signed for patient reminders  
When the code and container images are inspected  
Then no signing key is found in either

### Edge cases

- A response arrives exactly at the appointment start time and must be rejected because the link expires no later than the start.
- Two responses are submitted through the same link at nearly the same moment, and only one may be applied.
- A link has been altered so that it points at a different appointment or reminder.
- A response is submitted with no link at all.
- A valid link from one patient's reminder is used to try to change another appointment.

## US-029: Refuse a second response through an already used reminder link

| Points | Epic | Requirements |
| --- | --- | --- |
| 2 | EP-003 | NFR-063 |

As a patient, I want my reminder link to accept only my first response to the appointment, so that my appointment changes only once and no later use of the link can alter it.

### Acceptance criteria

**AC-1**  
Given a patient has already responded to an appointment through a signed reminder link  
When a second response is sent through the same link  
Then the response is refused and the appointment keeps the outcome of the first response

**AC-2**  
Given a signed reminder link has already applied one response to an appointment  
When a response that differs from the first is sent through that link  
Then the response is refused and no appointment shows any change

**AC-3**  
Given a signed reminder link has not yet been used and the appointment has not started  
When the patient sends a response through the link  
Then the response is applied to the appointment tied to that reminder

### Edge cases

- The same response is sent a second time through a used link; it is refused with no change to the appointment.
- Two responses arrive through the same unused link at almost the same moment; at most one is applied and the other is refused.
- A used link is opened after the appointment start time; the response is refused with no change to any appointment.

Depends on: US-028

## US-030: Refuse appointment responses made at or after the appointment start

| Points | Epic | Requirements |
| --- | --- | --- |
| 2 | EP-003 | NFR-063 |

As a patient, I want responses through my reminder link to stop being accepted once my appointment has started, so that no one can change my appointment through my link after it is too late to act on it.

### Acceptance criteria

**AC-1**  
Given a patient holds a valid, unused signed reminder link for an appointment whose start time has passed  
When the patient submits a response through that link  
Then the response is refused and the appointment shows the same status as before the attempt

**AC-2**  
Given a patient holds a valid, unused signed reminder link for an appointment that starts at the exact moment of the attempt  
When the patient submits a response through that link  
Then the response is refused and the appointment is unchanged

**AC-3**  
Given a patient holds a valid, unused signed reminder link for an appointment that has not yet started  
When the patient submits a response through that link before the start time  
Then the response is accepted and applied to the appointment

**AC-4**  
Given a patient's response through a signed link was refused because the appointment had started  
When clinic staff view the appointment and any other appointments  
Then no appointment shows a change from the refused response

### Edge cases

- A response arrives exactly at the appointment start time; it is refused.
- A link is opened before the start time but the response is submitted at or after the start time; it is refused.
- An unused link is used after the appointment start; it is refused even though no response has been applied yet.
- A refused response must not change the linked appointment or any other appointment.

Depends on: US-028

## US-031: Refuse altered or mismatched patient links without changing any appointment

| Points | Epic | Requirements |
| --- | --- | --- |
| 3 | EP-003 | NFR-063, NFR-064 |

As a patient, I want responses through links that were altered or not sent for my appointment to be refused, so that no one else can change my booking.

### Acceptance criteria

**AC-1**  
Given a reminder link was sent to a patient for their appointment, and its signature has been altered  
When a response is submitted through the altered link  
Then the response is refused and the appointment's status is unchanged

**AC-2**  
Given a validly signed link was sent for one patient's appointment  
When a response is submitted through that link for a different appointment  
Then the response is refused and neither appointment is changed

**AC-3**  
Given a validly signed link is not tied to the reminder it is presented with  
When a response is submitted through that link  
Then the response is refused and no appointment is changed

### Edge cases

- A response through a link that has already applied one response is refused with no change to any appointment.
- A response through a link after the appointment start time is refused with no change to any appointment.
- A response with no signature at all is refused with no change to any appointment.
- A link whose reminder or appointment no longer matches what it was sent for is refused.

Depends on: US-028

## US-032: Signed-in clinic staff see skipped reminder records

| Points | Epic | Requirements |
| --- | --- | --- |
| 3 | EP-003 | NFR-064, TR-061 |

As a clinic staff member, I want to see skipped reminder records after signing in through the existing system sign-in, so that I can follow up on reminders that were not sent while no one else can see those records.

### Acceptance criteria

**AC-1**  
Given a clinic staff member is signed in through the existing system sign-in and skipped reminder records exist  
When the staff member opens the skipped reminder records  
Then the skipped reminder records are shown to the staff member

**AC-2**  
Given a person is not signed in through the existing system sign-in  
When the person tries to open the skipped reminder records  
Then access is refused and no skipped reminder record is shown

**AC-3**  
Given a patient holds a valid signed single-use response link for their appointment  
When the patient uses that link to try to open the skipped reminder records  
Then access is refused and no skipped reminder record is shown

### Edge cases

- A staff sign-in session ends while skipped reminder records are being viewed, and the records must no longer be shown without signing in again.
- A valid patient link grants access only to the appointment it was sent for, never to reminder records.
- No skipped reminder records exist for the signed-in staff member to see.

## US-033: Signed-in clinic staff see failed reminder records

| Points | Epic | Requirements |
| --- | --- | --- |
| 2 | EP-003 | NFR-064 |

As a clinic staff member, I want to see failed reminder records after signing in through the existing sign-in, so that I can follow up on reminders that did not reach patients while no one else can see those records.

### Acceptance criteria

**AC-1**  
Given a clinic staff member is signed in through the existing system sign-in and at least one failed reminder record exists  
When the staff member opens the reminder records  
Then the failed reminder records are shown to the staff member

**AC-2**  
Given a person is not signed in through the existing system sign-in and failed reminder records exist  
When the person tries to view the failed reminder records  
Then access is refused and no failed reminder record is shown

**AC-3**  
Given a patient holds a signed response link sent for their appointment  
When the patient uses the link to try to view the failed reminder records  
Then access is refused and no failed reminder record is shown

### Edge cases

- A staff session that has ended or been signed out is treated as not signed in, and failed reminder records are not shown.
- A patient response link never gives access to reminder records, because each link is limited to the appointment it was sent for.
- When no failed reminder records exist, a signed-in staff member sees none and no other records are shown in their place.

## US-034: Patient response page and endpoints pass an OWASP ASVS Level 2 verification

| Points | Epic | Requirements |
| --- | --- | --- |
| 5 | EP-003 | NFR-067 |

As a patient responding to an appointment reminder, I want the public response page and its endpoints to meet OWASP ASVS Level 2, so that I can act on my appointment safely and attackers cannot misuse the page to change bookings.

### Acceptance criteria

**AC-1**  
Given the patient response page and its endpoints are ready for release  
When a verification against OWASP ASVS Level 2 is carried out on the page and its endpoints  
Then the verification report shows every applicable Level 2 requirement as passed, with no open failures

**AC-2**  
Given a request reaches a response endpoint without a valid signed single-use link for the reminder and appointment  
When the endpoint processes the request  
Then the response is rejected and no appointment is changed

**AC-3**  
Given a patient opens a valid reminder link on the public response page  
When the patient submits a response  
Then only the appointment tied to that link is updated and the page shows the outcome of the response

### Edge cases

- A request to an endpoint that bypasses the response page is still held to the Level 2 checks and rejected without a valid link
- A response that is not tied to a valid signed single-use link is rejected with no change to any appointment
- A verification finding that fails a Level 2 requirement blocks the story from being done until it is resolved
- The Level 2 requirement is inferred and must be confirmed with the business before verification scope is fixed

Depends on: US-028

## Stories

| Story ID | Title | Points | Status | Ready |
|---|---|---|---|---|
| US-028 | Patient responds once to an appointment through a signed reminder link | 5 | passed | Yes |
| US-029 | Refuse a second response through an already used reminder link | 2 | passed | Yes |
| US-030 | Refuse appointment responses made at or after the appointment start | 2 | passed | Yes |
| US-031 | Refuse altered or mismatched patient links without changing any appointment | 3 | passed | Yes |
| US-032 | Signed-in clinic staff see skipped reminder records | 3 | passed | Yes |
| US-033 | Signed-in clinic staff see failed reminder records | 2 | passed | Yes |
| US-034 | Patient response page and endpoints pass an OWASP ASVS Level 2 verification | 5 | passed | Yes |

## Coverage

| Requirement | Stories |
|---|---|
| NFR-063 | US-028, US-029, US-030, US-031 |
| NFR-064 | US-031, US-032, US-033 |
| NFR-067 | US-034 |
| TR-061 | US-028, US-032 |

## Delivery order

1. US-028, US-032, US-033
2. US-029, US-030, US-031, US-034

## Not ready

Every story is ready.

## Dropped

None.

## Unresolved ids

None.

## Likely duplicates (advisory)

- US-032 and US-033
