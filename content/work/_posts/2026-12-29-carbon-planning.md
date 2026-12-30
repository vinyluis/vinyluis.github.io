---
layout: project
title: Carbon planning for buildings
work_title: Carbon planning for buildings
date: 2026-12-29 09:00:00
permalink: /work/carbon-planning/
description: "An AI workflow that turns a building’s energy, equipment and regulation data into a decarbonization plan with costs, savings and payback."
summary: Helps building owners plan projects that cut emissions, with their costs and payback.
work_type: AI engineering
drawing: carbon.svg
facts:
  - name: Area
    value: Sustainability
  - name: Made for
    value: Building owners
section: Work
---
## The problem

Cutting a building’s carbon emissions means choosing between dozens of projects: replacing an old boiler with heat pumps, switching to LED lighting, insulating the roof, or just changing when things run. The information needed to choose is spread across utility bills, equipment lists and local rules such as New York’s Local Law 97, which fines large buildings that emit too much.

## Why it’s hard

An LLM can easily write a decarbonization plan that sounds convincing. The hard part is a plan that’s right for one specific building. The numbers have to be realistic, and the projects have to work together: there’s little point in repairing a boiler that’s about to be replaced.

## What I built

I built this one from scratch. It’s a LangGraph workflow that brings the building’s data together and drafts a plan: which projects to do, when to do them, and what each one could cost and save.

The LLM weighs the options and explains its choices, while payback is calculated in ordinary code. The plan is also checked for conflicts and unrealistic results, so people start from a solid draft instead of a blank page.
