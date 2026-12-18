# Software Requirements Specification — iTrust (subset)

Requirements written in a propositive style from the iTrust use cases. Each
requirement declares the use cases it derives from (`Source`).

## 1. Patients and personnel

### FR-01 — Patient creation
An authenticated HCP shall be able to enter a new patient by providing only the name and the email of the patient.
The system shall assign a new MID to the patient, which cannot be edited, and generate a secret key used as initial password; the HCP personally provides the MID and the secret key to the patient.
When a required data field does not match data format 6.4 the system shall prompt the HCP to correct the format.
- **Source:** UC1

### NFR-01 — Patient email format
The email of a patient shall match the format `x@x.x`.
- **Source:** UC1

### FR-02 — Personnel creation
An authenticated administrator shall be able to enter a new personnel user (LHCP, ER or public health agent) providing name and email, specify the specialty of a new LHCP and assign the LHCP to one or more hospitals chosen from the hospital list.
The system shall store the personnel data and the hospital assignments and generate a secret key for the new user; data not matching data format 6.2 shall be rejected and the administrator prompted to correct the personnel data.
- **Source:** UC2

## 2. Authentication

### FR-03 — User authentication and password reset
A user shall authenticate by entering the MID and the password; the system shall verify the credentials and grant access to the home page with the permissions of the user role.
A user who forgot the password shall answer the security question; the system shall then allow the user to change the password and send an email notification.
- **Source:** UC3

### NFR-02 — Login lockout
After 3 failed login attempts the system shall disable the login from the same IP address for 15 minutes.
- **Source:** UC3

## 3. Patient data

### FR-04 — Demographic information
An authenticated patient shall be able to edit the own demographic information, including the security question and answer. The typed security answer shall be hidden on the screen and the patient shall confirm the answer before the system saves the demographic information.
Fields not matching data format 6.1 shall cause the system to prompt the patient to correct the format.
- **Source:** UC4

### FR-05 — Personal health record
An authenticated HCP shall enter the MID of a patient and confirm the selection; an invalid MID or a patient who is not the desired one shall prompt the HCP to try again without confirming the selection.
The HCP shall then be able to enter or edit the personal health information of the patient (immunizations, office visit information, family history, body mass index) and the system shall store the personal health record.
- **Source:** UC10

## 4. Appointments, patients list and referrals

### FR-06 — Appointment scheduling
An authenticated LHCP shall schedule an appointment by entering the patient MID, selecting the appointment type from the existing appointment types, and entering the appointment date, the start time and an optional comment. The system shall store the appointment and show it among the upcoming appointments of the LHCP and of the patient; invalid information shall prompt the LHCP to try again.
- **Source:** UC22

### NFR-03 — Appointment constraints
Only an appointment date equal or after the current date shall be allowed; the appointment comment shall be limited to 1000 characters.
- **Source:** UC22

### FR-07 — Patients list
An authenticated LHCP shall view the list of patients with an office visit, showing name, address and date of the last office visit, sorted by the date of the last office visit; from the list the LHCP can open the personal health record of a patient.
- **Source:** UC28

### FR-08 — Patient referral
The sending HCP shall select the receiving HCP by MID and confirm the selection, write the referral notes and choose a referral priority from 1 to 3. If the receiving HCP is not the desired one, the sending HCP shall not confirm and shall be prompted to try again.
The system shall store the referral and send a message summarizing the referral to the patient, to the sending HCP and to the receiving HCP.
- **Source:** UC33
