# Release Notes

## Version 1.10.3 - December 3, 2026

### Features

* **Agent OS & Skill Agent**
New Skill Agent type for very large knowledge and tool collections — each skill is a simple SKILL.md file, and the agent automatically matches the most relevant skills to each request.
Built-in human-approval rules pause sensitive actions for sign-off while routine read-only actions run automatically.
Skill verifier, smarter skill matching (matched skills shown during a run), and improved coordination when several agents work together.
Multiple execution modes (step-by-step, parallel, split-and-combine, iterative refinement, or agreement across attempts) with automatic mode selection and an optional plan-and-approve step.
Cross-department skill sharing with full access control.

* **Hook System with Automated Safety Checks**
Lifecycle hooks that run automatically at key points — before and after tool calls, before replies, after the model generates a response, and at agent start, end, and error.
Hook Repository for uploading, managing, testing, and reusing hooks with ready-made templates; every uploaded hook is automatically scanned for unsafe code before it can run.
Before-action hooks block dangerous commands and unauthorized access; after-action hooks log activity for auditing; before-reply hooks redact personal data (PII) such as phone and card numbers.
Hooks keep applying across multi-agent workflows, alongside the execution sandbox and RBAC policies.

* **Agent Scheduler**
Agents run automatically on a repeating schedule, with simple presets (every minute up to yearly) or a raw cron expression, and a preview of the next few run times before saving.

* **Single Sign-On: Keycloak & Microsoft Azure AD (MSAL)**
Users sign in once with their organization account; Microsoft sign-in is the default.
Email notifications on SSO registration and approval. Microsoft users not yet registered in a department are pending approval with chat-only access while their access is set up.

* **Department Switcher**
Users belonging to more than one department can switch their active department without signing out.

* **Multi-Role Support & Role Switching**
Users can hold multiple roles and switch their active role during a session, with an audit trail of role changes. Admins and SuperAdmins can grant or revoke several roles for a user in a single update, and promote or demote SuperAdmins.

* **Responsible AI Guardrails**
Every agent request and response is checked for unsafe content and PII, applied consistently across all agents through the shared LiteLLM proxy layer, with a clear status and reason whenever content is blocked or modified.
Per-agent guardrail selection, plus an admin setting for the default guardrail level applied to all other model calls.

* **Model Gateway Support**
Agent LLM calls can be routed through a single, configurable model gateway URL, with optional forwarding of the signed-in user's token so the gateway can authorize and attribute each call. Works across all agent frameworks — LangGraph, Google ADK, and pure Python.

* **Additional Model Support**
More Azure-hosted language models for additional model choices, and Claude as a supported model option with built-in cost settings.

* **Message Queue for All Agent Types**
Background and batch request processing via the Kafka message queue extended from React agents to all agent types, with Azure Service Bus as an option alongside Kafka.

* **End-to-End Request Tracking (LLM Tracker)**
New LLM Tracker dashboard showing each request end to end, with a unique ID that follows the request through the whole process.
Every model call is recorded with token counts, response time, model name, status, and error details, across all agent types, with role-based access control over what each user can see.

* **Model Cost & Token Usage Reporting**
Admin panel to set the cost per model, cost and token-usage dashboards in the Admin and SuperAdmin panels with downloadable reports, and warnings for models with no cost set.

* **Granular Sharing & Conversion Permissions**
Six new permission switches: export tools, export servers, import tools, import servers, import agents, and convert to MCP.

* **Knowledge Base File Handling**
Support for uploading Excel, CSV, and PowerPoint files with adjustable row limits and timeouts.
Updated allowed file types — removed the legacy Word (.doc) format and added common image formats (JPG, PNG).
Automatic duplicate handling: re-uploading the same file is skipped, and a changed file with the same name replaces the old version.

* **Chat File Uploads**
File Conflict dialog when uploading a file that already exists — overwrite, save to the default folder, or keep it separate in a custom folder — with clear reporting of which files conflicted on multi-file uploads.

* **Azure Key Vault Integration**
Automatic loading of Azure Key Vault secrets into the platform environment at startup, including the knowledge-base server's database password, with managed-identity authentication.

* **Telemetry & Observability**
Detailed activity logs across more of the system (model server, knowledge-base server, telemetry layer, blob sync, file manager) with full error detail in every environment.
Azure Monitor added as a destination for performance and health data.

### Enhancements

* **SuperAdmin User Management**
Per-department access control, a single cross-department user list with an "All" departments option and paginated search, the department name on each user card, and SuperAdmin promote/demote from the role dropdown.

* **Department Setup & Roles**
Default roles with ready-to-use permissions for every new department, and an admin toggle controlling whether tool files can be created within a department.

* **Security Hardening**
CORS restricted to an environment-driven allowlist of approved frontend URLs (the open wildcard is only used outside production); authentication required on all API requests; tool code restricted from accessing internal IAF files; corporate certificate support for secure connections to internal MCP servers, the model server, and the knowledge base; notification emails sent over an encrypted connection; issues flagged by security scanning resolved.

* **Async Long-Running Requests**
Asynchronous agent onboarding and inference with status polling, so long-running requests no longer hit HTTP timeouts.

* **Deployment & Configuration**
Option to create database tables automatically when the server starts, and CI/CD pipeline template files for automated build and deployment.

* **Other**
Ability to exclude specific administrator email addresses from notification emails; SQLite file names with dots or hyphens handled automatically; clean cancellation of interrupted tool calls for Google ADK and hybrid agents; paginated search for access keys and registration requests; administrators can delete any access key in their department without requiring the original creator.

### Bug Fixes

* Fixed a SQL injection vulnerability in the data connector.
* Fixed the canvas view for hybrid agents and improved Google ADK canvas error handling; the Google ADK critic now terminates as expected.
* Removed a duplicate final message in meta-agent execution steps; fixed Meta and Planner Meta agent saving so bound agent selections persist; fixed validation pattern add/remove persistence.
* Fixed workflow execution steps not appearing in chat (including streaming mode), workflow deletion and cross-department sharing, and workflow chat failures caused by missing workflow run/steps tables and incorrect history routing.
* Fixed tool and agent verifier behavior on the chat page.
* Fixed copying of very long tool code, multi-file chat uploads, and infinite scroll on the resource dashboard.
* Fixed vault error toasts and secret-group refresh after adding or deleting secrets.
* Fixed MCP server onboarding (UnicodeDecodeError), added a clear "Server unreachable" message when a remote MCP server fails to connect, and fixed decoding of Base64-encoded MCP execution code.
* Fixed Azure Speech-to-Text audio conversion and request formatting.
* Fixed tool versioning migration so existing tools keep their version history during the upgrade.
* Fixed case-sensitive email handling so sign-in works regardless of capitalization.
* Fixed conversation context being lost after several messages, so agents keep context in longer conversations.
* Fixed LLM-as-Judge error responses not rendering correctly while streaming is in progress.

## Version 1.9.0 - May 8, 2026

### Features

* **Agent & Tool Scaling: Kafka Based Message Queue & Worker Services**
Kafka-backed asynchronous and batch inference support for agents and tools.
Batch inference allows submission of multiple requests in a single operation.
Standalone Agent Worker and Tool Worker services with independent configuration and health monitoring.
Demand-based tool worker execution with parallel, non-blocking agent workers for horizontal scaling.

* **Tool Versioning System**
Comprehensive tool versioning with full version history, rollback capabilities, and version-aware agent bindings.
Export, import, cleanup, backup, and recycle bin functionalities are fully version-aware.

* **LiteLLM Proxy Server Integration**
LLM call routing through LiteLLM proxy server, configurable via `USE_LITELLM_PROXY_FLAG` environment variable (can be enabled or disabled without code changes).
Full cost map support across all configured models.

* **Token & Cost Tracking**
Per-request token usage and cost tracing.
Background schedulers for automated cost aggregation and reporting.
LLM wrapper classes for accurate token usage tracking across providers.

* **Tool Code Execution Sandboxing**
Secure sandbox environment for tool code execution.
Restricted access to `.env` variables, internal `src` packages (except `load_model`), and environment secrets.

* **Tool & MCP Server Export / Import**
Full export and import support for tools and MCP servers.
Versioned tool export with recycle bin conflict detection, function renaming, and import confirmation with detailed error reporting.

* **Viber Agent Integration**
Viber Chatbot Assistant with natural-language agent creation, tool discovery, knowledge-base integration, guided configuration, and agent verification.
UI features include draggable floating icon, file upload, and session-based history.

* **Cross Department Resource Sharing**
Sharing of tools, MCP tools, knowledge bases, agents, and workflows across departments.

* **Email Notifications & Multi Approval Registration**
SMTP-based email notifications for access requests and approvals.
Bulk approval and rejection of registration requests by Admin and SuperAdmin.

* **Backup, Export & Chat History Cleanup**
System Utility in Admin page for backing up tools, agents, MCP servers, and workflows with automatic GitHub sync.
Admin-initiated cleanup of orphaned items with detailed preview reports for review before execution.
SuperAdmin chat history cleanup.

* **Chat File Upload for Workflows**
File upload support during workflow-based chat inference sessions.

* **MCP Server Management Enhancements**
Improved CRUD operations for remote MCP servers including URL updates.
npx execution support for external MCP servers.
Auto-onboarding of pre-defined MCP servers with public visibility.
Run button for remote MCP server connectivity testing.

* **Custom Headers for MCP & Agent Inference**
Custom HTTP header configuration for MCP server connections and agent inference middleware.

* **Standalone File Server for User Uploads**
Dedicated file server for browsing and downloading user-uploaded files without authentication.

### Enhancements

* **Workflow Terminology Standardization**
Renamed "Pipelines" to "Workflows" across the entire application.

* **Recycle Bin Enhancements**
Resource recreation (agents, tools, MCP servers) permitted when existing names are present in recycle bin. Naming conflicts are resolved during restore instead of creation.
Version-aware restore for tools.
MCP pre-creation validation to prevent duplicate conflicts.

* **RBAC Enhancements**
Fine-grained permissions added for servers, workflows, and agent exports.
Admin can do multi-delete operations across all resource types (agents, tools, MCP servers, workflows, knowledgebases, evaluations, groups, secrets, and access keys).

* **Deployment Stability**
Kubernetes YAML ENV override support.

* **Base64 Encoding for Sensitive Data**
Base64 encoding applied to tool and MCP tool code submissions, password fields, and all auth forms (login, signup, change password, data connectors).

* **Admin Tool Flexibility**
Admins can update tools and MCP servers while actively bound to agents.

### Fixes

* Resolved SAST vulnerabilities across API and UI layers.

### Hotfix

* **Tool Code Copy**
Resolved an issue where large tool code could not be copied reliably. Code exceeding the supported clipboard size is now automatically exported as a downloadable Python file.

---

## Version 1.8.0 - March 11, 2026

### Features

* **Google ADK Framework Support**
Added support for the Google ADK framework across agent templates.

* **Inference Configuration Settings**
Introduced Inference Configuration Settings to allow admins to configure thresholds and iteration limits for evaluators, validators, and critics.

* **Blob Storage Integration**
Implemented blob storage for tool files, chat uploads, and export agent artifacts, replacing local directory-based storage.

* **Selective Tool Interrupt for Hybrid Agents**
Extended selective interrupt capabilities to Hybrid templates for more controlled tool execution.

* **Agent Welcome Message System**
Added a system-generated welcome message for agents and if required user can also modify the welcome message.

* **File Upload in Chat Inference**
Enabled uploading files directly during chat inference sessions.

* **Cloud-Based Tool File Management**
Tool files are now uploaded and stored in cloud storage through a unified file manager.

* **Pipeline-Aware Chat Details**
Chat details API now returns full pipeline metadata where applicable.

* **File-Based Context Management**
Introduced file-based context persistence using markdown files and shell-command tools for stateful agent conversations.

* **Python Tool → MCP Local Server Conversion**
Added automation to convert Python-based tools into MCP local server tools.

* **Agent–Knowledge Base Mapping**
Implemented mapping between agents and knowledge bases for seamless knowledge integration.

* **Auto-Onboarding of Sample Tools, Agents & Pipelines**
Added functionality to automatically onboard sample tools, agents & pipelines at application startup.

* **Tool & Validator Search Filters**
Added filtering capabilities for tools and validators in paginated search.

* **Tool Onboarding Assistant**
Implemented automatic tool code generation using LLM capabilities.

* **Role-Based Access Control (RBAC)**
Added a department-based RBAC system controlling permissions for viewing, creating, updating, deleting, and executing tools, pipelines, and agents.

### Enhancements

* **UI & Performance**
Export Agent Performance Enhancements with caching and parallel processing (ThreadPoolExecutor) to speed up dependency analysis.
Extended blob support for export artifacts.

* **Pipeline Execution Quality**
Improved parallel pipeline execution logic.
Corrected older/duplicate outputs.
Resolved rate-limit and context-limit related failures.
Improved pipeline history retrieval.

* **Hybrid Template Quality**
Added validator support to hybrid template.
Fixed logic combining verifiers and validators.

* **Metrics & Evaluation**
Introduced agent-type-based efficiency metrics.
Improved evaluation service with agent-type filtering.

* **Onboarding & Performance**
Parallelized LLM calls for faster agent onboarding and updating.
Onboarded chatbot-related resources automatically on server start.

### Fixes

* Fixed Arize Phoenix tracing integration.
* Eliminated duplicate/extra streaming responses from Hybrid agents.
* Corrected hybrid response time calculations.
* Fixed missing docstrings for async tool methods.
* Fixed improper handling of resource usernames across user preferences and resource management.
* Corrected missing display of feedback lessons in UI-related API responses.

---

## Version 1.7.0 - February 3, 2026

### Features

* **Agent Pipelines**
Introduced agent pipeline feature for chaining multiple agents to create deterministic workflows.

* **Selective Tool Interrupt**
Enabled selective tool interruption for agent templates (React, React Critic, Planner Executor, Planner Executor Critic, Meta, and Meta Planner).
Expanded support to include both tools and agents.

* **Meta & Meta Planner**
Added plan verifier for Planner Meta agent template.
Enabled validator support for Meta and Planner Meta agents.
Enabled SSE streaming for Meta and Planner Meta agent responses.
Meta and Meta Planner can now bind React Critic (RC) and Planner Executor (PE) worker agents (previously restricted to React and Planner-Executor-Critic).

* **Hybrid Agent**
Enabled SSE streaming for hybrid agent template.

### Enhancements

* **Chat & UX**
Plans are displayed for planner agents even after SSE steps complete and regardless of plan verifier toggle.
Display timestamp for all user queries.
For Meta and Planner Meta agents, feedback buttons are now shown for the final response.

* **Export Agent**
Enabled SSE streaming for export agent inference.
Introduced validator support within export agent workflows.
Added ability to export agents along with tool dependencies and base requirements.
Updated and improved inference and export endpoints for consistency.
Reduced image sizes during export and trimmed requirements/dependency packages.
Removed unused imports and integrated new response time logic.

* **Tools & Admin**
Tools saved as files on server during onboarding/update; supports update, delete, and restore aligned with DB logic.
Admins can view installed packages, find missing dependencies referenced by older tools, and list pending modules needed for new tools (module name, tool code, user email, timestamp).

* **Database & TTL**
All database names configurable via .env.
Modified logic for restoring long-term memory records in TTL system (fixed previous error during restore).
MCP servers have recycle bin with TTL on deletions; endpoint to restore MCP servers from recycle bin items.
Detect and display unused MCP servers in the unused tab on Admin page.

* **Evaluation & Feedback**
Persist evaluation and validation feedback (like/dislike/regenerate) for chat inferences to database.

### Fixes

* Resolved UI display issues and fixed feedback reset in plan verifier.
* Fixed epoch handling in React Critic and Planner-Executor-Critic templates.
* Resolved infinite loop in evaluation flow.
* Fixed response time calculation for all agent templates.
* Added exception handling to manage SBERT model connection failures.
* Fixed Ground Truth page to display toast message for streaming response errors instead of leaving screen in idle state.

## Version 1.6.0 - December 18, 2025
Everyone Release Notes – 1.6.0
 
### Features
* Live Steps with Streaming (SSE)
Added Server-Sent Events (SSE) for real-time step-by-step execution displayed in chat when a query is sent (LangChain-based agent templates).
Users can click on each step for a detailed view.
* Validators Framework
Users can now create validators similar to tools and map them to agents during onboarding or updates. Agent responses are validated internally when a validator is linked. Added Validator toggle in the chat screen to apply validators for that agent.
* Context Agent (@) in Chat
Introduced a new “@” button to add a context agent alongside the main agent. Context agent learns from main agent’s queries and responses for improved contextual understanding.
* Agent Verifier Toggle
Added agent verifier toggle for Meta and Meta Planner templates in chat, similar to tool verifier for other templates.
* Grafana Dashboard Integration
New header button to open Grafana dashboard in a separate tab.

### Enhancements
* File Upload Enhancements
Revamped file uploads section with a collapsible folder structure for better readability.
* Evaluation Enhancements
Added support for running online evaluations for Meta and Planner Meta agents, enabling real-time quality assessment of agent responses.
* Agent Enhancements
Updated React Critic Agent to include tool metadata for better context awareness.
* Data Connector Enhancements
MongoDB insert operation restricted to single mode.
* Performance & Reliability
    * Enhanced TTL cleanup logic with configurable RECYCLE_BIN_RETENTION_DAYS.
    * Implemented permanent deletion for old checkpoint records.
    * Evaluation records now saved to the database in the background for smoother and faster user experience.
    * Decoupled model dependencies from tool validation (removed hardcoded gpt-4o).
    * Enabled passing updated tool context to response generator for improved response quality during tool interrupt.

### Fixes
* Added confirmation popup on Delete of chat.
* Canvas hidden for older queries.
* Applied DAST & SAST related fixes across UI and backend.
* Corrected “created by” key to return username instead of email.
 
 
## Version 1.5.3 – November 17, 2025
* Introduced a new screen which provides a comprehensive methodology for measuring the reliability and resilience of AI agents through systematic evaluation of response consistency and robustness against challenging inputs.
* Enhanced functionality with security fixes, updated configurations, and GitHub push support (requires environment variable configurations in UI).
* Added support for consistency and robustness checks for exported agents.
* Added a new Hybrid Agent template, which is a pure Python-based template, with advanced capabilities present in other templates.
* Data Lifecycle Management
* Implemented Time-To-Live (TTL) for automatic cleanup of unused tools/agents.
* Fixed SQL injection vulnerabilities.
* Added malicious code detection and enhanced validation logic for tools.
* Implemented refresh token support for authentication, enhancing security and session management.
* Added Server-Sent Events (SSE) for live streaming of evaluation results (LLM as Judge & Ground Truth).
* Connected bi-encoder and cross-encoder models to hosted servers via URLs.
* Added temperature slider for models in chat screen.
* Revamped evaluation screen with three-column layout.
* Added support for tables, JSON, images, email and use-case specific cards in Canvas.
* Added error handler to have control over application errors.
* Removed .env file from codebase and replaced with .env-example.
* Expanded MCP Server tooling with support for running/testing mcp tools.
* Introduced a new context flag that, when disabled, prevents old chat history from being included in the agent's context.
* Added support for running online evaluations during agent inference, enabling real-time assessment of agent outputs
* Fixed code preview plugin and Admin screen design issues.
* Removed guest user login.
* Fixed filter/tag issues in listing pages.
* Updated chat history to fetch respective session to proceed with the chat with out issues.
* Role-Based Access Control (RBAC):
   Restricted access for users with USER role:
   Removed Tools, Agents, Data Connector, and Vault screens.
   Hidden debug steps and online evaluation in chat.
   Added restrictions on API endpoints for Tools, Agents, and Data Connector.
* Tool Validation Enhancements:
   Refined validation logic to improve accuracy and reduce false warnings.
   Fixed previous validation issues for better reliability.
   Updated React Critic Agent to include tool metadata for better context awareness.
* Removed unwanted/unused modules from `requirements.txt` to streamline dependencies.
* Bug Fixes:
   Fixed issue where error popup did not auto-hide when navigating to a different page.
   Corrected supported file types for Knowledge Base uploads.
   Allowed multiple file uploads only for Knowledge Base.
   Default port value converted to integer for data connector .

## Version 1.4.2 – September 26, 2025
*  Removed monaco code editor 

## Version 1.4.1 - September 23, 2025

*  Toggle feature for adding enabling or disabling of canvas.
*  Toggle to include context for the chat.
*  Admin screen scrolling fixed.
*  Update user defect fixed.
*  Added filter by server type in list of servers in tools and agents pages.
*  Filter by tags to show only for Servers in Filter Modal in update agent.
*  Guest login not able to chat.
*  Application title in browser tab changed to 'IAF'.
*  Tags button moved from the mapped section to the top of the screen in updated Agent page.
*  Added page total count for list of tools, list of servers, list of servers.


## Version 1.4.0 - September 5, 2025

*  **Dynamic Canvas Previewer** - In chat screen based on user query we show custom canvas for more visualisation of the data, Canvas can render Table, Chart, Image, Programming code preview, JSON viewer dynamically based on the response.
*  **MCP Servers** - Users can connect to MCP server(s).
*  **Data Connectors** - Provision to connect private database. Currently supports SQLite and MySQL. MongoDB yet to be allowed.
*  **Code Execution** - while tool onboarding users can run the python code to check for the output or errors.
*  **Prompt/Query suggestions** - In chat screen now users can choose from history of prompts or from prompt suggestions.
*  **JWT based Authentication** - Users are now authneticated using JWT bearer token.
*  **Memory** - Imlemented memory implementation for system responses in chat for future context and system references.
*  Code clean up.
*  Minor corrections and improvsations on UI.
*  Learning page added 'lesson'.

## Version 1.3.0 – July 31, 2025

*  **Continued Modularization:** Further modularized key functionalities, including feedback learning and evaluation metrics, for improved maintainability and integration into agent export.
*  **Configuration:** Introduced configurable CORS origins and SBERT model paths via environment variables.
*  **System Stability:** Addressed public/private key management issues.
*  **Development & Integration:** Performed legacy code cleanup and unified API access through FastAPI integration.
*  **UI & Agent Fixes:** Released Chat UI Version 2.0 (Inference page design with new look), added a new Data Connectors page, corrected API endpoints due to modularity changes, and resolved issues on agent screens related to Meta/Planner Meta Agents, System Prompts, and Evaluation metrics menu item changes.
*  **Inference Output Format Restructuring:** Restructured API endpoints' inference output to include a list of all tools invoked during the agent inference call along with their corresponding outputs.

## Version 1.2.0 - July 25, 2025

*  **Code Architecture Modernization:** Refactored code using Object-Oriented Programming (OOP) principles, introduced modular service layers (AgentService, ToolService, and TagService), and implemented a repository pattern with database connection pooling for improved performance.
*  **Enhanced Agent Templates:** Streamlined Multi-Agent templates, adding a Planner & Executor configuration and a React & Critic setup for focused evaluation.
*  **Advanced Features:**
    *   Introduced Ground Truth Based Evaluation for precise agent output assessment.
    *   Integrated Knowledge Base support for React agents.
*  **Database & Connectivity:** Enhanced Data Connector functionality to support multiple databases (SQLite, PostgreSQL) and updated existing functions for PostgreSQL migration.
*  **Security & Management (Vault):** Developed a centralized Secrets Handler module for secure management of sensitive information, including public and private secrets.
*  **Monitoring Improvements:** Enhanced telemetry with trace ID fixes and session tracking, and modularized chat-related logic into dedicated service layers.
*  **Admin & UI Refinements:** Improved Recycle Bin logic, added API endpoints for listing markdown files, introduced new UI pages for Ground Truth and Secrets, and resolved various defects across admin screens and tool mapping.


## Version 1.1.0 - July 17, 2025

*  **Admin Panel:** Launched a comprehensive Admin Panel with features for:
    *   User registration, User profile updates, and a recycle bin for deleted items.
    *   Evaluation Dashboard displaying evaluation results, tool utilization, and agent efficiency scores.
    *   Metric management: Allows admins to trigger evaluations using the "LLM as a Judge" approach.
    *   Feedback Management: Admins can review and approve user feedback before it is used for agent training.
*  **New Agent Templates:**
    *  **Meta Agent (Supervisor Agent):** Supervisor agent template which delegates tasks to worker agents.
    *  **Planner Meta Agent:** Two-stage workflow—first, a planner node generates a step-by-step plan; then, each step is executed sequentially by the meta/supervisor agent.
    *  **Planner-Executor Agent:** Template similar to Multiagent without Critic, with and without "Plan Verifier".
    *  **React Critic Agent:** Template similar to React introduced in version 1.0.0, with the addition of Critic.
*  **Agent Creation & Export:** Users can export the code for any agent, along with the tools used by agents, to run locally and modify as needed.
*  **Feedback Learning:** Agents (React and Multi-Agent) learn from user feedback to improve future responses, subject to admin approval.
*  **System Enhancements:**
    *   Added tool interrupt capability for both React Agent and Multi-Agent workflows, allowing dynamic intervention and correction during tool execution.
    *   Refactored core functions using `async/await` for scalability, and improved feedback handling in the multi-agent system.
*  **Telemetry & Tracing:**
    *   Enabled OpenTelemetry to monitor agent activities and system performance for improved diagnostics, analytics, and framework-level debugging.
    *   Integrated Arize Phoenix for detailed agent tracing and monitoring.
*  **Evaluation Metrics:** Introduced evaluation metrics to assess the performance and efficiency of AI agents, focusing on the "LLM as a Judge" approach.
*  **UI Updates:** Added new UI pages for updating users and managing the recycle bin.


## Version 1.0.0 - May 30, 2025

*  **Tool Management:** Introduced functionality to create, onboard, and manage custom tools (Python functions) for LLM agents, making them reusable. Users can write custom logic for tools to access uploaded file content.
*  **Agent Templates:** Released initial agent templates including:
    *   React Agent for single-task accomplishment.
    *   Multi-Agent system using a Planner-Executor-Critic framework, with an optional "Plan Verifier" mode.
*  **Memory & Interaction:** Implemented simple conversation memory for agents and enabled real-time interaction via chat for inference and task execution.
*  **File Integration:** Added support for file uploads, allowing agents to utilize file content through integrated tools.
*  **UI Enhancements:** Introduced live tracking for agent activities and provided access to documentation via a Help button.

