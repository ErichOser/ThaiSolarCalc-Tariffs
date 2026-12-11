# ThaiSolarCalc tariff data

Public tariff-data repository for the ThaiSolarCalc iOS app.

## Files

- `FtRates.json`: Ft rates by provider and monthly validity period.
- `MEATariffs.json`: MEA residential tariff tiers and service charges by validity period.

## Historical-data policy

**Never overwrite or delete a historical validity period just because a new tariff is published.**

When a new period begins:
1. Keep every previous period unchanged.
2. Append a new period with its own `validFrom` and `validThrough`.
3. For a currently active period, `validThrough: null` means no known end date.
4. If an authority publishes a correction, preserve the original record and document the correction explicitly rather than silently rewriting history.

## Validation policy

The app must validate downloaded JSON before replacing its local copy. If downloading, decoding, or validation fails, it must continue using the last successfully stored data.

Do not mix PEA and MEA tariff values. Keep provider-specific Ft records separate.

## Initial data status

This initial commit copies the tariff data currently used by ThaiSolarCalc and checked against the app's four MEA calculation test cases (500 kWh, tariff types 1.1 and 1.2, August and September 2026).

The arithmetic tests confirm that the app applies these stored values consistently. They do not by themselves prove that every tariff condition is applicable to every customer.

The 2026 Ft values in the JSON are the values currently recorded for the stated periods. PEA January-April 2026 is intentionally absent because no value was established for that period in the app's verified data.

**Open verification note:** The MEA service charges of 8.19 THB (tariff 1.1) and 24.62 THB (tariff 1.2) are retained from the current app data. Their continuation after September 2026 has not yet been conclusively verified against an official publication. Do not treat this note as a reason to alter historical app calculations without checking the source first.

## JSON compatibility

Keep the existing top-level version fields and the property names used by ThaiSolarCalc's current decoders. Any future schema change must be coordinated with an app update that supports both the old and new formats.
