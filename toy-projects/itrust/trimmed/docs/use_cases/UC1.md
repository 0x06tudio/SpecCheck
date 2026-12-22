# UC1 — Create patient

## Description

The HCP enters a patient as a new user of iTrust Medical Records system (source: iTrust UC1S1, UC1E1).

## Actors

- **Primary:** HCP
- **Secondary:** none
- **System:** iTrust Medical Records

## Preconditions

- The HCP is authenticated in iTrust.

## Main flow

1. **[ACT-HCP]** The HCP chooses to enter a new patient and provides only the name and the email of the patient.
2. **[SYSTEM]** The system assigns a new MID to the patient and generates a secret key as initial password.
3. **[ACT-HCP]** The HCP personally provides the MID and the secret key to the patient.

## Alternative flows

- **E1**: The input of a required data field does not match data format 6.4: the system prompts the HCP to correct the format.

## Postconditions

- The patient is stored with the assigned MID, which cannot be edited.

## Quality requirements

- `QR-01` `[format]`: The patient email must match the format `x@x.x`.
