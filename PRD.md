[PRD.md](https://github.com/user-attachments/files/30805314/PRD.md)
# DELIBER8

*An AI Agent City Planning Committee*

**Team:** Salvador Blanco, Gustavo Alfonso, Maalem Perez Garcia Valseca, & Josep Amiguet
**Date:** August 6, 2026

---

## Problem

Residents have real, specific questions about their city: what can go on a vacant parcel, which intersections need retiming, where flood risk is concentrated, but the answers live scattered across GIS portals, zoning code, budget PDFs, and comp plans that no ordinary resident has time to cross-reference. Existing channels (city websites, 311, generic chatbots) either don't address substantive planning questions or return a single, unsourced, one-sided answer that hides the trade-offs city staff actually weigh.

## Solution

DELIBER8 is a civic decision support app that convenes a virtual committee of 8 AI agents modeled on real municipal roles, orchestrated by a "Mayor" agent. A resident asks a plain-language question; the Mayor decomposes it and dispatches parallel research mandates to all experts. Each expert researches from a pre-indexed corpus of real public records: GIS, zoning code, the audited budget, and Census demographics. The experts' findings conflict, they deliberate, and the Mayor synthesizes a final recommendation that names the trade-off explicitly rather than hiding it, with every claim traced to a citable public record.

This is the ultimate solution for real world municipalities.

## Goal

Primary goal: demonstrate an end-to-end multi-agent deliberation that produces a cited, trade-off-transparent civic recommendation in under 60 seconds.

## User Story

As a Miami resident, I want to ask a plain-language question about a local development or infrastructure issue, so that I get a balanced, source-backed answer without having to parse zoning code and budget documents myself.

## Competitive Differentiation

Generic LLM chatbots and municipal 311 bots collapse a contested civic question into one confident, unsourced answer. DELIBER8 does the opposite: it preserves the disagreement. Each expert holds a real institutional stance, the conflicts are shown — not smoothed over — and the Mayor's synthesis names the trade-off instead of hiding it, with every claim linked to the specific public record it came from. That mirrors how city governance actually works, and makes the recommendation auditable rather than a black box.

## Scope — Hackathon Build

**In:** Mayor orchestrator + seven expert sub-agents; corpus pre-indexed on Hialeah public data (GIS, zoning code, most recent audited budget, Census/ACS demographics); one full question-to-verdict demo cycle with inline citations.

**Out:** Multi-city support, live/real-time GIS ingestion beyond the indexed snapshot, user accounts, persistent history, mobile app, production deployment.

## Data Foundation

City/county GIS parcel and zoning layers, City of Hialeah zoning code, most recent audited municipal budget, and Census (ACS) demographic data for Hialeah — all pre-indexed into a retrieval corpus ahead of the demo. No live scraping during the demo itself.
