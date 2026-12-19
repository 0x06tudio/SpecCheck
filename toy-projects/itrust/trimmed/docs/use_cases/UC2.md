# UC2 — Create personnel

## Description

An administrator enters a LHCP, ER or public health agent as a new user (source: iTrust UC2S1, UC2E2).

## Actors

- **Primary:** Administrator
- **Secondary:** none

## Preconditions

- The administrator is authenticated in iTrust.

## Main flow

1. **[ACT-ADMINISTRATOR]** The administrator enters a new personnel user providing the name and the email.
2. **[ACT-ADMINISTRATOR]** The administrator specifies the specialty of a new LHCP.
3. **[ACT-ADMINISTRATOR]** The administrator assigns the LHCP to one or more hospitals from the hospital list.
4. **[SYSTEM]** The system stores the personnel data and generates a secret key for the new user.

## Alternative flows

- **E1**: The input does not match data format 6.2: the administrator is prompted to correct the personnel data.

## Postconditions

- The personnel record and the hospital assignments are stored.
