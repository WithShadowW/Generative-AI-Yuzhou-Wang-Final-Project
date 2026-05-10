---
title: IT Help — Frequently Asked Questions
doc_type: faqs
language: en
date: 2026-02-10
version: 5.4
owner: IT Service Desk
---

# IT Help — Frequently Asked Questions

**Acme Chemical Co. — IT Service Desk knowledge base, last refreshed 2026-02-10.**
For anything not covered below, raise a ticket in ServiceNow at acme.service-now.com or email itsupport@acmechem.com. The 24/7 hotline is +1-800-ACME-IT4.

## VPN

**Q: How do I get VPN access from home?**
GlobalProtect VPN is preinstalled on every Acme-issued laptop. To activate it for the first time:
1. Connect to the internet (any home Wi-Fi is fine).
2. Open the GlobalProtect tray icon and enter the gateway `vpn.acmechem.com`.
3. Log in with your Acme SSO credentials. You will be prompted for an Okta Verify push.
4. On first login your device must enroll in MDM; this takes about 5 minutes.

If you do not see GlobalProtect installed, your laptop is not Acme-issued and cannot connect — contact IT to swap devices.

**Q: VPN connects but I cannot reach `lims.acmechem.com`.**
LIMS is restricted to the on-site network and the Houston/Ningbo VPN gateways only. Switch your gateway to "US-Houston" or "CN-Ningbo" depending on your home site, and try again. If that fails, the LIMS server is undergoing maintenance every Saturday 02:00–04:00 site-local time; check the IT status page first.

## Accounts & Passwords

**Q: I forgot my password.**
Use the self-service portal at password.acmechem.com. You will need an Okta Verify push from your enrolled phone. If you have lost the phone, call the IT Service Desk for an in-person identity check; passwords cannot be reset over chat without identity verification.

**Q: My Okta Verify push isn't coming through.**
Open the Okta Verify app, pull-to-refresh, and tap the new push. If still no response, your phone may have been wiped from MDM after 90 days of inactivity — call the IT Service Desk to re-enroll.

## Hardware

**Q: My laptop is broken — what do I do?**
For a soft issue (won't boot, screen flicker), restart twice and check the IT self-help wiki. If unresolved, file a ServiceNow ticket categorized as "Hardware → Laptop" and your local IT lead will reach out within one business day. For physical damage, you must also file a property-loss form via Workday.

**Q: Can I get a second monitor?**
Yes — open a ServiceNow ticket "Peripheral Request → Monitor". Standard issue is one 27" monitor per hybrid employee; second monitor requires manager approval. Lab workstations get a dedicated 32" 4K monitor per the LIMS UI guidelines.

## Software & Licenses

**Q: How do I request a new software license (e.g., ChemDraw, Origin, Aspen)?**
Submit a "Software Request" form in ServiceNow. Specialized chemistry packages (ChemDraw Professional, Aspen HYSYS, Mathematica) require both manager and chemistry IT lead approval and may have a 5–10 business day turnaround for license seat allocation.

**Q: Can I install free software myself?**
Standard low-risk free software (browsers, IDE plugins) can be installed via Software Center on Windows or Self Service on Mac without IT approval. Anything not in those catalogs requires a ticket — Acme blocks unknown installers via Defender ASR rules.
