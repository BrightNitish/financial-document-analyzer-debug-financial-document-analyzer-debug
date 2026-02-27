# Financial Document Analyzer (Debugged & Upgraded)

## Project Overview
A robust, AI-powered multi-agent financial document analysis system utilizing **CrewAI** and **FastAPI**. 

This repository has been thoroughly debugged, optimized, and upgraded from its original state to handle concurrent requests asynchronously, persist data to a local database, and completely eliminate LLM hallucinations through strict prompt engineering and tool utilization.

---

## 🐛 Bug Fixes & Optimizations

### 1. Deterministic Bugs Resolved
* **Tool Registration (`tools.py`)**: Tools were originally defined as standard Python methods. They were wrapped with the `@tool` decorator so CrewAI's framework could successfully introspect and utilize them to read the PDF.
* **Kickoff Syntax Error (`main.py`)**: The `crew.kickoff()` command was failing because template variables were passed as a positional dictionary. This was corrected to use the required `inputs={}` keyword argument.
* **Incorrect Task Delegation (`task.py`)**: Specialized tasks (Investment Analysis and Risk Assessment) were accidentally assigned to the general `financial_analyst`. They are now correctly routed to the `investment_advisor` and `risk_assessor` agents.
* **Dead Code / Missing Agents (`main.py`)**: The original `Crew` instantiation dropped 3 out of the 4 agents. The process flow was rewritten to properly include the Verifier, Analyst, Advisor, and Risk Assessor in a sequential pipeline.
* **Agent Timeout Bugs (`agents.py`)**: The LLM `max_iter` was set dangerously low (2), causing the agents to hit iteration limits before finishing their tool calls. This was increased to `max_iter=5`.
* **Dependency Hell (`requirements.txt`)**: Removed overly strict, conflicting version constraints (e.g., `openai==1.30.5` clashing with `litellm`) to allow `pip` to resolve the environment correctly. Added `sqlalchemy` for the database.

### 2. Inefficient Prompts Fixed
* **Forced Tool Usage**: Agents previously hallucinated because they weren't explicitly told to read the file. Prompts were updated to mandate: *"Step 1 - always call the read_financial_document tool with the exact file path."*
* **Structured Outputs**: Expanded `expected_output` descriptions to force the LLM to return strictly formatted Markdown, tables, and bulleted lists.
* **Persona Constraints**: Upgraded agent backstories to enforce strict adherence to cited numbers and prevent the fabrication of financial metrics.

---

## 🚀 Bonus Features Implemented

### 1. Queue / Background Worker Model (Concurrency)
The original synchronous API blocked the main thread while the LLM analyzed the document, leading to severe timeout errors if multiple users hit the endpoint. 
* **Solution**: Implemented FastAPI `BackgroundTasks`. The `/analyze` endpoint now immediately returns a `job_id` while delegating the heavy CrewAI processing to a non-blocking background worker.

### 2. Database Integration
* **Solution**: Integrated **SQLite** via **SQLAlchemy** (`database.py`). 
* Document metadata, job statuses (`processing`, `completed`, `failed`), and the final AI-generated Markdown reports are securely persisted to a local database. Users can now safely poll for their results asynchronously.

---

## ⚙️ Setup & Installation

**1. Install Required Libraries**
```sh
pip install -r requirements.txt