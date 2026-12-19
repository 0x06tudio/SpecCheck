# UC3 — Authenticate user

## Description

A user (patient or HCP) authenticates in iTrust; a user who forgot the password can reset it through the security question (source: iTrust UC3S1, UC3S2, UC3E1).

## Actors

- **Primary:** Patient, HCP
- **Secondary:** none

## Preconditions

- The user has an iTrust account with a MID.

## Main flow

1. **[ACT-PATIENT]** The user enters the MID and the password.
2. **[SYSTEM]** The system verifies the credentials and grants access to the home page of the user.
3. **[ACT-PATIENT]** A user who forgot the password answers the security question.
4. **[SYSTEM]** The system allows the user to change the password and sends an email notification.

## Alternative flows

- **E1**: After three failed login attempts the system disables the login from the same IP address for 15 minutes.

## Postconditions

- The user is logged in with the permissions of the role.

## Quality requirements

- `QR-01` `[performance]`: The login is disabled after 3 failed attempts for 15 minutes.
