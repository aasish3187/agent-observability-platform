# UI/UX PRD — Agent Genome
## The Observability & Governance Layer for Enterprise AI Agents

**Version:** 1.0
**Date:** July 27, 2026
**Platform:** Web (Next.js + React + TypeScript + Tailwind)
**Target Devices:** Desktop-first (1920px+), responsive to 1440px; tablet support secondary

---

## Part 1: Design Direction & System

### 1.1 Design Thesis

Agent Genome is an **infrastructure monitoring platform**, not a chatbot UI. The design language borrows from observability tools (Datadog, Grafana, Kubernetes Dashboard) but with a critical difference: instead of monitoring servers and metrics, we're watching **AI agents as living entities in a network**, observing their behaviors, costs, risks, and dependencies.

Visual direction:
- **Clean, minimal, high-information-density interface** — every element conveys actionable data
- **Dark-mode first** (neural/deep-tech aesthetic) with a carefully chosen accent that signals "AI intelligence" without defaulting to acid green
- **Graphs and node visualizations** as first-class citizens (Agent Genome's unique signature)
- **Real-time, live updates** — agents are living systems; the UI should feel alive
- **Clear hierarchy:** overview → drill-down → action

### 1.2 Color Palette

| Name | Hex | Role | Usage |
|---|---|---|---|
| **Slate-900** | `#0f172a` | Base / Background | Page background, card backgrounds |
| **Slate-800** | `#1e293b` | Secondary surface | Sidebar, panels, component backgrounds |
| **Slate-700** | `#334155` | Tertiary / Borders | Dividers, subtle borders, disabled states |
| **Slate-400** | `#cbd5e1` | Text secondary | Secondary labels, metadata |
| **Slate-200** | `#e2e8f0` | Text primary | Body text, primary labels |
| **Slate-50** | `#f8fafc` | Text contrast | High-contrast accents, hover states |
| **Cyan-500** | `#06b6d4` | Accent / Primary | Agent status (active), interactive hover, links |
| **Emerald-500** | `#10b981` | Success / Healthy | Status indicator (healthy agents, successful calls) |
| **Amber-500** | `#f59e0b` | Warning | Status indicator (degraded, high cost, warnings) |
| **Rose-500** | `#f43f5e` | Error / Critical | Status indicator (failed agents, security violations) |
| **Indigo-500** | `#6366f1` | Secondary accent | Model names, secondary highlights |

**Why these choices:**
- Deep slate creates a tech/infrastructure feel (not playful, not corporate)
- Cyan as primary (not green or purple) signals "observable, intelligent systems" — distinct from Claude UI
- Semantic colors (emerald/amber/rose) map directly to agent health states
- High contrast on dark backgrounds for accessibility and readability in real-time monitoring scenarios

### 1.3 Typography

| Role | Font | Usage | Style |
|---|---|---|---|
| **Display (H1)** | Inter, 32px, Bold (700) | Page titles, hero metrics | All caps for section headers only |
| **Heading (H2)** | Inter, 24px, Semi-bold (600) | Card titles, section breaks | Sentence case |
| **Subheading (H3)** | Inter, 18px, Semi-bold (600) | Subsection titles, graph labels | Sentence case |
| **Body** | Inter, 14px, Regular (400) | Paragraph text, descriptions, UI labels | Sentence case |
| **Label** | Inter, 12px, Medium (500) | Form labels, data table headers, badges | Sentence case, can be caps for very small tags |
| **Monospace (data)** | JetBrains Mono, 12px, Regular | Agent IDs, API endpoints, code snippets, metrics | As-is (preserve case) |
| **Metric (large)** | Inter, 48px, Bold (700) | Cost totals, large KPIs, graph data points | Numbers only; right-aligned |

**Why Inter + JetBrains Mono:**
- Inter: clean, neutral, works at all sizes, excellent at small sizes (critical for data-dense UIs)
- JetBrains Mono: familiar to engineers; used for anything that looks "technical" (IDs, code, API names)

### 1.4 Layout System & Spacing

**Grid:** 8px baseline
- Padding: 8px, 16px, 24px, 32px
- Gaps: 8px (tight), 16px (standard), 24px (section)
- Border radius: 6px (tight cards), 8px (buttons), 0px (data tables — no curves on dense info)

**Max width:** 1920px desktop; 1440px standard; 768px tablet; 375px mobile (secondary support)

**Sidebar:** 256px (collapsible to 64px icon-only)
**Main content:** Remaining width, max 1400px

### 1.5 Component Tokens

| Component | Dark Mode | Usage |
|---|---|---|
| **Card** | `bg-slate-800 border border-slate-700 rounded-6px` | Panels, metric cards, agent cards |
| **Button (primary)** | `bg-cyan-500 text-slate-50 hover:bg-cyan-600` | CTA, search, create actions |
| **Button (secondary)** | `bg-slate-700 text-slate-200 hover:bg-slate-600` | Toggle, filter, non-primary actions |
| **Button (ghost)** | `text-cyan-500 hover:bg-slate-700` | Links that behave like buttons |
| **Input field** | `bg-slate-900 border border-slate-600 text-slate-200 rounded-6px` | Search, form fields |
| **Badge (health)** | `bg-emerald-500 text-slate-50 rounded-full px-2 py-1` | Healthy agent indicator |
| **Badge (warning)** | `bg-amber-500 text-slate-50 rounded-full px-2 py-1` | Degraded, high cost |
| **Badge (error)** | `bg-rose-500 text-slate-50 rounded-full px-2 py-1` | Failed, security violation |
| **Data label** | `text-slate-400 text-12px` | Metric descriptions, secondary info |

---

## Part 2: Core Pages & User Flows

### 2.1 Page Hierarchy Map

```
┌─ Login / Onboarding (if unauthenticated)
│
├─ Dashboard (HOME - entry point after login)
│  ├─ Overview KPIs
│  ├─ Live event stream
│  └─ Quick search
│
├─ Agent Catalog
│  ├─ Grid/List view of all agents
│  ├─ Filter by status, team, cost, model
│  └─ Agent Card → click to detail
│
├─ Agent Detail Page (per agent)
│  ├─ Header (agent name, status, owner)
│  ├─ Dependency graph (models, tools, data)
│  ├─ Metrics (cost, latency, error rate, events)
│  ├─ Timeline / event log
│  ├─ Policies & security
│  └─ Settings & configuration
│
├─ Dependency Graph (global)
│  ├─ Interactive force-directed graph
│  ├─ Filter by agent/model/tool/datasource
│  └─ Drill into any node
│
├─ Cost Analytics
│  ├─ Cost breakdown by agent
│  ├─ Cost by model
│  ├─ Cost by team/department
│  ├─ Trend over time
│  └─ Optimization recommendations
│
├─ Security & Policies
│  ├─ Policy manager
│  ├─ Access control matrix (agent × data source)
│  ├─ Violation alerts
│  └─ Audit log export
│
├─ Alerts & Monitoring
│  ├─ Active alerts
│  ├─ Alert configuration
│  └─ Notification integrations (Slack, email)
│
└─ Settings & Admin
   ├─ Team management
   ├─ API keys / SDK setup
   ├─ Integrations
   └─ Platform settings
```

---

## Part 3: Detailed Page Specifications

### Page 1: Login / Onboarding

**Purpose:** Authenticate user, collect workspace info on first login

**Layout:**
```
Full-screen, centered modal, dark background

[Agent Genome Logo]
Agent Genome
The AI Agent Operating System

[OAuth buttons or email/password]
Sign in with Slack | Sign in with Google | Email

[or]

Email: ______
Password: ______

[Sign in button]

[Forgot password link]
```

**Elements:**
- Hero text: "The Observability Layer for Enterprise AI Agents"
- OAuth integrations (Slack, Google, GitHub) for quick onboarding
- Email/password fallback
- "First time? Create workspace" link
- Privacy policy + terms footer

**On first login (onboarding flow):**
1. **Welcome screen:** "Welcome to Agent Genome" + skip tutorial option
2. **Workspace setup:** Name your workspace, add team members
3. **SDK setup:** Copy Python install command, paste into your agent code
4. **Test connection:** Register your first agent (with a guided 30-second walkthrough)
5. **Done:** Redirect to Dashboard with a "Your first agent is live" banner

---

### Page 2: Dashboard (Home / Overview)

**Purpose:** First thing user sees after login; real-time snapshot of agent health, costs, and activity

**Structure:**

```
[HEADER]
════════════════════════════════════════════════════════
Agent Genome                           [Search] [Workspace] [Notifications] [Profile]
════════════════════════════════════════════════════════

[LEFT SIDEBAR - collapsible]
════════════════════════════════════════════════════════
🏠 Dashboard        (active/highlighted)
📊 Agent Catalog
🔗 Dependency Graph
💰 Cost Analytics
🔒 Security & Policies
🚨 Alerts
⚙️  Settings

[SEARCH BAR - sticky top]
════════════════════════════════════════════════════════
🔍 Search agents, tools, or data sources...    [Filters ▼]

[MAIN CONTENT - scrollable]
════════════════════════════════════════════════════════

[KPI CARDS - 4 columns, row 1]
┌─────────────────┐  ┌──────────────────┐  ┌────────────────┐  ┌──────────────┐
│ AGENTS          │  │ HEALTHY          │  │ WARNINGS       │  │ TOTAL COST   │
│ 247             │  │ 234 (95%)        │  │ 10 (4%)        │  │ $12,847      │
│ Registered      │  │ ✓ Emerald badge  │  │ ⚠️ Amber badge │  │ This month   │
└─────────────────┘  └──────────────────┘  └────────────────┘  └──────────────┘

[TABS - 3 options]
┌────────────────────────────────────────────────────────┐
│ Overview  │  Recent Events  │  Alerts  │
└────────────────────────────────────────────────────────┘

[TAB 1: OVERVIEW - default]
════════════════════════════════════════════════════════

[Row 1: Last 24h Activity]
┌─────────────────────────────────────────────────────────┐
│ Activity in Last 24h                                    │
│                                                          │
│ [Line chart: time → agent calls (blue), errors (red)] │
│ 10K calls    150 errors    2.3s avg latency            │
└─────────────────────────────────────────────────────────┘

[Row 2: Agent Status (3-column grid)]
┌──────────────────────┐  ┌──────────────────────┐  ┌──────────────────────┐
│ Healthy Agents       │  │ Degraded/Warning     │  │ Failed Agents        │
│                      │  │                      │  │                      │
│ 234 agents           │  │ 10 agents            │  │ 3 agents             │
│ ✓ All running        │  │ ⚠️ Check them        │  │ 🔴 Action required   │
│                      │  │                      │  │                      │
│ [List top 5] →       │  │ [List top 3] →       │  │ [List all] →         │
└──────────────────────┘  └──────────────────────┘  └──────────────────────┘

[Row 3: Cost Trend (last 7 days)]
┌─────────────────────────────────────────────────────────┐
│ Cost Trend (Last 7 Days)                                │
│                                                          │
│ [Bar chart: day → cost, gradient emerald to rose]       │
│ Daily avg: $1,835  |  Peak: $2,145 (Tue)  |  Low: $1,290 (Fri)
│                                                          │
│ Top 3 cost drivers:                                     │
│ 1. Finance Agent — $4,500 (GPT-4)                       │
│ 2. Vision Agent — $3,200 (Claude 3.5)                   │
│ 3. Refund Agent — $2,100 (GPT-3.5)                      │
└─────────────────────────────────────────────────────────┘

[TAB 2: RECENT EVENTS]
════════════════════════════════════════════════════════
Timeline view (like a feed):

[2024-07-27 14:32:15] ✓ customer-support-agent called CRM-API (success, 240ms, $0.012)
[2024-07-27 14:31:42] ⚠️ finance-agent accessed salary-db (WARNING: out-of-policy scope!)
[2024-07-27 14:30:18] ✓ refund-agent created refund #RF-89234 (success, 1.2s, $0.045)
[2024-07-27 14:29:55] 🔴 vision-agent failed to parse image (error: model overload, retrying...)
[2024-07-27 14:28:30] ✓ email-draft-agent sent 5 drafts (success, 890ms, $0.008)

[Load more...]

[TAB 3: ALERTS]
════════════════════════════════════════════════════════
┌─────────────────────────────────────────────────────────┐
│ 🔴 finance-agent accessed salary database               │
│    Security violation detected at 14:31. Policy scope: finance-db only.
│    [Resolve] [View audit]                               │
├─────────────────────────────────────────────────────────┤
│ ⚠️  vision-agent error rate spiked to 15%               │
│    Normally <2%. Last 10 calls: 2 failed. Check model?  │
│    [Acknowledge] [View timeline]                        │
├─────────────────────────────────────────────────────────┤
│ ⚠️  cost-optimization: refund-agent could save $600/mo  │
│    80% of calls use GPT-4; 95% could use GPT-3.5.       │
│    [View recommendation] [Ignore]                       │
└─────────────────────────────────────────────────────────┘
```

**Interactivity:**
- KPI cards: click to drill into detail page (agents → Agent Catalog, warnings → Alerts, cost → Cost Analytics)
- Charts: hover to see exact values; click to filter timeline
- Agent names in lists: click to open Agent Detail page
- "Load more" in Recent Events: lazy-load next 10 events

**Responsive behavior:**
- On tablet: KPI cards stack to 2 columns
- On mobile: KPI cards stack to 1 column; charts become scrollable

---

### Page 3: Agent Catalog

**Purpose:** Browse, search, and filter all registered agents; start point for diving into any agent

**Structure:**

```
[HEADER]
════════════════════════════════════════════════════════
Agent Catalog                          [Search] [Workspace] [Notifications] [Profile]
════════════════════════════════════════════════════════

[SEARCH + FILTERS - sticky]
════════════════════════════════════════════════════════
🔍 Search agents...              [Filter ▼]  [Sort ▼]  [View: Grid/List]

[FILTER PANEL - collapsible sidebar or inline]
────────────────────────────────
Status
  ☐ Healthy
  ☐ Warning
  ☐ Failed

Team
  ☐ Engineering
  ☐ Finance
  ☐ HR
  ☐ Customer Support

Model
  ☐ GPT-4
  ☐ GPT-3.5
  ☐ Claude 3.5
  ☐ Llama
  
Cost (range slider)
  $0 ———————●———————— $10k

Created
  ☐ Last 7 days
  ☐ Last 30 days
  ☐ Older

[Apply Filters] [Clear All]

[MAIN GRID VIEW - default]
════════════════════════════════════════════════════════
[4-column responsive grid]

┌─────────────────────────┐  ┌─────────────────────────┐  ┌─────────────────────────┐  ┌─────────────────────────┐
│ 🟢 Finance Agent        │  │ 🟡 Vision Agent         │  │ 🟢 Email Draft Agent    │  │ 🔴 Refund Agent         │
│                         │  │                         │  │                         │  │                         │
│ Owner: Ahmed            │  │ Owner: Sarah            │  │ Owner: Mike             │  │ Owner: Lisa             │
│ Model: GPT-4            │  │ Model: Claude 3.5       │  │ Model: GPT-3.5          │  │ Model: GPT-4            │
│ Team: Finance           │  │ Team: Operations        │  │ Team: Customer Support  │  │ Team: Finance           │
│                         │  │                         │  │                         │  │                         │
│ Cost/mo: $4,500         │  │ Cost/mo: $3,200         │  │ Cost/mo: $1,200         │  │ Cost/mo: $2,100         │
│ Calls/24h: 12K          │  │ Calls/24h: 2.5K         │  │ Calls/24h: 5K           │  │ Calls/24h: 8K           │
│                         │  │                         │  │                         │  │                         │
│ Last 24h: ✓ Healthy     │  │ Last 24h: ⚠️ Error 15% │  │ Last 24h: ✓ Healthy     │  │ Last 24h: 🔴 Failed     │
│                         │  │                         │  │                         │  │                         │
│ Tools: 5                │  │ Tools: 3                │  │ Tools: 2                │  │ Tools: 4                │
│ CRM, DB, API, Chat      │  │ Camera, OCR, DB         │  │ Gmail, Slack, DB        │  │ Stripe, DB, Email       │
│                         │  │                         │  │                         │  │                         │
│ [View] [Edit Policy]    │  │ [View] [Edit Policy]    │  │ [View] [Edit Policy]    │  │ [View] [Edit Policy]    │
└─────────────────────────┘  └─────────────────────────┘  └─────────────────────────┘  └─────────────────────────┘

[pagination: < 1 2 3 ... 12 >]

[ALTERNATE: LIST VIEW]
════════════════════════════════════════════════════════
┌──────────────────────────────────────────────────────────────────────────────┐
│ Agent                    │ Status  │ Team    │ Model      │ Cost/mo │ Actions │
├──────────────────────────────────────────────────────────────────────────────┤
│ Finance Agent            │ 🟢 OK   │ Finance │ GPT-4      │ $4,500  │ [View]  │
│ Vision Agent             │ ⚠️ Warn │ Ops     │ Claude 3.5 │ $3,200  │ [View]  │
│ Email Draft Agent        │ 🟢 OK   │ Support │ GPT-3.5    │ $1,200  │ [View]  │
│ Refund Agent             │ 🔴 Fail │ Finance │ GPT-4      │ $2,100  │ [View]  │
│ Duplicate Refund Agent   │ ? NEW   │ Finance │ GPT-4      │ $2,100  │ [View]  │
│ Knowledge Retrieval      │ 🟢 OK   │ Support │ Claude 3.5 │ $800    │ [View]  │
└──────────────────────────────────────────────────────────────────────────────┘
```

**Key features:**

1. **Card view (default):**
   - Show: agent name, owner, model, team, cost/month, calls/24h, health status, tools list, action buttons
   - Hover: highlight card, show "View" and "Edit Policy" CTAs
   - Click: navigate to Agent Detail page

2. **List view (alternative):**
   - Table with sortable columns (Agent, Status, Team, Model, Cost, Actions)
   - Compact, scannable for power users

3. **Search:**
   - Real-time search by agent name, owner, team, or model
   - Results: filter grid in real time

4. **Filters:**
   - Status (healthy/warning/failed)
   - Team (dropdown, multi-select)
   - Model (multi-select)
   - Cost range (slider)
   - Created date (dropdown)
   - [Apply Filters] button syncs URL params

5. **Sorting:**
   - By name, status, cost (high→low), calls (high→low), created date

6. **"Duplicate warning" badge:**
   - If a new or existing agent has >85% similarity to another, show a small badge: "Similar to Finance Agent"
   - Click to compare

---

### Page 4: Agent Detail Page

**Purpose:** Deep dive into a single agent; inspect dependencies, metrics, security policies, audit trail

**URL:** `/agents/{agentId}`

**Structure:**

```
[HEADER - fixed]
════════════════════════════════════════════════════════
[← Back to Catalog]
🟢 Finance Agent                                [Edit] [Settings] [More ⋮]
Owner: Ahmed | Team: Finance | Created: 2024-06-15
════════════════════════════════════════════════════════

[TAB NAVIGATION - sticky below header]
────────────────────────────────────────────────────────
│ Overview  │ Dependency Graph  │ Metrics  │ Security  │ Audit Log  │ Settings  │

[TAB 1: OVERVIEW]
════════════════════════════════════════════════════════

[Row 1: Status badge + quick info]
┌──────────────────────────────────────────────────────────┐
│ Status: 🟢 Healthy                                       │
│ Last activity: 2 mins ago                                │
│ Uptime (last 7d): 99.8%                                  │
│ Current latency: 245ms avg                               │
└──────────────────────────────────────────────────────────┘

[Row 2: Key metrics (4 columns)]
┌──────────────┐  ┌──────────────┐  ┌──────────────┐  ┌──────────────┐
│ Calls (24h)  │  │ Errors (24h) │  │ Cost (month) │  │ Avg Latency  │
│ 12,500       │  │ 3 (0.02%)    │  │ $4,500       │  │ 245ms        │
│ ↑ 8% vs prev │  │ ↓ 12% vs avg │  │ ↑ 5% vs prev │  │ ↓ 3% vs avg  │
└──────────────┘  └──────────────┘  └──────────────┘  └──────────────┘

[Row 3: Configuration summary]
┌──────────────────────────────────────────────────────────┐
│ CONFIGURATION                                            │
│ Framework: LangGraph                                     │
│ Model: GPT-4 (Turbo)                                     │
│ Prompt updated: 2024-07-20                               │
│ Knowledge base version: v3.2                             │
│ Owner: ahmed@company.com                                 │
│ Team: Finance                                            │
│ Created: 2024-06-15 by Ahmed                             │
│ Last modified: 2024-07-24 by Ahmed                       │
│ Policy assigned: finance-scope (CRM, payroll DB)         │
│ Data classification: Internal                            │
│ [Edit] [View history]                                    │
└──────────────────────────────────────────────────────────┘

[Row 4: Activity timeline (last 5 events)]
┌──────────────────────────────────────────────────────────┐
│ RECENT ACTIVITY                                          │
│                                                           │
│ [2024-07-27 14:30:18] ✓ Created refund #RF-89234        │
│                        (success, 1.2s, $0.045)           │
│                                                           │
│ [2024-07-27 14:15:42] ✓ Queried CRM for customer #5432  │
│                        (success, 280ms, $0.012)          │
│                                                           │
│ [2024-07-27 14:02:11] ⚠️ High latency (1.8s)            │
│                        (slower than usual)               │
│                                                           │
│ [2024-07-27 13:58:30] ✓ Updated refund status           │
│                        (success, 320ms, $0.018)          │
│                                                           │
│ [2024-07-27 13:45:00] ✓ Started bulk refund job         │
│                        (success, batch of 50)            │
│                                                           │
│ [View full timeline →]                                   │
└──────────────────────────────────────────────────────────┘

[TAB 2: DEPENDENCY GRAPH]
════════════════════════════════════════════════════════
┌──────────────────────────────────────────────────────────┐
│ WHAT THIS AGENT TOUCHES                                  │
│                                                           │
│  [Finance Agent (center)]                                │
│        ↓↓↓ (calls)                                       │
│    ┌───────────┐                                         │
│    │ GPT-4     │                                         │
│    │ Turbo     │                                         │
│    └─────┬─────┘                                         │
│          ↓                                               │
│  ┌──────────────────┐                                    │
│  │ Tools & APIs     │                                    │
│  ├──────────────────┤                                    │
│  │ • CRM API        │                                    │
│  │ • Stripe API     │                                    │
│  │ • Slack Hook     │                                    │
│  │ • Email Service  │                                    │
│  └─────┬────────────┘                                    │
│        ↓                                                 │
│  ┌──────────────────┐                                    │
│  │ Data Sources     │                                    │
│  ├──────────────────┤                                    │
│  │ • Payroll DB     │                                    │
│  │ • Customer DB    │                                    │
│  │ • Transaction DB │                                    │
│  └──────────────────┘                                    │
│                                                           │
│ [Filter by type ▼]  [Zoom in/out]  [Download image]     │
└──────────────────────────────────────────────────────────┘

[Text summary below graph]
This agent:
- Calls GPT-4 Turbo for reasoning
- Uses 4 external APIs to execute decisions
- Reads from 3 databases
- Writes to Slack for notifications
- Depends on no other agents (standalone)
- Integrates with 5 external services total

[TAB 3: METRICS]
════════════════════════════════════════════════════════

[Time range selector - top]
[Last 24 hours ▼]  [Last 7 days]  [Last 30 days]  [Custom range]

[4 metrics cards - row 1]
┌──────────────────┐  ┌──────────────────┐  ┌──────────────────┐  ┌──────────────────┐
│ Calls            │  │ Errors           │  │ Errors Rate      │  │ Avg Latency      │
│ 12,500           │  │ 3                │  │ 0.02%            │  │ 245ms            │
│ [Line chart]     │  │ [Line chart]     │  │ [Line chart]     │  │ [Line chart]     │
└──────────────────┘  └──────────────────┘  └──────────────────┘  └──────────────────┘

[Row 2: Cost breakdown]
┌────────────────────────────────────────────────────────────┐
│ COST BREAKDOWN (Last 30 days)                              │
│                                                             │
│ Total: $4,500                                              │
│                                                             │
│ Input tokens:  $2,700 (60%)  [Bar: 60%]                   │
│ Output tokens: $1,400 (31%)  [Bar: 31%]                   │
│ Tool calls:    $300 (7%)     [Bar: 7%]                    │
│                                                             │
│ Breakdown by day:                                          │
│ [Bar chart: each day's cost stacked by category]           │
│                                                             │
│ Optimization: This agent could save $600/mo by using       │
│ GPT-3.5 for routine calls. [View recommendation]           │
└────────────────────────────────────────────────────────────┘

[Row 3: Performance distribution]
┌──────────────────┐  ┌──────────────────┐
│ Latency          │  │ Cost per call    │
│ [Histogram]      │  │ [Histogram]      │
│ Most calls: 200- │  │ Most calls: $0.  │
│ 300ms            │  │ 02-0.08          │
└──────────────────┘  └──────────────────┘

[Row 4: Error analysis]
┌────────────────────────────────────────────────────────────┐
│ ERROR ANALYSIS                                             │
│ 3 errors in last 24h:                                      │
│                                                             │
│ [2024-07-27 08:45:12] timeout: CRM API unresponsive       │
│ [2024-07-27 03:15:20] invalid_request_error: bad schema   │
│ [2024-07-26 19:22:44] rate_limit_error: quota exhausted   │
│                                                             │
│ Trend: Error rate is stable (avg 0.05% over 30d)          │
└────────────────────────────────────────────────────────────┘

[TAB 4: SECURITY & POLICIES]
════════════════════════════════════════════════════════
┌────────────────────────────────────────────────────────────┐
│ SECURITY POLICY: finance-scope                             │
│                                                             │
│ Status: ✓ Active                                           │
│ Last updated: 2024-07-20 by admin@company.com             │
│                                                             │
│ ALLOWED DATA SOURCES                                       │
│ ☑️ Payroll Database      (read, write)                    │
│ ☑️ Customer Database     (read only)                       │
│ ☑️ Transaction Database  (read, write)                    │
│ ☐ HR Database           (blocked)                         │
│ ☐ Personal Data Store   (blocked)                         │
│                                                             │
│ ALLOWED TOOLS & APIS                                       │
│ ☑️ CRM API              (allowed)                         │
│ ☑️ Stripe API           (allowed)                         │
│ ☑️ Slack Hook           (allowed)                         │
│ ☐ SSH Access            (blocked)                         │
│                                                             │
│ ALLOWED MODELS                                             │
│ ☑️ GPT-4                (allowed)                         │
│ ☑️ GPT-3.5              (allowed)                         │
│ ☐ Llama (uncensored)    (blocked)                         │
│                                                             │
│ VIOLATIONS (last 30 days)                                  │
│ 0 violations ✓                                             │
│                                                             │
│ [Edit policy] [View audit trail] [Compare to template]    │
└────────────────────────────────────────────────────────────┘

[TAB 5: AUDIT LOG]
════════════════════════════════════════════════════════

[Date range + export controls]
Show logs from: [Start date ▼] to [End date ▼]
[Apply]  [Export as CSV]  [Export as PDF]

[Table: immutable audit trail]
┌──────────────────────────────────────────────────────────────────┐
│ Timestamp       │ Event Type    │ Details        │ User       │ │
├──────────────────────────────────────────────────────────────────┤
│ 2024-07-27      │ Agent call    │ 12500 tokens   │ [system]   │ │
│ 14:30:18        │               │ success        │            │ │
├──────────────────────────────────────────────────────────────────┤
│ 2024-07-24      │ Policy update │ Added         │ admin@co   │ │
│ 10:15:42        │               │ allowed model  │ mpany.com  │ │
├──────────────────────────────────────────────────────────────────┤
│ 2024-07-20      │ Config change │ Model changed: │ ahmed@co   │ │
│ 16:08:20        │               │ 3.5 → 4 Turbo  │ mpany.com  │ │
├──────────────────────────────────────────────────────────────────┤
│ 2024-06-15      │ Agent created │ Initial setup  │ ahmed@co   │ │
│ 09:30:00        │               │                │ mpany.com  │ │
└──────────────────────────────────────────────────────────────────┘

[Pagination]

[TAB 6: SETTINGS]
════════════════════════════════════════════════════════
┌────────────────────────────────────────────────────────────┐
│ AGENT SETTINGS                                             │
│                                                             │
│ Basic Info                                                 │
│ ────────────────────────────────────────────────────────   │
│ Name:        Finance Agent                  [Edit]         │
│ Description: Handles refunds and chargebacks               │
│ Owner:       ahmed@company.com              [Change]       │
│ Team:        Finance                        [Change]       │
│                                                             │
│ Configuration                                              │
│ ────────────────────────────────────────────────────────   │
│ Framework:   LangGraph                      [View docs]    │
│ Model:       GPT-4 Turbo                    [Change]       │
│ Policy:      finance-scope                  [Edit policy]  │
│ Auto-scaling: Disabled                      [Enable]       │
│                                                             │
│ Notifications                                              │
│ ────────────────────────────────────────────────────────   │
│ ☑️ Alert on errors    [Slack]  [Email]                   │
│ ☑️ Daily digest       [Email]                             │
│ ☐ Cost threshold alert (disabled)                         │
│                                                             │
│ Danger Zone                                                │
│ ────────────────────────────────────────────────────────   │
│ [Pause agent]  [Archive]  [Delete]                         │
│                                                             │
│ [Save changes]  [Cancel]                                   │
└────────────────────────────────────────────────────────────┘
```

---

### Page 5: Dependency Graph (Global)

**Purpose:** Visualize all agents, models, tools, and data sources; understand the entire system at a glance

**URL:** `/graph`

**Structure:**

```
[HEADER]
════════════════════════════════════════════════════════
Dependency Graph                       [Search] [Workspace] [Notifications] [Profile]
════════════════════════════════════════════════════════

[CONTROLS - top left overlay]
┌──────────────────────┐
│ Zoom: [- + fit]      │
│ Layout: [Force ▼]    │
│ Filter by:           │
│ ☐ Agents             │
│ ☐ Models             │
│ ☐ Tools/APIs         │
│ ☐ Data sources       │
│ Search: [________]   │
│ Legend:              │
│ 🟢 Agent             │
│ 🔷 Model             │
│ ⬜ Tool/API          │
│ 🔶 Data source       │
│ — healthy (green)    │
│ — warning (orange)   │
│ — error (red)        │
└──────────────────────┘

[CANVAS - interactive SVG / Canvas]
(Force-directed graph with ~200-500 nodes)

Agents cluster together, models branch off, tools/data fan out.
Node size = importance/usage frequency.
Edge thickness = relationship strength (# of calls).
Color = health status.

Example structure:
              [GPT-4 Turbo]
              /     |      \
        Finance   HR       Refund
        Agent    Agent     Agent
         / | \    | \       / \
       CRM DB   Slack     Stripe PDF
```

**Interactivity:**
- **Zoom & pan:** Mouse wheel to zoom; click+drag to pan
- **Hover over node:** Show tooltip (name, status, cost)
- **Click node:** Navigate to Agent detail page (if agent) or drill into that entity
- **Click edge:** Show relationship details (# calls, total cost)
- **Filter checkbox:** Hide/show categories (e.g., hide Data sources to focus on agents)
- **Search:** Highlight matching nodes, auto-pan to first result
- **Right-click:** Open context menu (view details, edit policy, etc.)
- **Legend:** Click to toggle visibility of that node type

**Mobile:** Graph less useful; link to list view alternative

---

### Page 6: Cost Analytics

**Purpose:** Financial deep-dive; where is money going, trends, optimization

**URL:** `/analytics/costs`

**Structure:**

```
[HEADER]
════════════════════════════════════════════════════════
Cost Analytics                         [Search] [Workspace] [Notifications] [Profile]
════════════════════════════════════════════════════════

[TIME RANGE - sticky top]
[Last 7 days]  [Last 30 days]  [Last 3 months]  [Custom ▼]
[Compare to previous period ☑️]

[KPI CARDS - row 1]
┌──────────────┐  ┌──────────────┐  ┌──────────────┐  ┌──────────────┐
│ Total Cost   │  │ Avg/day      │  │ Peak day     │  │ % change     │
│ $12,847      │  │ $1,835       │  │ $2,145 (Tue) │  │ ↑ 8% vs prev │
└──────────────┘  └──────────────┘  └──────────────┘  └──────────────┘

[TAB 1: Overview]
════════════════════════════════════════════════════════

[Row 1: Cost trend (time series)]
┌────────────────────────────────────────────────────────────┐
│ Cost Trend                                                 │
│ [Line/area chart: date → cost, colored by model]          │
│                                                             │
│ Annotations:                                               │
│ Jul 20: Prompt update (dip)                                │
│ Jul 25: Traffic spike (peak)                               │
└────────────────────────────────────────────────────────────┘

[Row 2: Cost by agent (horizontal bar chart)]
┌────────────────────────────────────────────────────────────┐
│ Top Cost Drivers (Agents)                                  │
│                                                             │
│ Finance Agent          ████████████████ $4,500 (35%)       │
│ Vision Agent           ████████████ $3,200 (25%)           │
│ Refund Agent           ████████ $2,100 (16%)               │
│ Customer Support       ████ $1,500 (12%)                   │
│ Knowledge Retrieval    ██ $800 (6%)                        │
│ Other                  █ $147 (1%)                         │
│                                                             │
│ Total: $12,847                                             │
│ [View per-call breakdown →]                                │
└────────────────────────────────────────────────────────────┘

[Row 3: Cost by model (pie chart)]
┌────────────────────────────────────────────────────────────┐
│ Spend by Model                                             │
│                    GPT-4: 45% ($5,770)                     │
│               Claude 3.5: 35% ($4,495)                     │
│                 GPT-3.5: 15% ($1,927)                      │
│                   Other: 5% ($655)                         │
│                                                             │
│ [Interactive: hover to see model breakdown]                │
└────────────────────────────────────────────────────────────┘

[Row 4: Cost by team (stacked bar)]
┌────────────────────────────────────────────────────────────┐
│ Cost by Department                                         │
│                                                             │
│ Finance    [████████] $5,600 (44%)                        │
│ Operations [███████] $3,200 (25%)                          │
│ Support    [████] $2,300 (18%)                             │
│ HR         [██] $1,100 (9%)                                │
│ Other      [█] $647 (4%)                                   │
└────────────────────────────────────────────────────────────┘

[TAB 2: Per-Agent Breakdown]
════════════════════════════════════════════════════════

[Table: sortable by cost, calls, efficiency]
┌────────────────────────────────────────────────────────────┐
│ Agent               │ Total   │ Calls  │ Cost/Call │ Change │
├────────────────────────────────────────────────────────────┤
│ Finance Agent       │ $4,500  │ 12500  │ $0.36     │ ↑8%    │
│ Vision Agent        │ $3,200  │ 2500   │ $1.28     │ ↓2%    │
│ Refund Agent        │ $2,100  │ 8000   │ $0.26     │ ↑12%   │
│ Customer Support    │ $1,500  │ 5000   │ $0.30     │ ↔0%    │
│ Knowledge Retrieval │ $800    │ 3000   │ $0.27     │ ↓5%    │
└────────────────────────────────────────────────────────────┘

[Row below table: optimization tips]
┌────────────────────────────────────────────────────────────┐
│ OPTIMIZATION OPPORTUNITIES                                 │
│                                                             │
│ 1. Finance Agent could save $600/mo                        │
│    80% of calls use GPT-4; 95% could use GPT-3.5 instead  │
│    [Review recommendation] [Implement]                     │
│                                                             │
│ 2. Vision Agent has high per-call cost                     │
│    Consider batch processing to reduce API calls.          │
│    Estimated savings: $400/mo                              │
│    [Learn more] [Implement]                                │
│                                                             │
│ 3. Refund Agent traffic spike on Jul 25                    │
│    Investigate root cause to prevent future spikes.        │
│    [View timeline]                                         │
└────────────────────────────────────────────────────────────┘

[TAB 3: Model Benchmarking]
════════════════════════════════════════════════════════

[Table: comparing cost, speed, quality across models]
┌────────────────────────────────────────────────────────────┐
│ Model          │ Cost/1k tokens │ Latency │ Quality │ Agents │
├────────────────────────────────────────────────────────────┤
│ GPT-4 Turbo    │ $0.03 / $0.06   │ 1.2s    │ 9.5/10  │ 4      │
│ Claude 3.5     │ $0.03 / $0.15   │ 0.8s    │ 9.2/10  │ 3      │
│ GPT-3.5        │ $0.0005 / $0.15 │ 0.6s    │ 8.0/10  │ 2      │
│ Llama 2        │ $0.0002 / $0.0006│ 1.5s   │ 7.0/10  │ 0      │
└────────────────────────────────────────────────────────────┘

[TAB 4: Forecasting]
════════════════════════════════════════════════════════

[Projection chart: last 30d trend → next 30d forecast]
Current trajectory: $12,847 this month
Projected (no changes): $13,500 next month (+5%)
Projected (with optimizations): $11,200 next month (-13%)

[Scenario planner]
"If Finance Agent switches to GPT-3.5 for 80% of calls..."
→ Saves $600/mo
"If Vision Agent batches requests..."
→ Saves $400/mo
"If Customer Support switches to claude-instant..."
→ Saves $300/mo

Total potential savings: $1,300/mo (10% reduction)
```

---

### Page 7: Security & Policies

**Purpose:** Define, manage, and monitor data-access policies; security governance

**URL:** `/security/policies`

**Structure:**

```
[HEADER]
════════════════════════════════════════════════════════
Security & Policies                    [Search] [Workspace] [Notifications] [Profile]
════════════════════════════════════════════════════════

[TAB 1: Policy Manager]
════════════════════════════════════════════════════════

[New Policy button - top right]
[+ Create Policy]

[List of policies]
┌────────────────────────────────────────────────────────────┐
│ POLICIES                                                   │
│                                                             │
│ [finance-scope] (active)                                   │
│ Applied to: Finance Agent, Refund Agent (2 agents)        │
│ Scope: CRM, Payroll DB, Transaction DB                    │
│ Created: 2024-06-15 | Last updated: 2024-07-20           │
│ [View] [Edit] [Duplicate] [Delete]                        │
├────────────────────────────────────────────────────────────┤
│ [support-scope] (active)                                   │
│ Applied to: Customer Support Agent, Email Draft (2 agents) │
│ Scope: Customer DB, Email API, Slack                      │
│ Created: 2024-07-01 | Last updated: 2024-07-15           │
│ [View] [Edit] [Duplicate] [Delete]                        │
├────────────────────────────────────────────────────────────┤
│ [vision-strict] (active)                                   │
│ Applied to: Vision Agent (1 agent)                        │
│ Scope: Image data only, no text/database access           │
│ Created: 2024-06-20 | Last updated: 2024-06-25           │
│ [View] [Edit] [Duplicate] [Delete]                        │
└────────────────────────────────────────────────────────────┘

[Policy editor modal - on [Edit] or [Create]]
┌────────────────────────────────────────────────────────────┐
│ CREATE / EDIT POLICY                                       │
│                                                             │
│ Policy Name: [finance-scope_____________]                 │
│ Description: [Financial operations agent access___________]│
│                                                             │
│ ALLOWED DATA SOURCES                                       │
│ [+ Add data source]                                        │
│ ☑️ Payroll Database        [read, write ▼]                │
│ ☑️ Customer Database       [read only ▼]                  │
│ ☑️ Transaction Database    [read, write ▼]                │
│ ☐ HR Database             [blocked ▼]                     │
│ ☐ Personal Data Store     [blocked ▼]                     │
│                                                             │
│ ALLOWED TOOLS & APIS                                       │
│ [+ Add tool]                                               │
│ ☑️ CRM API                 [read, write ▼]                │
│ ☑️ Stripe API              [read, write ▼]                │
│ ☑️ Slack Hook              [write only ▼]                 │
│ ☐ SSH Access               [blocked ▼]                    │
│                                                             │
│ ALLOWED MODELS                                             │
│ [+ Add model]                                              │
│ ☑️ GPT-4                                                  │
│ ☑️ GPT-3.5                                                │
│ ☐ Llama (any)                                             │
│                                                             │
│ AGENTS USING THIS POLICY                                   │
│ Finance Agent  ☑️                                          │
│ Refund Agent   ☑️                                          │
│ Vision Agent   ☐                                          │
│                                                             │
│ [Save policy]  [Cancel]  [Preview impact]                │
└────────────────────────────────────────────────────────────┘

[TAB 2: Access Control Matrix]
════════════════════════════════════════════════════════

[Matrix: agents (rows) × data sources (columns)]
┌──────────────────────────────────────────────────────────────┐
│ AGENT vs DATA SOURCE ACCESS                                │
│                                                               │
│              │ Payroll │ Customer │ Trans- │ HR │ Personal   │
│              │ DB      │ DB       │ action │ DB │ Data Store │
├──────────────────────────────────────────────────────────────┤
│ Finance      │ ✓ RW   │ ✓ R     │ ✓ RW  │ ✗  │ ✗          │
│ Refund       │ ✗      │ ✓ R     │ ✓ RW  │ ✗  │ ✗          │
│ Support      │ ✗      │ ✓ RW    │ ✗     │ ✗  │ ✗          │
│ Vision       │ ✗      │ ✗       │ ✗     │ ✗  │ ✗          │
│ HR Assistant │ ✗      │ ✗       │ ✗     │ ✓  │ ✓          │
└──────────────────────────────────────────────────────────────┘

Legend: ✓ = allowed (R = read, W = write), ✗ = blocked

[TAB 3: Violation Alerts]
════════════════════════════════════════════════════════

[Active violations]
┌────────────────────────────────────────────────────────────┐
│ POLICY VIOLATIONS                                          │
│                                                             │
│ 🔴 CRITICAL: finance-agent accessed HR database           │
│    Time: 2024-07-27 14:31:42                               │
│    Action: Blocked by policy enforcement                  │
│    Policy: finance-scope (allowed: Payroll, CRM only)     │
│    Attempted access: HR database (read)                    │
│    User/trigger: Unknown (automatic agent call)           │
│    [View full trace] [Resolve] [Review policy]            │
├────────────────────────────────────────────────────────────┤
│ ⚠️ WARNING: customer-support-agent wrote to Payroll DB    │
│    Time: 2024-07-26 22:15:11                               │
│    Action: Blocked by policy enforcement                  │
│    Policy: support-scope (allowed: Customer DB, Email)    │
│    Attempted action: Write to Payroll DB                  │
│    Likely cause: Misconfigured tool endpoint              │
│    [View full trace] [Resolve] [Adjust policy]            │
│                                                             │
│ Resolved (last 7 days): 0                                  │
│ Blocked & suppressed: 2 incidents                          │
└────────────────────────────────────────────────────────────┘

[TAB 4: Audit Log & Export]
════════════════════════════════════════════════════════

[Time range + filters]
[Start date ▼] to [End date ▼]
Filter by: [Agent ▼] [Action ▼] [Status ▼]
[Apply] [Clear]

[Audit table]
┌────────────────────────────────────────────────────────────┐
│ Timestamp       │ Agent           │ Action │ Resource │ Status │
├────────────────────────────────────────────────────────────┤
│ 2024-07-27      │ finance-agent   │ READ   │ CRM API  │ ✓ OK   │
│ 14:31:42        │                 │        │          │        │
├────────────────────────────────────────────────────────────┤
│ 2024-07-27      │ finance-agent   │ READ   │ HR DB    │ 🔴 DEN  │
│ 14:31:42        │                 │        │          │        │
├────────────────────────────────────────────────────────────┤
│ 2024-07-26      │ support-agent   │ WRITE  │ Payroll  │ 🔴 DEN  │
│ 22:15:11        │                 │        │ DB       │        │
└────────────────────────────────────────────────────────────┘

[Export options - bottom right]
[Export as CSV] [Export as PDF] [Export to Splunk/SIEM]
```

---

### Page 8: Alerts & Monitoring

**Purpose:** Real-time alerts, notifications, and alert configuration

**URL:** `/alerts`

**Structure:**

```
[HEADER]
════════════════════════════════════════════════════════
Alerts & Monitoring                    [Search] [Workspace] [Notifications] [Profile]
════════════════════════════════════════════════════════

[TAB 1: Active Alerts]
════════════════════════════════════════════════════════

[Filter/sort controls - top]
[Severity: All ▼] [Type: All ▼] [Acknowledged: No ▼]
[Sort by: Time (newest) ▼]

[Alert feed]
┌────────────────────────────────────────────────────────────┐
│ 🔴 CRITICAL                                                │
│ finance-agent accessed HR database (policy violation)      │
│                                                             │
│ 2024-07-27 14:31:42  |  Policy: finance-scope              │
│ Resource: HR database  |  Action: Blocked                  │
│                                                             │
│ "We blocked finance-agent from reading HR data at 14:31.   │
│ It's not in the allowed scope. Check the agent's config."  │
│                                                             │
│ [View agent] [View policy] [Acknowledge] [Resolve] [Snooze 1h]
├────────────────────────────────────────────────────────────┤
│ ⚠️ WARNING                                                  │
│ vision-agent error rate spiked to 15% (threshold: 5%)      │
│                                                             │
│ 2024-07-27 14:15:00  |  Agent: vision-agent                │
│ Last 1h: 10 calls, 2 failed  |  Trend: Getting worse       │
│                                                             │
│ "vision-agent's error rate jumped to 15%. Normally <2%.    │
│ Last 2 calls failed due to model overload. Consider        │
│ implementing exponential backoff or rate limiting."        │
│                                                             │
│ [View agent] [View metrics] [View logs] [Acknowledge]      │
├────────────────────────────────────────────────────────────┤
│ 📊 INFO                                                     │
│ Cost optimization: refund-agent could save $600/mo        │
│                                                             │
│ 2024-07-27 12:00:00  |  Agent: refund-agent                │
│ Current model: GPT-4  |  Recommended: GPT-3.5              │
│                                                             │
│ "This agent uses GPT-4 for all calls, but 80% are routine  │
│ refund processing. GPT-3.5 would handle those just fine    │
│ and save $600/mo. Test on 5% of traffic first."            │
│                                                             │
│ [View recommendation] [Implement] [Dismiss]                │
└────────────────────────────────────────────────────────────┘

[TAB 2: Alert Configuration]
════════════════════════════════════════════════════════

[List of alert rules]
┌────────────────────────────────────────────────────────────┐
│ ALERT RULES                                                │
│                                                             │
│ [Rule: Error rate spike]  (Enabled)                       │
│ Trigger: Agent error rate > 5% for 5 minutes              │
│ Severity: ⚠️ Warning                                       │
│ Notify: Slack #ai-ops, email ops@company.com              │
│ Agents: All                                                │
│ [Edit] [Disable] [Duplicate] [Delete]                     │
├────────────────────────────────────────────────────────────┤
│ [Rule: Policy violation]  (Enabled)                        │
│ Trigger: Agent accesses data outside policy scope          │
│ Severity: 🔴 Critical                                      │
│ Notify: Slack #security, email security@company.com       │
│ Agents: All                                                │
│ [Edit] [Disable] [Duplicate] [Delete]                     │
├────────────────────────────────────────────────────────────┤
│ [Rule: High latency]  (Enabled)                            │
│ Trigger: Agent p95 latency > 2 seconds for 10 min          │
│ Severity: ⚠️ Warning                                       │
│ Notify: Slack #platform, PagerDuty                        │
│ Agents: Finance Agent, Refund Agent                       │
│ [Edit] [Disable] [Duplicate] [Delete]                     │
├────────────────────────────────────────────────────────────┤
│ [Rule: Cost threshold]  (Disabled)                         │
│ Trigger: Agent cost > $5,000/month                         │
│ Severity: 📊 Info                                          │
│ Notify: Slack #finance                                    │
│ Agents: All                                                │
│ [Edit] [Enable] [Duplicate] [Delete]                      │
└────────────────────────────────────────────────────────────┘

[Create new alert rule button - top right]
[+ Create Alert Rule]

[Alert rule editor modal - on [Create] or [Edit]]
┌────────────────────────────────────────────────────────────┐
│ CREATE / EDIT ALERT RULE                                   │
│                                                             │
│ Rule name: [Error rate spike________________]             │
│ Description: [Optional description...]                    │
│                                                             │
│ TRIGGER                                                    │
│ Alert when: [Error rate ▼] [> ▼] [5 %]                  │
│            [for at least ▼] [5 minutes]                   │
│                                                             │
│ Applies to: [All agents ▼]                                │
│            or [Specific agents...] [select]               │
│                                                             │
│ SEVERITY                                                   │
│ [🔴 Critical] [⚠️ Warning] [📊 Info]                      │
│                                                             │
│ NOTIFICATIONS                                              │
│ [☑️ Slack] channel: [#ai-ops ▼]                          │
│ [☑️ Email] to: [ops@company.com___________]              │
│ [☐ PagerDuty] service: [_________________]               │
│ [☐ Webhook] URL: [_____________________]                 │
│                                                             │
│ ADDITIONAL OPTIONS                                         │
│ [☑️] Suppress duplicate alerts for 10 minutes             │
│ [☑️] Auto-resolve after 1 hour of normal behavior        │
│                                                             │
│ [Save rule] [Cancel] [Test rule]                         │
└────────────────────────────────────────────────────────────┘

[TAB 3: Notification Integrations]
════════════════════════════════════════════════════════

[List of connected integrations]
┌────────────────────────────────────────────────────────────┐
│ NOTIFICATION CHANNELS                                      │
│                                                             │
│ [✓ Slack]  Connected (workspace: our-company.slack.com)   │
│ Channels available: #ai-ops, #security, #finance, etc.    │
│ [Edit] [Disconnect] [Test]                                │
├────────────────────────────────────────────────────────────┤
│ [✓ Email]  Configured                                     │
│ Default recipient: ops@company.com                         │
│ [Edit] [Test]                                             │
├────────────────────────────────────────────────────────────┤
│ [✓ PagerDuty]  Connected                                  │
│ Integration key configured for critical alerts            │
│ [Edit] [Test]                                             │
├────────────────────────────────────────────────────────────┤
│ [ ] Webhook  Not configured                               │
│ [Add webhook]                                             │
└────────────────────────────────────────────────────────────┘

[+ Add Integration]
```

---

### Page 9: Settings & Admin

**Purpose:** Workspace settings, team management, API keys, platform configuration

**URL:** `/settings`

**Structure:**

```
[LEFT SIDEBAR - navigation within settings]
────────────────────────────────
General
Team & Members
API Keys & SDK
Integrations
Billing & Usage
Preferences

[MAIN CONTENT - varies by sidebar selection]

[TAB: General]
════════════════════════════════════════════════════════
┌────────────────────────────────────────────────────────────┐
│ WORKSPACE SETTINGS                                         │
│                                                             │
│ Workspace name: [Our Company AI Ops________________]       │
│ Workspace URL: https://our-company.agent-genome.app       │
│ Email domain: our-company.com                              │
│ Data residency: [US (default) ▼]                          │
│ Time zone: [UTC ▼]                                         │
│                                                             │
│ [Save changes]                                             │
└────────────────────────────────────────────────────────────┘

[TAB: Team & Members]
════════════════════════════════════════════════════════
┌────────────────────────────────────────────────────────────┐
│ TEAM MEMBERS (12 total)                                    │
│                                                             │
│ [+ Invite member]  [Manage roles]                         │
│                                                             │
│ Name              │ Email            │ Role        │ Actions │
├────────────────────────────────────────────────────────────┤
│ Ahmed Khan        │ ahmed@comp.com   │ Admin       │ [Edit]  │
│ Sarah Chen        │ sarah@comp.com   │ Engineer    │ [Edit]  │
│ Mike Torres       │ mike@comp.com    │ Engineer    │ [Edit]  │
│ Lisa Park         │ lisa@comp.com    │ Finance     │ [Edit]  │
│ [+ 8 others]                                               │
│                                                             │
│ ROLES                                                      │
│ • Admin: Full access, can manage users                     │
│ • Engineer: Can view, create, edit agents & policies      │
│ • Finance: Read-only cost & analytics                     │
│ • Viewer: Read-only, all pages                            │
│                                                             │
│ [Manage custom roles]                                      │
└────────────────────────────────────────────────────────────┘

[TAB: API Keys & SDK]
════════════════════════════════════════════════════════
┌────────────────────────────────────────────────────────────┐
│ SDK INSTALLATION                                           │
│                                                             │
│ Python (pip):                                              │
│ $ pip install agent-genome-sdk                            │
│                                                             │
│ Quick start:                                               │
│ from agent_genome import track                            │
│                                                             │
│ @track(agent="my-agent", policy="my-policy")             │
│ def my_agent_function(...):                               │
│     ...                                                    │
│                                                             │
│ [Copy] [View full docs] [View examples]                   │
│                                                             │
│ API KEYS                                                   │
│                                                             │
│ [+ Generate new key]                                       │
│                                                             │
│ Key                            │ Created     │ Actions     │
│ ├─────────────────────────────────────────────────────────┤
│ │ ag-xyz-1234... (read/write)  │ 2024-07-01  │ [Rotate]    │
│ │ ag-abc-5678... (read-only)   │ 2024-06-15  │ [Rotate]    │
│ │ ag-def-9000... (revoked)     │ 2024-05-20  │ [Delete]    │
│                                                             │
│ [Manage API key permissions]                              │
└────────────────────────────────────────────────────────────┘

[TAB: Integrations]
════════════════════════════════════════════════════════
┌────────────────────────────────────────────────────────────┐
│ THIRD-PARTY INTEGRATIONS                                   │
│                                                             │
│ [GitHub]  Connected                                        │
│ Auto-comment on pull requests with agent metrics.          │
│ [Configure] [Disconnect]                                   │
├────────────────────────────────────────────────────────────┤
│ [Datadog]  Not connected                                   │
│ Ship logs and metrics to Datadog.                          │
│ [Install]                                                  │
├────────────────────────────────────────────────────────────┤
│ [Splunk]  Not connected                                    │
│ Stream audit logs to Splunk for compliance.               │
│ [Install]                                                  │
├────────────────────────────────────────────────────────────┤
│ [Jira]  Not connected                                      │
│ Auto-create tickets for critical alerts.                   │
│ [Install]                                                  │
└────────────────────────────────────────────────────────────┘

[TAB: Billing & Usage]
════════════════════════════════════════════════════════
┌────────────────────────────────────────────────────────────┐
│ USAGE THIS MONTH                                           │
│                                                             │
│ Agents registered: 247 / 500 (included)                    │
│ Events logged: 1.2M / 10M (included)                       │
│ Storage: 45GB / 100GB (included)                           │
│                                                             │
│ PLAN: Professional                                         │
│ Billing cycle: Monthly (renews Aug 5)                     │
│ Next invoice: $299/month                                   │
│                                                             │
│ [Change plan] [View billing history] [Manage payment]     │
│                                                             │
│ Cost breakdown:                                            │
│ Base plan: $299                                            │
│ Overage (agents): $0                                       │
│ Overage (events): $0                                       │
│ Total: $299                                                │
│                                                             │
│ [View detailed usage report]                              │
└────────────────────────────────────────────────────────────┘

[TAB: Preferences]
════════════════════════════════════════════════════════
┌────────────────────────────────────────────────────────────┐
│ PERSONAL PREFERENCES                                       │
│                                                             │
│ Theme:                                                     │
│ [● Dark mode] [○ Light mode]                              │
│                                                             │
│ Sidebar:                                                   │
│ [✓] Collapse sidebar by default                           │
│                                                             │
│ Notifications:                                             │
│ [✓] Desktop notifications                                  │
│ [✓] Sound on critical alerts                              │
│ [✓] Digest email (daily summary)                          │
│                                                             │
│ Data display:                                              │
│ Date format: [YYYY-MM-DD ▼]                               │
│ Time format: [24-hour ▼]                                  │
│ Currency: [USD ▼]                                         │
│                                                             │
│ [Save preferences]                                         │
└────────────────────────────────────────────────────────────┘
```

---

## Part 4: Global Navigation & Components

### 4.1 Header (Fixed, top)

```
┌────────────────────────────────────────────────────────────────────┐
│ [Logo] Agent Genome                    [Search ▼]  [🔔] [👤 Profile] [⋮] │
└────────────────────────────────────────────────────────────────────┘
```

- **Logo/brand:** Click to return to Dashboard
- **Search:** Global search (agents, tools, data sources) with fuzzy matching
- **Bell icon (🔔):** Notification center (dropdown showing recent alerts)
- **Profile dropdown:** Account settings, sign out, documentation links

### 4.2 Sidebar (Left, collapsible)

```
┌──────────────────┐
│ 🏠 Dashboard     │
│ 📊 Agent Catalog │
│ 🔗 Dependency    │
│    Graph         │
│ 💰 Cost Analytics│
│ 🔒 Security      │
│ 🚨 Alerts        │
│ ⚙️  Settings      │
│                  │
│ [Collapse →]     │
└──────────────────┘
```

- **Icon-text navigation:** Each item has icon + label
- **Active state:** Highlighted with cyan accent and bold text
- **Collapse button:** Transition to icon-only view (64px width)
- **Hover state:** Slight background highlight

### 4.3 Search Modal (Global)

Triggered by search bar or `/` key:

```
┌────────────────────────────────────────────────────────────┐
│ 🔍 Search agents, tools, data sources...                  │
├────────────────────────────────────────────────────────────┤
│ RECENT                                                     │
│ Finance Agent                                              │
│ Cost Analytics                                             │
│                                                             │
│ AGENTS                                                     │
│ Finance Agent                                              │
│ Vision Agent                                               │
│ [Show 5 more...]                                           │
│                                                             │
│ TOOLS & APIS                                               │
│ CRM API                                                    │
│ Stripe API                                                 │
│                                                             │
│ DATA SOURCES                                               │
│ Customer Database                                          │
│ Payroll Database                                           │
│                                                             │
│ HELP & DOCS                                                │
│ Getting started                                            │
│ API reference                                              │
└────────────────────────────────────────────────────────────┘
```

### 4.4 Card Component (reusable)

```
┌─────────────────────────────────┐
│ Title                           │
│ Slate-800 bg, slate-700 border  │
├─────────────────────────────────┤
│ Content area                    │
│ Padding: 24px                   │
│                                 │
│ Subsection                      │
│ Smaller, muted text             │
├─────────────────────────────────┤
│ [Action button]  [Secondary]    │
└─────────────────────────────────┘
```

- **Use:** Dashboard KPI cards, policy cards, agent cards, etc.
- **Hover:** Lift shadow slightly, add cyan border highlight
- **Responsive:** Stack on mobile

### 4.5 Status Badges & Icons

```
Health status indicators:
🟢 Healthy    (emerald-500 bg)
🟡 Warning    (amber-500 bg)
🔴 Failed     (rose-500 bg)
? Unknown     (slate-600 bg)

Action icons:
→ View/Navigate
⚙️ Settings
🔒 Security/Policy
📊 Analytics
🔗 Dependency
🗑️ Delete/Remove
✓ Success/Approved
✗ Error/Denied
⏸️ Paused
🔄 Retry/Reload
```

### 4.6 Toast Notifications (bottom-right corner)

```
┌────────────────────────────────────┐
│ ✓ Policy updated successfully     │
│ Finance Agent now restricted.      │
│        [Dismiss]  [Undo]           │
└────────────────────────────────────┘

┌────────────────────────────────────┐
│ 🔴 Error saving agent settings    │
│ Check your network connection.     │
│        [Retry]  [Dismiss]          │
└────────────────────────────────────┘
```

---

## Part 5: Mobile & Responsive Design

### 5.1 Breakpoints

- **Desktop:** 1920px+ (full layout)
- **Laptop:** 1440px (standard, sidebar still visible)
- **Tablet:** 768px (sidebar collapses to icons, single-column content)
- **Mobile:** 375px–667px (hamburger menu, stacked layout, simplified charts)

### 5.2 Mobile Navigation

On screens < 768px:
- Sidebar collapses to hamburger menu (top-left)
- All navigation moves to modal/drawer
- Search bar becomes icon (expands on tap)
- Charts become scrollable horizontal cards
- Tables become card-based view (one row = one card)

### 5.3 Touch Interactions

- **Tap targets:** Minimum 44px × 44px (accessibility standard)
- **Hover → Focus:** Desktop hovers become focus states on mobile
- **Swipe:** Swipe left/right between tabs (on tablet/mobile)
- **Long-press:** Context menu (e.g., right-click equivalent)

---

## Part 6: Motion & Micro-interactions

### 6.1 Page Transitions

- **Navigation between tabs:** Fade + slight slide (200ms, easing: ease-in-out)
- **Modal open/close:** Scale + fade (150ms)
- **Sidebar collapse/expand:** Smooth width transition (300ms)

### 6.2 Real-time Updates

- **Live metrics:** Subtle pulse animation when new data arrives
- **Alert notification:** Slide in from top (200ms), glow for 3s, then fade
- **Status change:** Brief color flash (green → amber → red)

### 6.3 Loading States

- **Skeleton loaders:** Animated placeholder cards while data loads (avoids layout shift)
- **Progress bars:** For long operations (e.g., export, report generation)
- **Spinner:** Minimal rotating icon (on light gray background) for quick operations

### 6.4 Hover & Focus

- **Buttons:** Slight scale (1.05x) + color shift
- **Links:** Underline on hover, focus ring on keyboard nav
- **Cards:** Shadow lift on hover, 2px cyan border on focus
- **Data cells:** Highlight background on hover (in tables)

**Principle:** Motion is subtle and functional, not decorative. Reduced motion respected (check `prefers-reduced-motion` media query).

---

## Part 7: Accessibility & Compliance

### 7.1 WCAG 2.1 AA Compliance

- **Color contrast:** All text meets 4.5:1 (normal) or 3:1 (large) ratio
- **Keyboard navigation:** Full keyboard support (tab order, skip links, focus visible)
- **Focus indicators:** 2px cyan ring around focused elements
- **Alt text:** All icons have title attributes or aria-labels
- **Form labels:** Explicit `<label>` for every input

### 7.2 Screen Reader Support

- **Semantic HTML:** Use `<button>`, `<nav>`, `<header>`, etc.
- **ARIA roles:** `role="status"` for alerts, `role="tablist"` for tabs
- **Live regions:** `aria-live="polite"` for real-time updates
- **Hidden text:** Use `.sr-only` for screen-reader-only content

### 7.3 Responsive & Mobile-First

- **Tested:** Desktop, tablet (iPad), mobile (iPhone 12+), landscape/portrait
- **Touch-friendly:** Buttons and inputs sized for fingertip (44px+)
- **No horizontal scroll:** Except intentional (e.g., wide data tables on mobile)

---

## Part 8: Design System Summary (Quick Reference)

| Element | Style | Usage |
|---|---|---|
| **Page background** | `#0f172a` (slate-900) | Page container |
| **Card background** | `#1e293b` (slate-800) | Panels, cards |
| **Text primary** | `#e2e8f0` (slate-200) | Body text, labels |
| **Text secondary** | `#cbd5e1` (slate-400) | Metadata, captions |
| **Accent (primary)** | `#06b6d4` (cyan-500) | Links, buttons, highlights |
| **Status success** | `#10b981` (emerald-500) | Healthy indicators |
| **Status warning** | `#f59e0b` (amber-500) | Warnings, degraded |
| **Status error** | `#f43f5e` (rose-500) | Errors, failures |
| **Button (primary)** | Cyan bg, white text, hover darker | Main CTA |
| **Button (secondary)** | Slate-700 bg, slate-200 text | Alternative actions |
| **Border** | `#334155` (slate-700) | Card borders, dividers |
| **Spacing unit** | 8px | All padding/margin |
| **Border radius** | 6px (cards), 8px (buttons) | Subtle curves |
| **Font (display)** | Inter, 32px bold | Page titles |
| **Font (body)** | Inter, 14px regular | Body text |
| **Font (mono)** | JetBrains Mono, 12px | IDs, code, data |

---

## Part 9: Build Roadmap

**Phase 1 (Weeks 1–4):** Core pages + components
- Login, Dashboard, Agent Catalog, Agent Detail (Overview tab only)
- Design system setup (Tailwind config, component library)
- Responsive mobile layout

**Phase 2 (Weeks 5–8):** Advanced pages
- Dependency Graph (interactive visualization)
- Cost Analytics
- Security & Policies

**Phase 3 (Weeks 9–12):** Polish & deployment
- Alerts & Monitoring
- Settings & Admin
- Micro-interactions, accessibility audit, performance optimization
- Deployment to staging/production

---

## Part 10: Files & Assets Needed

For developers implementing this design:

1. **Tailwind config:** Color palette tokens (already defined in Section 1.2)
2. **Component library:** Button, Card, Badge, Modal, Tabs, Table (Headless UI or Shadcn/ui recommended)
3. **Icons:** Lucide React for all icons
4. **Visualization library:** D3.js or Recharts for charts; React Flow for dependency graph
5. **Form library:** React Hook Form + Zod for validation
6. **State management:** TanStack Query (React Query) for server state; Zustand for client state
7. **Fonts:** Inter (body), JetBrains Mono (data); load from Google Fonts or self-hosted

---

**End of UI/UX PRD**

All pages, flows, components, and design decisions are documented above. Ready for handoff to frontend engineering and Antigravity.
