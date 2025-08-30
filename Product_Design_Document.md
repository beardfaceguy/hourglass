# Product Design Document: HouRglass

## Executive Summary

HR IS system allowing a user to manage their company's hiring processemployees, payroll, and benefits

## Problem Statement

existing HR systems are too complex for small businesses to use, as well as too expensive.  They are also not accessible to people with disabilities.  Their reporting systems are also overly complex for their userbase, who are not normally data scientists.  This system will be designed to be simple and accessible to all users, and will be designed to be easy to use and maintain, as well as extremely secure.  All data will be encrypted unless being actively used.  

## User Personas

- Primary users
  - Human Resource staff, ranging from HR specialists to HR managers
- Secondary users
  - Recruiters
  - Hiring Managers

## Functional Requirements

- payroll management
- employee management
- candidate management
- job posting management
- interview management
- offer management
- onboarding management
- compliance management
- reporting and analytics
  - AI-driven analytics to help HR staff make data-driven decisions
  - Reports on hiring trends, employee turnover, and other key metrics
  - Visualizations of data to help HR staff understand the data
  - Dashboards to help HR staff track key metrics

- integrations with other systems
- security and compliance
  - all data is encrypted when not viewed by a authorized user
- mobile app in the future
- AI-driven chatbot for users to answer questions and help with tasks
- visual configuration for low-vision users (my wife has trouble reading bright screens due to her retina disease, so this is of utmost importance, probably the main reason for this product)
- in addition to visual configuration, any section of the app should be highlightable and any text highlighted can be read aloud (also a must have for my wife)
- must be Soc2, GDPR, and CCPA compliant
- I will be self-hosting for now, and we will look to cloud hosting in the future

## Technical Specifications

Frontend: Next.js with TypeScript and App Router
Backend: FastAPI with PostgreSQL and SQLAlchemy
Database: PostgreSQL with Row Level Security (RLS)
ORM: SQLAlchemy with Alembic for migrations
Authentication: JWT with short-lived tokens and refresh tokens
Authorization: RBAC (Role-Based Access Control) with fine-grained permissions
API: RESTful API with OpenAPI/Swagger documentation
Styling: Tailwind CSS with dark mode and accessibility focus
AI & Analytics: Python-based stack (polars, scikit-learn, vLLM, transformers, plotly)
Real-time Features: WebSockets for live updates and notifications
Text-to-Speech: Web Speech API for accessibility
Data Encryption: AES-256 encryption for sensitive data at rest and in transit
Compliance: SOC2, GDPR, and CCPA compliant with audit logging
Monitoring: Structured logging and performance monitoring
Deployment: Self-hosted initially (Docker Compose), cloud-ready for future
CI/CD: GitHub Actions with automated testing and security scanning
Accessibility: WCAG 2.1 AA compliant with customizable visual settings

## UI/UX Design

I will leave this to Cursor Agent for a first pass to get a sense of the design.  An HR specialist will review the design and provide feedback.

## Success Metrics

- in the development cycle, I want Cursor Agent to build unit tests to cover the codebase and run them to ensure all code is tested
- in the development cycle, I want Cursor Agent to build a simple front-end to allow me to test the API
- in the development cycle, I want Cursor Agent to run linting to ensure all code is compliant with best practices
- in the development cycle, for any language that offers typing, I want Cursor Agent to use strict typing and use whatever tools are available to test the code.  For example, in Python, I want Cursor Agent to use basedpytest to test the code.  Also in python, if stub files are available, I want Cursor Agent to use them.  If stub files are not available, I want Cursor Agent to generate them.  Stub files are especially important for Python, as they are used by mypy to type check the code.
- for typescript, to enforce strict typing run the following and fix any issues, not just errors:
  npx tsc --noEmit
  npx tsc --strict
- KPIs to measure success
- Analytics requirements

## Implementation Timeline

- Phase 1: Core features
- Phase 2: Enhancements
- Phase 3: Polish
