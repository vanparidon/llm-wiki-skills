---
name: coros-weekly-report
description: Build or backfill a weekly markdown health report from COROS data, including HRV, resting heart rate, sleep, stress, training load, and activities. Use when the user asks to run a COROS weekly report, fill health CSV ledgers from COROS, backfill a week, or summarize wearable data in an llm-wiki.
---

# COROS Weekly Report

## Overview

Turn COROS data into durable markdown and CSV records. The default output is a weekly report in `wiki/health-weekly/` plus rows in `data/health/daily.csv` and `data/health/weekly.csv`.

## Required Inputs

- A working COROS connector or exported COROS data with equivalent fields.
- A target week with `week_start` and `week_end`.
- Optional config for excluded activity patterns, such as commute bikes or duplicated sync sources.

## Pull Data

Query or load:

- Daily health: steps, calories, exercise minutes, stress, sleep-heart-rate.
- Sleep: total, deep, REM, awake, sleep score.
- Sleep HRV: average, baseline, normal range.
- Resting heart rate: target week plus recent trend.
- Training load: short-term load, long-term load, ratio, comment.
- Sport records: all activities in the week.
- Activity detail per real training session: Training Effect, Training Focus, splits when available.
- Recovery and fitness snapshots when available.

Use the user's local timezone consistently.

## Compute

Create weekly aggregates:

- HRV average and baseline.
- Resting-heart-rate average.
- Sleep total, deep, REM, awake averages.
- Sleep score average.
- Stress average.
- Exercise minutes and training-session count.
- End-of-week short-term load, long-term load, load ratio, and load comment.
- Prior-week and four-week context when previous rows exist.

Never backfill missing values with zero. Empty means missing.

## Write CSV Rows

Suggested daily columns:

```text
date,rhr_bpm,hrv_ms,sleep_total_min,sleep_deep_min,sleep_rem_min,sleep_awake_min,exercise_min,st_load,lt_load,load_ratio,load_comment,sleep_score,sleep_hr_avg,stress_avg
```

Suggested weekly columns:

```text
iso_week,week_start,week_end,rhr_avg_bpm,hrv_avg_ms,hrv_baseline_ms,sleep_avg_min,deep_avg_min,rem_avg_min,awake_avg_min,exercise_total_min,sessions,st_load_end,lt_load_end,load_ratio_end,load_comment_end,sleep_score_avg,sleep_hr_avg,stress_avg,notes
```

Append only missing daily rows. Update or append the weekly row idempotently.

## Write The Report

Use this structure:

```markdown
# YYYY-WNN Health Report

## Headline

## Signals at a glance

## What you did

## Trend reads

## Signals worth acting on
```

Lead with interpretation, not just numbers. Tie advice to observable signals and keep it plain.

## Guardrails

- Let users configure exclusions. Do not hardcode personal commute devices, sports, or sync habits.
- Do not include medical claims. This is training and recovery interpretation, not healthcare.
- Keep raw API payloads out of commits unless the user explicitly wants public sample data and it is sanitized.
- If the connector returns partial data, say which fields are missing.
