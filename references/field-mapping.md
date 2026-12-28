# Field mapping

Canonical: `name,email,phone,source,budget`. Auto-mapped aliases
(case/space-insensitive): Full Name, Contact Name · Email Address, E-mail ·
Phone Number, Mobile, Tel, WhatsApp · Lead Source, Channel, UTM Source ·
Budget HKD/USD, Amount, Value, Deal Value.

Budget parsing strips `HK$`, `US$`, commas and spaces; unparseable = 0
(routes to normal_queue, still accepted). Phone: digits only, optional
country-code prefix stripped (default 852), must leave 8 digits.
Email: lowercased, basic format check. Dedupe key: (email, phone).

Unmapped required data: rename headers in a copy of the CSV to canonical
names and rerun. Never edit the client's original export.
