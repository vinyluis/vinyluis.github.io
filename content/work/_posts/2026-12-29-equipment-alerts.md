---
layout: project
title: Alerts for building equipment
work_title: Alerts for building equipment
date: 2026-12-29 06:00:00
permalink: /work/equipment-alerts/
description: "Fault detection (FDD) for building equipment: statistical checks on sensor data that warn the team when heating, cooling or other systems misbehave."
summary: Flags equipment that isn’t running as it should.
work_type: Data science
drawing: alerts.svg
facts:
  - name: Area
    value: Maintenance
  - name: Made for
    value: Building managers
section: Work
---
## The problem

Building equipment rarely fails all at once. A compressor starts switching on and off too often, or a pump keeps running when it should have stopped. Without anyone watching the data, the first sign is often a tenant complaining about the heat, or an emergency repair.

## Why it’s hard

Too many alerts are as bad as none, because people stop reading them. Sensor data is noisy, and what’s normal for one machine can be a fault in another. The challenge is to catch real problems early without raising an alarm at every spike.

## How it works

This is known as fault detection and diagnostics (FDD). The system keeps checking measurements from the equipment against what’s expected, and the team gets an alert when they move too far away.

I maintain and improve these alerts. Much of that work is statistical: separating a real problem from normal variation.

Alerts are about what needs attention now. For long-term savings, see [Finding savings in building data](/work/building-insights/).
