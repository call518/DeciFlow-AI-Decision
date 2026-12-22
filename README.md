<p align="center">
  <a href="https://youtu.be/WpRIM6wLN8k" target="_blank" rel="noopener noreferrer"><img src="images/DeciFlow-Logo.png" alt="DeciFlow" width="480"></a>
</p>

# DeciFlow — AI Decision Automation for Logs and Conversations

[English](README.md) | [한국어](README.ko.md)

**Which overnight errors need attention first? Who’s still waiting for a callback after yesterday’s support calls?**

DeciFlow applies your team’s criteria to logs and conversations to identify records that need action.
Review each decision alongside the original text and automate recurring follow-up tasks with Python.

[Install DeciFlow](INSTALL.md) · [Try the conversation sample](docs/voc.md) · [Watch the demo](https://youtu.be/WpRIM6wLN8k)

## From Input to Decision

| Input | Example Decision |
| --- | --- |
| Payment log — Authorization timed out. Second attempt succeeded. | Warning · Low urgency · Ticket unlikely to be needed |
| Payment log — All three retries failed. Payment authorization remains unavailable. | Error · High urgency · Ticket likely needed |
| Customer support — “I canceled my booking but haven’t received a refund.” “I’ll check and call you back today.” | Cancellation, change, or refund · Awaiting staff action · Agent responsible |
| Noise complaint — “The environment department will inspect the site tomorrow and report back to you.” | Environmental issue · Agency action pending · Department follow-up needed |

## Where Can You Use DeciFlow?

| Use Case | Recurring Question | How to Use the Decision |
| --- | --- | --- |
| Customer support | Does the customer need to send documents, or does the agent owe them a call? | Group pending follow-ups by owner. |
| Public services | Did the agency explain a procedure or promise a site inspection? | Review cases where the agency still owes a response or action. |
| Application operations | Did a retry succeed, or did the payment ultimately fail? | Assess urgency and whether to open an incident ticket. |
| Security operations | Does the log show a failed login or an explicit access policy violation? | Prioritize events for security review. |
| IT help desk | Is one account locked, or does the report describe a service-wide outage? | Suggest a team and priority for the request. |
| Product reviews | Is the complaint about shipping or a possible product defect? | Identify cases for the quality team to investigate. |
| Data quality | Did the reply miss the customer’s main question? | Flag conversations for a second read. |

Start with bundled support, government, and log examples. Define [custom criteria](docs/criteria.md)
for help desk requests, product reviews, or data quality checks.

## From Decision to Follow-Up

- **Write criteria in plain language.** For example, “Classify errors that recover on retry as warnings. Flag only final failures for ticket review.”
- **Assess several aspects of each record.** Classify the issue, score its urgency, and estimate the probability that it needs follow-up in one request.
- **Apply the same criteria to past and incoming records.** Analyze saved files in **Batch** mode and monitor new logs in **Realtime** mode.
- **Review uncertain decisions.** Compare the source text with option probabilities and record corrections alongside the original AI decision.
- **Automate follow-up.** Save results to Elasticsearch with the bundled Python Action, or write your own Action to send alerts or open tickets.
- **Choose where the model runs.** Run Laya on your own server or use Jev, a paid hosted API.

**How Fast Are the AI Engines?**

- [Laya benchmarks](https://github.com/NandhaKishorM/laya/blob/main/BENCHMARKS.md#speed-tesla-t4) report median latency of **32.8 ms** for the multilingual model and **39.5 ms** for the English model on an NVIDIA Tesla T4 with one question per request.
- [TypeSafe, the developer of Jev](https://typesafe.ai/blog/introducing-system-one-models-and-jev), reports **70–500 ms** from request to response for decision tasks.

The measurements use different conditions and aren't directly comparable. Check the DeciFlow dashboard for processing times and throughput on your own runs.

[![DeciFlow classifying logs and showing reviewable results](images/DeciFlow-Demo-Screenshot-2026-10-11-034530.png)](https://youtu.be/WpRIM6wLN8k)

[Watch the demo video on YouTube →](https://youtu.be/WpRIM6wLN8k)

## Overview

**DeciFlow** turns text logs and structured conversation records into typed AI
decisions, keeps the evidence available for human review, and can run Python Actions
after classification. It reads local, SSH, and HDFS Sources and displays results in
a browser. Existing files can be investigated in Batch mode; Realtime mode follows
new log events.

- **Laya server:** runs the decision model on the same host or a separate host. DeciFlow nodes connected to a shared Laya server need no local GPU or PyTorch.
- **Jev:** alternative paid hosted inference API. DeciFlow reads the data and sends events to the selected engine; Laya is the default, with no automatic fallback to paid Jev.
- **OAuth2-Proxy:** optional Google sign-in and HTTPS.

## From Input to Action

| Step | What DeciFlow Does |
| --- | --- |
| Input | Reads text logs or structured conversations from local, SSH, or HDFS Sources. |
| Decision | Applies your Criteria to produce typed `choice`, `score`, or `noul` results. |
| Review | Keeps the source text, probabilities, provider response, and human corrections together. |
| Action | Optionally runs Python code after classification and records the outcome. |

Unlike a log search or summarization tool, DeciFlow turns explicit Criteria into
structured, reviewable decisions. Use the same Task model for historical Batch
investigations and Realtime monitoring.

## Installation

Choose one installation method in **[Installation and Configuration →](INSTALL.md)**

- [PyPI: pip or uv tool](INSTALL.md#pypi)
- [Docker Compose with Git Clone](INSTALL.md#docker-compose)
- [CLI from a Git Checkout](INSTALL.md#direct-processes)

The installation guide covers prerequisites, engine connections, storage,
authentication, startup, verification, and maintenance for each method.

- **Configuration:** CLI, direct server startup, and `compose.sh` read only the file selected by `DECIFLOW_ENV_PATH`.
- **Initialization:** `deciflow init` creates `~/.config/deciflow/.env`; export its path before running DeciFlow.
- **Reference:** see [configuration](docs/configuration.md#environment-file-locations).


## Concepts

| Component | Role |
| --- | --- |
| Source | A reusable local, SSH, or HDFS input definition. TEXT uses event chunks; JSONL processes one object per line. |
| Criteria | A named profile defining the decisions, options, instructions, and review rules for an event. |
| Decision | A `choice`, `score`, or `noul` judgment. A profile can combine multiple named decisions in one request. |
| Action | Optional Python code that runs after a classification; outcomes are recorded separately. |
| Task | The Source, Criteria, chunk settings, optional Actions, and execution schedule to use together. |
| Run | One execution of a Task, with frozen settings, progress, results, and history. |
| Review | Typed human corrections stored alongside the original AI predictions. |

The workflow is **Source → Criteria → optional Actions → Task → Results → Review**.
Batch Tasks run manually or on a schedule. Realtime Tasks monitor new events until
stopped. Active runs retain their original settings when definitions are edited.
DeciFlow does not create tickets automatically; follow-up behavior belongs to Actions.

## Architecture

[![Ask DeepWiki](https://img.shields.io/badge/Ask-DeepWiki-blue)](https://deepwiki.com/call518/DeciFlow)

![DeciFlow architecture](images/DeciFlow-Architecture.png)

DeciFlow reads an event, applies the Task's Criteria through Laya or Jev, validates
the response, and stores results and Action outcomes in SQLite. Source readers and
inference share bounded concurrency. Multiple SSH Hosts produce unified results
while retaining per-host collection status. The UI can reconnect to a run without
repeating classification; Tasks continue when the browser is closed.

Definitions, run history, original inputs, decisions, and reviews persist in the data
store. Checkpointed Batch and Realtime runs can resume after a server restart;
paused runs remain paused. Recovery validates that the original files still match.
See [Task recovery](docs/tasks.md#recovery-after-a-server-restart) and
[Result Storage](docs/configuration.md#storage) for requirements and limits.

## Capabilities

- **Interface language** — Choose English or 한국어 in **Settings → Configurations → User Interface**. DeciFlow remembers the choice in this browser and uses it for new AI Analysis windows.
- **AI Analysis:** review a selected result against its saved input and Criteria
  in a movable, resizable popup window. Choose OpenAI or an OpenAI-compatible server such as Ollama
  independently in **Configurations → AI Assistance**. See [result analysis](docs/results.md#ai-analysis).
- **Flexible decisions:** combine category choices, probability-weighted scores, and
  yes/no probabilities. System profiles cover Normal, Warning, Error, Security,
  Other, urgency, and work-ticket probability.
- **Evidence and review:** inspect probabilities, Criteria, raw provider responses,
  format-validation failures, and human corrections. Export complete or reviewed
  results as JSON. Certain does not guarantee accuracy.
- **Investigation and monitoring:** Batch and Realtime Tasks, cron schedules,
  pause/resume, multi-host inputs, and durable history.
- **Result exploration:** charts, whole-run filters, cursor pagination, and shareable
  URLs. Decision filters affect result cards; other filters also update Overview.
  Display choices do not trigger new inference.
- **Measured processing:** run-level elapsed time, throughput, and latency
  percentiles. Filtering and pagination do not change run metrics.
- **Controlled automation:** Python Actions, recorded execution errors, reusable
  settings, reference checks, and confirmation for destructive maintenance.
- **AI-assisted Criteria:** draft or revise profiles with OpenAI, an OpenAI-compatible server,
  or Ollama after reviewing sample data.
  See [Criteria](docs/criteria.md#generate-criteria-with-ai).

## Example Applications

Operational logs are the starting point: access logs, application failures, and
system events. Bundled consultation examples also demonstrate decisions about
inquiry type, handling status, follow-up ownership, urgency, and follow-up need.

| Bundled Example | Purpose |
| --- | --- |
| [Sample VOC Asia Culture Center Consulting QnA](docs/voc.md) | Classify complete customer-agent conversations and review outstanding follow-up. |
| [Sample VOC Central Gov Consulting QnA](docs/voc.md#government-qna-sample) | Distinguish policy explanations, application guidance, referrals, and outstanding agency actions. |
| [Sample VOC Local Gov Consulting QnA](docs/voc.md#local-government-qna-sample) | Classify local-government inquiries and commitments supported by conversation evidence. |

Bundled sample names begin with **Sample**. The consultation Criteria are Korean;
they do not verify current law. Samples demonstrate a workflow, not a measured
accuracy guarantee. Traffic analysis, manufacturing decisions, and image inspection
would require additional integrations and domain validation; image inspection also
requires a vision model.

## Limits and Data Handling

- File reads are incremental, but memory use still depends on active files and
  event size. Automatic multiline event-boundary detection is not implemented.
- Laya and Jev have request budgets and provider-specific limits. Truncated or
  invalid responses are rejected; inspect result warnings and response details.
- Wildcards select matching files, not just text logs. Binary/compressed files and
  both active and rotated copies can cause failures or duplicate analysis. Local
  read/UTF-8 failures stop the run; SSH reader failures are recorded per Source/Host.
- [Realtime processing policy](docs/tasks.md#realtime-processing-policy) defaults to **Process All**. **Latest Only** selects the newest complete chunk per file and reports skipped bytes and their share of the covered data. Skipped events receive no decisions or Actions. Rapid rotation and copy-truncate/regrowth can lose events in either mode.
- Higher client concurrency does not guarantee greater inference throughput.
  Engine capacity and admission limits apply.
- Laya receives inputs on your selected server; Jev sends them to TypeSafe and
  incurs charges. AI authoring sends reviewed samples and AI Analysis sends selected evidence to their respective providers. OpenAI requests incur charges. Result storage
  includes original inputs and Action outcomes. Protect data and backups;
  disk retention is not automatic.

See [Sources](docs/sources.md), [Usage](docs/usage.md), and
[Configuration](docs/configuration.md) for detailed behavior and limits.

## Documentation

| Guide | Contents |
| --- | --- |
| **[Installation and Configuration](INSTALL.md)** | Three complete installation methods, deployment settings, and lifecycle commands |
| [Documentation Index](docs/README.md) | All user guides and technical references |
| [Tasks](docs/tasks.md) | Execution modes, scheduling, history, and recovery |
| [Sources](docs/sources.md) | Input formats, paths, SSH trust, and HDFS |
| [Criteria](docs/criteria.md) | Typed decision profiles and AI-assisted authoring |
| [Python Actions](docs/actions.md) | Follow-up code, environments, and outcomes |
| [Usage](docs/usage.md) | Navigation, charts, filters, review, export, and timing |
| [Result JSON](docs/results.md) | Request/result examples and field reference |
| [Configuration](docs/configuration.md) | Environment reference, operational overrides, logging, and maintenance |
| [Development and Releases](docs/development.md) | Tests, model evaluation, package verification, and publishing |
| [Changelog](https://github.com/call518/DeciFlow-AI-Decision/releases) | CHANGELOG.md assets on GitHub Releases |

[Laya](https://github.com/NandhaKishorM/laya) · [Jev](https://docs.typesafe.ai/introduction/quickstart)
