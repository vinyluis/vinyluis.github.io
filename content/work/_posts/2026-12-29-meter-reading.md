---
layout: project
title: Meter Reading OCR
work_title: Meter Reading OCR
date: 2026-12-29 05:00:00
permalink: /work/meter-reading/
description: "Automated meter reading from photos with LLMs and image processing, using each meter’s past readings to settle digits that are hard to read."
summary: Reads utility meters from photos, using past readings to settle unclear digits.
work_type: LLMs and computer vision
drawing: meter.svg
facts:
  - name: Area
    value: Utility billing
  - name: Made for
    value: Building teams
section: Work
---
## The problem

In many buildings, someone still walks from meter to meter with a clipboard, writing down electricity, gas and water readings to bill each tenant. The numbers are typed into a spreadsheet later. It takes time, and every copy is a chance for a mistake that ends up on someone’s bill.

## Why it’s hard

Meters come in very different forms: digital screens, rolling digits like a car’s odometer, and sets of small dials with pointers. They’re often in dark basements, behind scratched or dirty glass. A digit can also be caught halfway between two numbers, and the plate around it is full of other numbers that aren’t the reading.

## What I built

I built an automated meter reader that takes the number straight from a photo, combining an LLM with image processing.

## Using the trend

A meter normally only counts up, so its past readings show the range where the next one should fall. When a digit is hard to read, that range helps choose between the options.

Say the last reading was 48,210 and the meter usually adds about 300 a month. If the first digit could be a 4 or a 9, it’s almost certainly a 4. This matters most for the first digits, where a single mistake would throw off the whole reading.
