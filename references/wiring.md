# Wiring into n8n / Make / Zapier (paid setup)

Pattern: form/webhook → this validation logic → CRM + alert.

1. Export a week of raw intake to CSV; run rescue.py; read failures.csv.
   The top failure reason is usually the actual bug (form change, double
   webhook fire, phone format).
2. Rebuild the same checks in the platform: email format, phone normalise,
   dedupe lookup before CRM create (search by email+phone, skip if found),
   budget threshold branch → instant alert (Slack/Telegram/email) for hot,
   normal queue otherwise.
3. Error branch on every module: log row + reason to a sheet/table.
   No silent loss is the invariant, not any specific tool.
4. Verify with the sample CSV through the live flow before handover;
   only claim alerts work after a test alert actually arrives.
