# User stories for EP-006: Patient response page experience

## US-054: Patient confirms an appointment from the reminder link

| Points | Epic | Requirements |
| --- | --- | --- |
| 3 | EP-006 | TR-052, NFR-055 |

As a patient, I want to open the response page from my reminder and confirm my appointment, so that the clinic knows I will attend without me having to call.

### Acceptance criteria

**AC-1**  
Given a patient has a reminder for an upcoming appointment  
When the patient opens the reminder link  
Then the response page shows the appointment with confirm, cancel and reschedule options

**AC-2**  
Given a patient is on the response page for an upcoming appointment  
When the patient chooses confirm  
Then the page shows that the appointment is confirmed and the appointment's status is recorded as confirmed

**AC-3**  
Given patients open response pages from reminder links under normal load  
When page load times are measured over a sample of requests  
Then at least 95% of requests show the response page within 2 seconds

**AC-4**  
Given patients confirm appointments from the response page under normal load  
When the time from choosing confirm to the confirmation being applied is measured over a sample of requests  
Then at least 95% of confirmations are applied and shown within 2 seconds

### Edge cases

- The patient chooses confirm more than once for the same appointment.
- Page load or confirmation takes longer than 2 seconds on a slow connection.
- The patient opens the response page on a mobile browser.

## US-055: Patient cancels an appointment from the reminder response page

| Points | Epic | Requirements |
| --- | --- | --- |
| 3 | EP-006 | TR-052, NFR-055 |

As a patient, I want to open the response page from my reminder link and cancel my appointment, so that the clinic knows I will not attend without me having to call.

### Acceptance criteria

**AC-1**  
Given a patient has a reminder for an upcoming appointment  
When the patient opens the reminder link  
Then the response page shows the appointment and offers confirm, cancel and reschedule options

**AC-2**  
Given a patient is on the response page for an upcoming appointment  
When the patient chooses cancel  
Then the appointment is recorded as cancelled and the page shows that the cancellation was applied

**AC-3**  
Given a set of patients open response pages from reminder links  
When each patient's page loads  
Then at least 95% of the page loads complete within 2 seconds

**AC-4**  
Given a set of patients cancel appointments from the response page  
When each cancellation is submitted  
Then at least 95% of the cancellations are applied and shown as cancelled within 2 seconds

### Edge cases

- The cancellation takes longer than 2 seconds to apply, which counts against the 95% target.
- The page loads slowly on a mobile connection and takes longer than the 2-second target.

## US-056: Patient reschedules an appointment by picking a new slot

| Points | Epic | Requirements |
| --- | --- | --- |
| 5 | EP-006 | TR-052, NFR-055 |

As a patient, I want to see the available slots on the response page and pick one to move my appointment, so that I can change my appointment quickly from my phone without calling the clinic.

### Acceptance criteria

**AC-1**  
Given a patient has opened the response page from a reminder link for an upcoming appointment  
When the patient chooses to reschedule  
Then a list of available slots to choose from is shown on the response page

**AC-2**  
Given a patient is on the response page and has chosen to reschedule  
When the patient picks one of the listed slots and submits the change  
Then the response page shows the appointment with the newly chosen date and time

**AC-3**  
Given a performance test sends repeated reschedule requests to the response page  
When the available slots are requested  
Then at least 95% of requests list the available slots within 3 seconds

**AC-4**  
Given a performance test submits repeated reschedules to a chosen slot  
When each reschedule is applied  
Then at least 95% of reschedules are applied within 2 seconds

**AC-5**  
Given a patient follows a reminder link to the response page  
When the page loads  
Then at least 95% of page loads complete within 2 seconds and offer confirm, cancel and reschedule options

### Edge cases

- No slots are available when the patient chooses to reschedule.
- Slot listing takes longer than 3 seconds or applying the change takes longer than 2 seconds.
- The patient leaves the slot list without picking a slot, so the appointment stays unchanged.

## US-057: Patient sees only appointment basics in reminders and response page

| Points | Epic | Requirements |
| --- | --- | --- |
| 2 | EP-006 | NFR-065 |

As a patient, I want my appointment reminders and response page to show only the date, time, clinic and my response options, so that no clinical details about me are exposed through messages or a page others might see.

### Acceptance criteria

**AC-1**  
Given a patient has an upcoming appointment that has clinical details recorded against it  
When a reminder message is sent to the patient  
Then the reminder shows the appointment date, time, clinic and response options, and contains no clinical details

**AC-2**  
Given a patient has received a reminder for an appointment that has clinical details recorded against it  
When the patient opens the response page from the reminder link  
Then the page shows only the appointment date, time, clinic and the confirm, cancel and reschedule options, and shows no clinical details

**AC-3**  
Given a patient is choosing a new slot on the response page for an appointment with clinical details recorded  
When the list of available reschedule slots is shown  
Then each slot shows only a date, time and clinic, and no clinical details appear on the page

### Edge cases

- The appointment has clinical details recorded; none may appear in the reminder or on the response page.
- A reminder is sent by email as well as by text message; both channels follow the same limit.
- The page shows a result after the patient confirms, cancels or reschedules; that result also shows only date, time, clinic and the response taken.

Depends on: US-054

## US-058: Patient uses an accessible response page and reminder email

| Points | Epic | Requirements |
| --- | --- | --- |
| 5 | EP-006 | NFR-071 |

As a patient who uses assistive technology, I want to read the reminder email and respond on the response page with my assistive technology, so that I can confirm, cancel or reschedule my appointment whatever my ability.

### Acceptance criteria

**AC-1**  
Given a patient has received a reminder email for an appointment  
When the reminder email content is checked against WCAG 2.2 AA  
Then no WCAG 2.2 AA success criterion fails for the email content

**AC-2**  
Given a patient opens the response page from a reminder link  
When the response page is checked against WCAG 2.2 AA, including the confirm, cancel and reschedule options and slot selection  
Then no WCAG 2.2 AA success criterion fails for the page

**AC-3**  
Given a patient using only a keyboard is on the response page  
When the patient confirms the appointment without a mouse  
Then the confirmation is applied and the result is announced to the patient

**AC-4**  
Given a patient using a screen reader is on the response page for a reschedule  
When the patient moves through the listed slots and selects one  
Then each slot's date and time is read out and the chosen slot is applied to the appointment

### Edge cases

- Page shown on a mobile browser 360 px wide must still meet WCAG 2.2 AA.
- No reschedule slots available: the message must be readable by assistive technology.
- Patient enlarges text: the response options and the appointment date, time and clinic stay readable and usable.
- Error after a cancel or reschedule attempt must be announced to assistive technology, not shown only visually.

Depends on: US-054, US-055, US-056

## US-059: Patient uses the response page on a small phone over slow connections

| Points | Epic | Requirements |
| --- | --- | --- |
| 3 | EP-006 | NFR-072 |

As a patient, I want to open and use the reminder response page on my phone's current mobile browser, even on a narrow screen and a slow connection, so that I can answer my appointment reminder from wherever I am without the page failing to load or fit.

### Acceptance criteria

**AC-1**  
Given a patient opens the response page from a reminder link on a current mobile browser with a 360 px wide screen  
When the page finishes loading  
Then the appointment date, time, clinic and the confirm, cancel and reschedule options are all shown and usable without horizontal scrolling

**AC-2**  
Given a patient opens the response page from a reminder link on a mobile device  
When the initial page load completes  
Then the total size of everything downloaded for the initial page is under 500 KB

**AC-3**  
Given a patient has the response page open on a 360 px wide screen on a current mobile browser  
When the patient taps the confirm option  
Then the confirmation is applied and shown on the same screen without parts of the page being cut off or overlapping

### Edge cases

- Screen exactly 360 px wide, the narrowest width the requirement covers
- Slow mobile connection while the page is loading
- Phone rotated between portrait and landscape while the page is open
- Initial page weight close to the 500 KB limit after content changes

Depends on: US-054

## Stories

| Story ID | Title | Points | Status | Ready |
|---|---|---|---|---|
| US-054 | Patient confirms an appointment from the reminder link | 3 | passed | Yes |
| US-055 | Patient cancels an appointment from the reminder response page | 3 | passed | Yes |
| US-056 | Patient reschedules an appointment by picking a new slot | 5 | passed | Yes |
| US-057 | Patient sees only appointment basics in reminders and response page | 2 | passed | Yes |
| US-058 | Patient uses an accessible response page and reminder email | 5 | passed | Yes |
| US-059 | Patient uses the response page on a small phone over slow connections | 3 | passed | Yes |

## Coverage

| Requirement | Stories |
|---|---|
| TR-052 | US-054, US-055, US-056 |
| NFR-055 | US-054, US-055, US-056 |
| NFR-065 | US-057 |
| NFR-071 | US-058 |
| NFR-072 | US-059 |

## Delivery order

1. US-054, US-055, US-056
2. US-057, US-058, US-059

## Not ready

Every story is ready.

## Dropped

None.

## Unresolved ids

None.

## Likely duplicates (advisory)

- US-054 and US-055
