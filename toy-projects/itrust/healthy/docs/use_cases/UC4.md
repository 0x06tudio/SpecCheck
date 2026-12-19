# UC4 — Edit demographics

## Description

A patient enters or edits the own demographic information (source: iTrust UC4S1, UC4E1).

## Actors

- **Primary:** Patient
- **Secondary:** none

## Preconditions

- The patient is authenticated in iTrust.

## Main flow

1. **[ACT-PATIENT]** The patient opens the demographic information page and edits the own data, including the security question and answer.
2. **[SYSTEM]** The system hides the typed security answer on the screen.
3. **[ACT-PATIENT]** The patient confirms the security answer before saving.
4. **[SYSTEM]** The system saves the demographic information.

## Alternative flows

- **E1**: A required field does not match data format 6.1: the system prompts the patient to correct the format.

## Postconditions

- The demographic information of the patient is updated.
