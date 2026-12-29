# AI Code Review Platform: Requirements (v1)

## Problem
AI code suggestions can be wrong, and beginners cannot easily check them.

## Users
- Software engineering students
- Beginner developers
- Small development teams

## User stories
1. As a user, I can submit a public GitHub repository link.
2. As a user, I can see bugs, security issues and complex functions.
3. As a user, I can read a simple explanation of each issue.
4. As a user, I can see whether a suggested fix is verified.
5. As a user, I can see a quality score and a report.

## Not in version 1
- Languages other than Python
- Mobile app and notifications
- Private repositories
- Training our own LLM

## Quality rules
- Costs nothing to build and demo
- Never runs repository code outside a sandbox
- Never stores API keys in Git
- Scans a small repository (under 50 files) in a few minutes

## Success measure
Compare static analysis only, LLM only and our hybrid system
using precision, recall and false positives.
