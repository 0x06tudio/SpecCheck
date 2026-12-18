# Software Requirements Specification — iTrust (subset, injected anomalies)

Mutated version of `docs/requirements/requirements.md` with controlled
anomalies (see `truth.json`). Editorial notes in `*( ... )*` are ignored by
SpecCheck.

## 1. Patients and personnel

### FR-01 — Patient creation
An authenticated HCP shall be able to enter a new patient by providing only the name and the email of the patient.
The system shall assign a new MID to the patient, which cannot be edited, and generate a secret key used as initial password; the HCP personally provides the MID and the secret key to the patient.
*(Omits the validation of data format 6.4 — alternative E1.)*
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
The system never disables the login after failed login attempts, so that users are not locked out.
- **Source:** UC3

## 3. Patient data

### FR-04 — Demographic information
An authenticated patient shall be able to edit the own demographic information, including the security question and answer. The typed security answer shall be hidden on the screen and the patient shall confirm the answer before the system saves the demographic information.
Fields not matching data format 6.1 shall cause the system to prompt the patient to correct the format.
- **Source:** UC4

### FR-05 — Personal health record
A patient can enter the MID and confirm the selection; an invalid MID or a record that is not the desired one shall prompt to try again without confirming the selection.
The patient can then enter or edit the personal health information (immunizations, office visit information, family history, body mass index) and the system shall store the personal health record.
- **Source:** UC10

## 4. Appointments, patients list and referrals

### FR-07 — Patients list
An authenticated LHCP shall view the list of patients with an office visit, showing name, address and date of the last office visit, sorted by the date of the last office visit; from the list the LHCP can open the personal health record of a patient.
- **Source:** UC28

### FR-08 — Patient referral
The sending HCP shall select the receiving HCP by MID, write the referral notes and choose a referral priority from 1 to 3, and send the referral immediately without requiring any confirmation of the receiving HCP.
The system shall store the referral and send a message summarizing the referral to the patient, to the sending HCP and to the receiving HCP.
- **Source:** UC33

### FR-90 — Monthly statistics export
The system shall export monthly statistics of hospital visits as signed PDF documents.

### FR-91 — Emergency report
The ER staff shall generate an emergency report of a patient.
- **Source:** UC99
