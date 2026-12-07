---
name: arch-refactor-analysis
description: System architecture analysis and refactoring feasibility evaluation skill. Use when the user asks to "analyze project architecture", "evaluate refactoring feasibility", "assess technical debt", "design refactoring plan", "analyze code structure", or wants to produce a PROJECT-ANALYSIS style report for any codebase. Produces structured markdown reports following the 11-section methodology (Goal, Structure, C4 Architecture, Solution Design, Tech Stack, Refactoring Assessment, Feasibility, Effort Estimation, Roadmap, Data Flow Appendix, Modern Architecture Verification with cloud-native/AI-native checklists and multi-dimensional feasibility assessment).
---

# System Architecture Analysis & Refactoring Feasibility Skill

## Overview

This skill provides a structured, repeatable methodology for analyzing software project architecture and producing comprehensive refactoring feasibility reports. It distills best practices from 7 real-world project analysis documents into a reusable framework.

## When to Use

- User asks to "analyze project architecture" or "analyze code structure"
- User wants to evaluate refactoring feasibility for a codebase
- User wants to assess technical debt and produce improvement recommendations
- User wants a structured PROJECT-ANALYSIS report for any project
- User mentions "架构分析", "重构评估", "技术债务", "重构方案"

## Methodology: 10-Section Analysis Framework

### Section 1: Project Goals (项目目标)

**Sub-sections:**
1. **One-sentence positioning** — What is this project in one sentence?
2. **Core use cases** — Table of scenarios with descriptions
3. **Design principles** — Mermaid mindmap of design principles
4. **Design philosophy** — 2-3 paragraphs explaining the core philosophy
5. **Core invariants** — Mermaid flowchart showing the key invariant(s) that must always hold

**How to produce:**
- Read README, docs, package.json/go.mod, main entry points
- Extract the project's stated purpose, then infer design philosophy from code structure
- Identify invariants from core data flows and state transitions

### Section 2: Project Structure (项目结构)

**Sub-sections:**
1. **Top-level directory structure** — Annotated tree with `# comments`
2. **Source code structure** — Detailed tree of src/ or main package
3. **Static assets / build structure** — Assets, configs, scripts
4. **Build & scripts structure** — Build tool config, package.json scripts

**How to produce:**
- Use Glob/Get-ChildItem to list directory tree (depth 2-3)
- Annotate each directory with its responsibility
- Read package.json/go.mod/Cargo.toml for dependencies
- Read build config files (webpack, vite, Makefile, Dockerfile)

### Section 3: Architecture Design — C4 Model (架构设计)

**Four levels:**
1. **Level 1 — System Context** — Mermaid graph showing the system and all external systems/users
2. **Level 2 — Container** — Mermaid graph showing internal containers (apps, DBs, services)
3. **Level 3 — Component** — Mermaid graph showing components within each container
4. **Level 4 — Code** — Only for key modules: class/interface level detail

**How to produce:**
- System Context: Identify all user types, external systems, and interaction protocols
- Container: List all deployable units (web app, API server, DB, cache, etc.)
- Component: Map internal packages/modules to responsibilities
- Include system boundary tables: External system | Interaction | Description

### Section 4: Solution Design (方案设计)

**Sub-sections (as relevant):**
1. **Architecture decisions** — Table of decision | solution | rationale
2. **Key design patterns** — Mermaid graphs showing patterns (multi-tenancy, auth, state management, etc.)
3. **Critical sequence diagrams** — Mermaid sequenceDiagram for key flows:
   - Authentication flow
   - Core business operation (deploy, create, edit, etc.)
   - Real-time communication (WebSocket/SSE)
4. **Data flow diagrams** — How data moves through the system

**How to produce:**
- Read route handlers, middleware, service layer to understand request flow
- Read model/schema definitions to understand data relationships
- Read config files for architectural decisions
- Trace 2-3 critical user journeys end-to-end

### Section 5: Tech Stack & Implementation (技术栈及实现)

**Sub-sections:**
1. **Technology matrix** — Table: Layer | Technology | Version | Purpose | Notes
2. **Key implementation details** — How specific features are implemented
3. **Dependency analysis** — Key third-party libraries and their roles
4. **Configuration management** — How config is loaded and managed

**How to produce:**
- Read package.json/go.mod/Cargo.toml dependencies
- Read import statements in key files
- Read config files (yaml, env, json)
- Check for version constraints and security advisories

### Section 6: Refactoring Readiness Assessment (重构准备评估)

**Sub-sections:**
1. **Code organization assessment** — Table: Dimension | Rating | Description
   - Module division (模块划分)
   - File sizes (文件大小)
   - Naming consistency (命名一致性)
   - Separation of concerns (关注点分离)
   - Dependency direction (依赖方向)
   - Type safety (类型安全)
2. **Technical debt inventory** — Table: # | Category | Issue | Impact | Priority
3. **Test coverage assessment** — What testing exists, what's missing
4. **Architecture improvement suggestions** — Mermaid showing current → target
5. **Refactoring priority table** — Priority | Item | Scope | Effort | Risk

**How to produce:**
- Scan for large files (>500 lines)
- Check for `as any`, `interface{}`, `TODO`, `FIXME`, `HACK` markers
- Check for test files and test framework config
- Evaluate separation of concerns from import graph
- Identify outdated dependencies
- Check for security issues (hardcoded secrets, CORS config, etc.)

### Section 7: Refactoring Feasibility Assessment (重构可行性评估)

**Sub-sections:**
1. **Tech stack mapping** — Mermaid flowchart: Current stack → Target stack
2. **Layer-by-layer feasibility analysis** — For each layer:
   - Table: Dimension | Assessment (✅/⚠️/❌) | Description
3. **Feasibility summary** — Mermaid showing risk level per layer
4. **Risk matrix** — Table: Risk | Probability | Impact | Mitigation

**How to produce:**
- Define target stack based on current technology landscape
- Map each current technology to its modern equivalent
- Evaluate migration complexity for each layer
- Identify the highest-risk migration point

### Section 8: Refactoring Effort Estimation (重构工作量估算)

**Sub-sections:**
1. **Code scale comparison** — Table: Module | Current LOC | Estimated target LOC | Notes
2. **Effort breakdown** — Mermaid Gantt chart by phase
3. **Effort summary** — Table: Phase | Work items | Person-days | Risk
4. **Risk matrix** — Table: Risk | Probability | Impact | Mitigation

**How to produce:**
- Count lines of code per module
- Estimate replacement code size
- Break work into phases (infrastructure, frontend, backend, integration, testing)
- Add contingency for high-risk items

### Section 9: Refactoring Roadmap (重构路线图)

**Sub-sections:**
1. **Recommended tech stack** — Mermaid showing frontend/backend/storage stack
2. **Phased implementation** — Mermaid flowchart: Phase 1 → Phase 2 → ... → Phase N
3. **Key decision points** — Numbered list of critical decisions

**How to produce:**
- Define 4-6 phases with clear boundaries
- Each phase should be 1-3 weeks of work
- Identify go/no-go decision points between phases
- Recommend the safest migration order (low-risk first)

### Section 10: Appendix — Key Data Flow Diagrams (附录：关键数据流图)

**Include 2-4 critical flows as Mermaid diagrams:**
1. **Application startup sequence** — flowchart TB
2. **Core user journey** — sequenceDiagram with all participants
3. **State management data flow** — graph TB
4. **Other critical flows** (auth, deployment, real-time, etc.)

**How to produce:**
- Trace the startup path from main entry to ready state
- Trace 1-2 core user operations end-to-end
- Trace state management if applicable

### Section 11: Modern Architecture Feasibility Verification (现代架构可行性验证)

**Purpose**: Verify whether the project can be reimplemented using current mainstream architecture and tech stacks, meeting cloud-native and AI-native standards.

**Sub-sections:**

#### 11.1 Modern Architecture Requirements (现代架构要求)

Define the target architecture standards against which the project is evaluated:

**Cloud-Native Checklist:**
- [ ] Container-first design (Docker/K8s deployable out of the box)
- [ ] 12-Factor App compliance (config via env, stateless processes, disposable)
- [ ] Health checks (liveness + readiness probes)
- [ ] Graceful shutdown (signal handling, connection draining)
- [ ] Observability built-in (OpenTelemetry traces + metrics + logs)
- [ ] GitOps deployment (declarative config, drift detection)
- [ ] Horizontal scalability (stateless services, external state)
- [ ] Configuration externalization (ConfigMap/Secret, no hardcoded config)
- [ ] CI/CD pipeline (automated build → test → scan → deploy)
- [ ] API-first design (OpenAPI/Protobuf schema as source of truth)

**AI-Native Checklist:**
- [ ] LLM integration capability (natural language → system operations)
- [ ] MCP server exposure (tools discoverable by AI agents)
- [ ] AI agent operability (CLI-friendly, scriptable, structured output)
- [ ] Vector search / semantic search capability
- [ ] Streaming responses (SSE/WebSocket for real-time AI output)
- [ ] Prompt-asset management (versioned, testable prompts)
- [ ] Human-in-the-loop approval workflows
- [ ] Audit trail for AI-initiated operations

**Architecture Quality Checklist:**
- [ ] Clean layering (domain → application → infrastructure, unidirectional)
- [ ] Module interface clarity (explicit contracts, no hidden dependencies)
- [ ] Lightweight runtime (minimal dependencies, fast startup < 5s)
- [ ] Mainstream tech stack (actively maintained, large community, 3+ year horizon)
- [ ] Type safety end-to-end (backend types → API schema → frontend types)
- [ ] Test-first capability (unit + integration + E2E, ≥ 70% coverage)
- [ ] API versioning strategy (backward compatible, deprecation policy)
- [ ] Security by design (OAuth2/OIDC, zero-trust, secret management)

#### 11.2 Mainstream Tech Stack Reference (2026)

**Backend:**
| Layer | Mainstream Choice | Lightweight Alternative |
|-------|------------------|----------------------|
| Language | Go 1.23+ / Rust 1.80+ / TypeScript (Node 22) | — |
| Web Framework | Gin / chi / Hono (Node) | stdlib net/http |
| API Protocol | gRPC + Connect/Buf / OpenAPI | REST + JSON |
| ORM/DB Layer | sqlc / Bun / Prisma | database/sql + squirrel |
| Database | PostgreSQL 16 (+ pgvector) | SQLite / DuckDB |
| Cache | Redis 7 / Valkey | in-memory + TTL |
| Message | NATS / Redis Streams | — |
| Auth | OAuth2/OIDC (Casdoor/Keycloak) | JWT (golang-jwt v5) |
| Observability | OpenTelemetry + Tempo + Prometheus | log + structured logging |
| Deployment | K8s + Helm / Docker Compose | Docker Compose |
| CI/CD | GitHub Actions / Tekton | Make + shell |

**Frontend:**
| Layer | Mainstream Choice | Lightweight Alternative |
|-------|------------------|----------------------|
| Framework | React 19 / Vue 3.5 / Svelte 5 | SolidJS |
| Meta-framework | Next.js 15 / Nuxt 4 / SvelteKit | Vite SPA |
| Language | TypeScript 5.x (strict) | — |
| Styling | Tailwind CSS v4 / CSS Modules | vanilla CSS |
| UI Components | shadcn/ui / Radix / Ant Design 5 | DaisyUI |
| State | Zustand / Jotai | useState + Context |
| Data Fetching | TanStack Query v5 / SWR | fetch + suspense |
| Build Tool | Vite 6 / Turbopack | — |
| Routing | React Router 7 / TanStack Router | Next.js file routing |
| Testing | Vitest + Playwright | — |
| AI SDK | Vercel AI SDK / ai | — |

#### 11.3 Gap Analysis (差距分析)

Produce a gap matrix comparing current state vs. target modern architecture:

| Dimension | Current State | Target State | Gap Level | Bridge Strategy |
|-----------|--------------|-------------|-----------|----------------|
| Container-first | ... | K8s/Docker ready | ✅/⚠️/❌ | ... |
| 12-Factor | ... | Compliant | ✅/⚠️/❌ | ... |
| Observability | ... | OTel native | ✅/⚠️/❌ | ... |
| API-first | ... | OpenAPI/gRPC | ✅/⚠️/❌ | ... |
| AI integration | ... | LLM + MCP | ✅/⚠️/❌ | ... |
| Type safety | ... | E2E types | ✅/⚠️/❌ | ... |
| Testing | ... | ≥ 70% coverage | ✅/⚠️/❌ | ... |
| Security | ... | OAuth2 + zero-trust | ✅/⚠️/❌ | ... |

#### 11.4 Target Architecture Proposal (目标架构提案)

Produce a Mermaid C4 diagram showing the proposed modern architecture, demonstrating:
- Cloud-native deployment topology
- AI-native integration points (LLM, MCP, vector search)
- Clean layered architecture
- Lightweight runtime footprint
- Mainstream tech stack selection

#### 11.5 Feasibility Verdict (可行性结论)

Provide a multi-dimensional feasibility verdict covering:

**1. 技术可行性 (Technical Feasibility)**
- Can the target tech stack implement all current functionality?
- Are there equivalent libraries/tools for every current dependency?
- Are there technical blockers that cannot be resolved?
- Rating: ✅/⚠️/❌ + confidence level (High/Medium/Low)

**2. 业务可行性 (Business Feasibility)**
- Does the refactoring serve clear business goals (faster delivery, cost reduction, new capabilities)?
- Is there business tolerance for migration downtime/risk?
- Are there regulatory/compliance requirements that constrain the migration?
- Will users experience downtime or feature gaps during migration?
- Rating: ✅/⚠️/❌ + confidence level

**3. 迁移影响最小化 (Migration Impact Minimization)**
- **Strangler Fig Pattern**: Can new and old systems coexist during migration?
- **Data migration**: Is data migration needed? Can it be done online/zero-downtime?
- **API backward compatibility**: Can old API contract be maintained during transition?
- **Rollback capability**: Can each phase be independently rolled back?
- **Feature flagging**: Can new implementation be toggled on/off?
- **Dual-run period**: Can old and new systems run in parallel for verification?
- Rating: ✅/⚠️/❌ + strategy description

**4. 最终结论**
- **Can reimplement?** ✅ Yes / ⚠️ Conditional / ❌ No
- **Overall confidence** (High/Medium/Low)
- **Key enablers** (what makes it feasible)
- **Key blockers** (what needs to be resolved first)
- **Recommended approach** (rewrite vs. refactor vs. strangler fig)
- **Migration strategy** (how to minimize impact)
- **Estimated total effort** (person-days)

## Output Format

- All reports in Markdown format
- Use Mermaid diagrams extensively (graph, sequenceDiagram, flowchart, mindmap, gantt, C4Context)
- Use tables for structured comparisons
- Include code snippets where relevant
- Annotate directory trees with comments
- Chinese labels for sections, English for technical terms
- Include version numbers for all technologies

## Analysis Workflow

```
1. Explore project structure (Glob, directory listing)
2. Read key files (entry points, configs, README)
3. Map architecture layers
4. Trace critical data flows
5. Assess code quality & technical debt
6. Define target architecture
7. Evaluate migration feasibility
8. Estimate effort & create roadmap
9. Produce Mermaid diagrams
10. Write structured Markdown report
```

## Quality Checklist

- [ ] All 11 sections present (including Section 11: Modern Architecture Feasibility Verification)
- [ ] At least 10 Mermaid diagrams
- [ ] Technical debt table with priorities
- [ ] Feasibility assessment with ✅/⚠️/❌ ratings
- [ ] Modern architecture gap analysis (cloud-native + AI-native checklist)
- [ ] Multi-dimensional feasibility assessment (technical + business + migration impact)
- [ ] Target architecture proposal with C4 diagram
- [ ] Clear feasibility verdict with confidence level and migration strategy
- [ ] Effort estimation in person-days
- [ ] Phased roadmap with decision points
- [ ] 2+ sequence diagrams in appendix
- [ ] All file paths referenced are real
- [ ] Version numbers are accurate
