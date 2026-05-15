# PCI DSS v4.0 — Key Requirements (Public Summary)

> Demo corpus only. Paraphrased from the public PCI DSS v4.0 document
> published by the PCI Security Standards Council. For real reviews use the
> licensed standard from pcisecuritystandards.org.

## Req 1.2.1 — Network security controls
Configuration standards for network security controls (NSCs) are defined,
implemented, and maintained. Approved NSC rulesets and configurations are
reviewed at least once every six months.

## Req 2.2.1 — Secure configurations
Configuration standards are developed, implemented, and maintained to cover
all system components and address all known security vulnerabilities and be
consistent with industry-accepted hardening standards or vendor guidance.

## Req 3.3.1 — SAD not retained after authorisation
Sensitive authentication data (full track data, card verification code, PIN)
is not retained after authorisation, even if encrypted. The data is rendered
unrecoverable upon completion of the authorisation process.

## Req 3.5.1 — PAN protection at rest
PAN is rendered unreadable anywhere it is stored by using any of: one-way
hashes based on strong cryptography of the entire PAN; truncation (hashing
cannot be used to replace the truncated segment); index tokens with securely
stored pads; or strong cryptography with associated key-management processes
and procedures.

## Req 3.6.1 — Cryptographic key management
Procedures are defined and implemented to protect cryptographic keys used to
protect stored account data against disclosure and misuse, including:
restricting access to the fewest number of custodians necessary; storing
secret and private keys in the fewest possible locations; storing keys in one
of the forms defined by the standard (encrypted with a key-encrypting key,
within a secure cryptographic device, as full-length key components or
keyshares).

## Req 6.2.1 — Bespoke and custom software
Bespoke and custom software is developed securely, including software
developed using secure software-development practices; in accordance with
PCI DSS; incorporating consideration of information security issues during
each stage of the software development lifecycle.

## Req 8.3.6 — Authentication factor strength
If passwords/passphrases are used as the only authentication factor for user
access (i.e., single-factor authentication), then they must be a minimum
length of 12 characters (or, if the system does not support 12 characters, a
minimum length of 8 characters).

## Req 10.2.1 — Audit logs capture
Audit logs are enabled and active for all system components and cardholder
data. Audit logs capture all individual user actions, including those by
users with administrative privileges, access to audit logs, invalid logical
access attempts, and changes to identification and authentication credentials.

## Req 10.3.4 — Audit log integrity
File-integrity monitoring or change-detection mechanisms are used on audit
logs to ensure that existing log data cannot be changed without generating
alerts.

## Req 12.10.1 — Incident response plan
An incident response plan exists and is ready to be activated in the event of
a suspected or confirmed security incident. The plan includes, at a minimum,
roles and responsibilities, communication and contact strategies, specific
incident response procedures, business recovery and continuity procedures,
data backup processes, analysis of legal requirements for reporting
compromises, coverage and responses of all critical system components, and
reference or inclusion of incident response procedures from the payment
brands.
