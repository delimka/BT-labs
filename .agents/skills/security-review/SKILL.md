---
name: security-review
description: Use for changes touching permissions, local data storage, purchases, ads or analytics SDKs, network calls, file import/export, deep links, or any backend endpoint.
---

# Security review

Check:

- secrets or signing material in the repository, logs or the app bundle;
- Android permissions beyond what the feature uses;
- personal data collected, stored or sent, and whether the privacy policy and Data safety form cover it;
- purchase state trusted from the client without verification where a server exists;
- untrusted input from files, deep links, intents, clipboard and network responses;
- SQL built by string interpolation instead of parameters;
- network calls without timeouts or without TLS;
- third-party SDKs and the data they collect by default;
- exported Android components and intent filters.

Report concrete findings by severity with the file and flow. Do not label a theoretical issue as exploitable
without evidence.
