# NimbusDesk - Staging Guide

Version: v2.0

Effective date: 2026-03-01

## API testing

The API request limit for staging workspaces is 100 requests per minute per workspace.

## Test data

Staging workspaces are reset every Sunday at 02:00 UTC.

Test data rule for staging: synthetic records only.

## Email testing

Outbound email sent from staging is redirected to a test inbox.
