---
name: coros-session-review
description: Analyze one COROS workout in depth using activity details, lap data, heart rate, pace, power, cadence, Training Effect, and Training Focus. Use when the user asks to review a run, ride, race, interval session, long run, custom sport session, or any named COROS workout. Read-only by default.
---

# COROS Session Review

## Overview

Explain what one workout did. This is the single-session complement to a weekly COROS report.

## Identify The Session

Resolve the user's loose description to one `labelId` and `sportType`.

Query recent sport records across all sports when the connector supports it. If more than one candidate matches, show date, start time, sport, duration, distance, and average heart rate, then ask the user to choose.

Respect user-configured exclusion patterns, such as commute activities or duplicate imports.

## Pull Detail

Use available COROS tools or exported data for:

- Activity summary: time, distance, pace/speed, heart rate, calories, elevation.
- Training load.
- Aerobic and anaerobic Training Effect.
- Training Focus.
- Power and cadence where available.
- Lap or split data.
- Optional coach-style activity analysis if the connector provides it.

## Decode Splits

Normalize units before reporting:

- Time: seconds to `M:SS` or `H:MM:SS`.
- Distance: meters or kilometers, depending on payload.
- Pace: seconds per kilometer to `M:SS/km`.
- Heart rate: bpm.
- Power: watts.
- Cadence: steps or revolutions per minute.

Drop columns that are empty or all zero. Do not present unavailable running-dynamics fields as real measurements.

## Explain

Answer in this shape:

1. One-line verdict: easy aerobic, base, threshold, interval, anaerobic, race, mixed, or recovery.
2. Summary row: distance, time, average pace/speed, average and max HR, power/cadence when available.
3. Training Effect and Focus: explain what system the session trained.
4. Splits table: lap, distance, time, pace, average HR, max HR, power, cadence where present.
5. Read: pacing, HR drift, fatigue, session intent, and likely recovery effect.

## Guardrails

- Default to read-only chat output.
- Offer to save a note only after the user asks.
- Do not diagnose medical issues.
- Say when custom sports or third-party syncs provide thin detail.
