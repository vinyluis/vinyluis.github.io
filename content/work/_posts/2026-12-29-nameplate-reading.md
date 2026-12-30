---
layout: project
title: Nameplate OCR
work_title: Nameplate OCR
date: 2026-12-29 08:00:00
permalink: /work/nameplate-reading/
description: "Nameplate OCR with LangGraph, computer vision and LLMs: reading make, model and serial number from photos of embossed, worn and rusted metal plates."
summary: Reads equipment labels from photos, including embossed and rusted metal plates.
work_type: LLMs and computer vision
drawing: nameplate.svg
facts:
  - name: Area
    value: Equipment records
  - name: Made for
    value: Teams surveying buildings
section: Work
---
## The problem

Boilers, pumps, air conditioners and electrical panels all carry a metal plate with their make, model, serial number and ratings. That’s what you need to plan maintenance or order a replacement, but a large building can have hundreds of these plates. Typing them in by hand is slow, and one wrong character in a serial number makes it useless.

## Why it’s hard

Most OCR tools are made for documents, with dark text on a light page. On a nameplate, the text is often embossed, so the letters are the same color as the metal around them and only show up through shadows. Plates also rust, fade, get painted over and reflect the camera flash, and every manufacturer uses its own layout.

## What I built

I built a LangGraph workflow that combines classic computer vision with OCR based on LLMs. Image processing finds the plate in the photo and makes the text stand out. The LLM then reads it, using context to work out which number is the model and which is the voltage.

When a result isn’t good enough, the workflow tries again. What comes out is structured data, ready to go into an equipment inventory.
