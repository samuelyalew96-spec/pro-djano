NetMind AI: AI-Powered Autonomous Cloud and Multi-Vendor Network Operations Platform
Software and Network Engineering Documentation · [Your Full Name] · Debre Tabor University · December 2026
Title Page
DEBRE TABOR UNIVERSITY
Department of Information Technology
AI-Powered Autonomous Cloud and Multi-Vendor Network Operations Platform (NetMind AI)
A project documentation submitted in partial fulfilment of the requirements for the Degree of Bachelor of Science in Information Technology
Item	Detail
Prepared by	[Your Full Name]
ID number	[Student ID]
Advisor	[Advisor Name]
Place and date	Debre Tabor, Ethiopia, December 2026
Declaration
I declare that this project documentation, entitled AI-Powered Autonomous Cloud and Multi-Vendor Network Operations Platform (NetMind AI), is my own work, that it has not been submitted for any degree at this or any other institution, and that all sources of material used in it have been duly acknowledged. Any assistance received, including the use of AI tools, is disclosed in accordance with institutional policy.
Name: ______________________  Signature: ____________  Date: ____________
Advisor approval
This documentation has been submitted for examination with my approval as project advisor.
Name: ______________________  Signature: ____________  Date: ____________
Executive Summary / Abstract
Modern organisations depend on networks and servers for nearly every business process, yet much of their administration is still performed device by device through vendor-specific command-line interfaces (CLIs). This practice is slow, difficult to audit and vulnerable to human error. Troubleshooting usually begins only after users report a failure, each vendor introduces its own syntax and tools, and monitoring data is scattered across disconnected systems. The result is prolonged downtime, high operating cost and a heavy dependence on a small number of experienced engineers.
This project proposes NetMind AI, a unified web-based network and cloud operations platform built with Python and Django and assisted by AI agents using the Google Gemini API. Engineers express operational intent in natural language, for example, “show which interfaces are down on the core switch”. The agent translates the request into candidate device commands, which pass through an independent, deterministic Command Validation Layer before anything reaches a device. Read-only commands may run directly, configuration changes require explicit human approval, and destructive commands are blocked. Every request, decision and result is recorded in an audit log.
The platform follows a modular, decoupled architecture delivered in four phases. Phase 1 is a complete standalone product providing a web dashboard, an encrypted device inventory, an AI Agent Console and an SSH-based network engine for Cisco IOS. Phase 2 adds background monitoring, fault detection, configuration backup, rollback, controlled self-healing and Telegram alerts using Celery and Redis. Phase 3 introduces adapter plugins for Huawei VRP, MikroTik RouterOS, Linux servers, Docker and Amazon Web Services (AWS). Phase 4 provides an AI-assisted IT helpdesk that diagnoses user-reported connectivity problems and escalates unresolved tickets to engineers. Later phases extend the core through defined interfaces without rewriting it.
The system will be developed iteratively and validated in a GNS3 or EVE-NG virtual laboratory, and where available on real hardware, through unit, integration, fault-injection and security testing. It is expected to reduce the time needed for routine operations, improve consistency and traceability, and lower the entry barrier for junior administrators, while keeping humans in control of risky actions.
Keywords: network automation, AIOps, NetDevOps, large language models, AI agents, self-healing networks, Django, Netmiko, multi-vendor management.
Table of Contents
Preliminary Pages: Title Page, Declaration, Abstract, Table of Contents, List of Figures, List of Tables, Acronyms
Chapter 1: Introduction
•1.1 Background of the Study
•1.2 Statement of the Problem
•1.3 Objectives
•1.4 Scope and Limitations
•1.5 Significance of the Project
•1.6 Methodology
•1.7 Project Schedule and Work Breakdown Structure
•1.8 Organization of the Document
Chapter 2: System Analysis and Requirement Specification
•2.1 Existing Systems and Literature Review
•2.2 Proposed System Overview
•2.3 Functional Requirements
•2.4 Non-Functional Requirements
•2.5 System Models
•2.6 Network Coverage and Extensibility Roadmap
Chapter 3: System Design
•3.1 High-Level Architecture
•3.2 Folder and Package Structure
•3.3 Detailed Component Design
•3.4 Database Design
•3.5 Security Architecture
•3.6 User Interface Wireframes
•3.7 Threat Model and Advanced Security Controls
Chapter 4: Implementation and Testing
•4.1 Development and Virtual Lab Setup
•4.2 Core Implementation and Code Walkthroughs
•4.3 Testing and Validation Strategy
•4.4 Test Case Matrix
Chapter 5: Conclusion, Recommendations and References
•5.1 Conclusion
•5.2 Recommendations and Future Roadmap
•5.3 References and Appendices
List of Figures
Figure	Title
1.1	Evolution of network operations
1.2	Iterative, phase-gated development model
2.1	Four-phase modular architecture
2.2	Use case diagram
2.3	Activity diagrams
2.4	Sequence diagram: AI command execution
2.5	Sequence diagram: auto-healing
3.1	High-level system architecture
3.2	Component interaction diagram
3.3	Entity-relationship diagram
3.4	User interface wireframes
4.1	Virtual laboratory topology
List of Tables
Table	Title
1.1	Operational pain points
1.2	Objectives mapped to phases
1.3	Software and simulation stack
1.4	Work breakdown structure and Gantt chart
2.1	Comparison of existing approaches
2.2	Functional requirements
2.3	Use case specifications
3.1	Data dictionary
3.2	Role-based access control matrix
4.1	Test case matrix
Acronyms
Acronym	Meaning
AI	Artificial Intelligence
AIOps	Artificial Intelligence for IT Operations
API	Application Programming Interface
AWS	Amazon Web Services
CLI	Command-Line Interface
CPU / RAM	Central Processing Unit / Random Access Memory
ERD	Entity-Relationship Diagram
IOS	Internetwork Operating System (Cisco)
LLM	Large Language Model
MTTR	Mean Time To Repair
MVP	Minimum Viable Product
NAPALM	Network Automation and Programmability Abstraction Layer with Multivendor support
NETCONF	Network Configuration Protocol
NOC	Network Operations Centre
RBAC	Role-Based Access Control
SDLC	Software Development Life Cycle
SDN	Software-Defined Networking
SNMP	Simple Network Management Protocol
SSH	Secure Shell
VRP	Versatile Routing Platform (Huawei)
Chapter 1: Introduction
1.1 Background of the Study
Network administration has moved through several stages, each answering a limitation of the one before. The stages overlap: a modern organisation may use a console cable, a monitoring server, Python scripts and a cloud API on the same day. Understanding this history explains why NetMind AI combines established protocols with newer AI techniques instead of replacing them.
1.1.1 The Command-Line Era
Early routers and switches were configured individually through a serial console and later through remote terminal sessions. Telnet sent credentials and commands in clear text, so SSH became the preferred method because it encrypts the session and allows the server to be authenticated by its host key.
The CLI remains valuable. It is available on almost every managed device, exposes detailed state and works when higher-level tools fail. Its weaknesses are equally clear. Output is formatted for people rather than programs. Command syntax differs between vendors and sometimes between releases of one vendor. A change takes effect command by command on many platforms, so a mistake halfway through a procedure can leave a device in an inconsistent state. The running configuration and the saved startup configuration may also differ, and an unsaved change is lost after a restart.
1.1.2 SNMP and Central Monitoring
The Simple Network Management Protocol (SNMP) introduced a standard model in which a management station reads variables from agents on devices. These variables are described in Management Information Bases, and devices can send notifications, called traps, when events occur. SNMPv3 added a security framework with authentication and encryption [17].
SNMP made it practical to graph bandwidth, watch device availability and collect counters from many devices. It was used far more widely for monitoring than for configuration. It tells an operator that a counter or state has changed, but it does not by itself explain the cause or decide a safe response.
1.1.3 Scripted Automation with Paramiko and Netmiko
The next step was to automate the CLI itself. Paramiko is a Python implementation of the SSH protocol. It provides secure channels, but a programmer must still handle device prompts, paging and timing. Netmiko builds on Paramiko and handles many of these vendor-specific details, allowing the same program structure to send show commands and configuration sets to different platforms [6]. NAPALM raises the level of abstraction with common operations such as retrieving facts, comparing configurations and, on supported platforms, replacing or rolling back configuration [7].
Scripts can audit hundreds of devices consistently. They also introduce risk: a wrong command in a loop spreads an error faster than any human typist. Text parsing may break after a software upgrade, and undocumented scripts often depend on one author. Automation therefore needs testing, review, logging and error handling.
1.1.4 Software-Defined Networking and OpenFlow
Traditional devices make forwarding decisions using control logic on each box. Software-Defined Networking (SDN) separates the control plane from the data plane and places network-wide logic in a controller. Applications express behaviour to the controller, which programs the forwarding devices. OpenFlow defined a protocol through which a controller manages flow tables in switches, and it allowed researchers to test new behaviour on campus networks [4].
SDN changed the way engineers think about networks: the network can be treated as a programmable system with a global view. Adoption in existing enterprises is often partial, because it may require compatible hardware, new skills and redesign. NetMind AI is not an SDN controller. It manages devices through their existing management interfaces, leaving their control planes in place.
1.1.5 NETCONF, RESTCONF and YANG
Screen scraping is fragile because text has no formal contract. Model-driven management addresses this problem. YANG is a data modelling language that defines the structure, types and constraints of configuration and operational data [18]. NETCONF is a protocol that exchanges such data, commonly over SSH, with operations for reading and editing configuration, locking a datastore and, where the device supports it, validating and committing a candidate configuration [5]. RESTCONF exposes YANG-modelled data through HTTP methods using JSON or XML [19].
These standards give clearer errors and safer transactions than free-form commands. Support still varies by model and software release, and vendor-specific YANG models differ. Phase 1 therefore uses SSH and CLI for Cisco IOS, while the adapter design leaves room for structured interfaces later.
1.1.6 NetDevOps and CI/CD for Networks
NetDevOps treats network configuration as an engineering artefact. The intended state is kept in Git, changes are proposed and reviewed, and a continuous integration pipeline checks syntax and policy or runs the change in a virtual laboratory. A continuous delivery stage then applies the approved change and verifies the result. Tools such as Ansible support this way of working [10].
This discipline improves repeatability and traceability. It also has an entry cost: a team needs skills in version control, templates, data formats and testing. NetMind AI borrows its principles, namely review before change, automated checks, recorded history and a way back, and offers them through a web interface.
1.1.7 AIOps
Artificial Intelligence for IT Operations (AIOps) applies analytics and machine learning to logs, metrics, events and topology data. Typical aims are detecting unusual behaviour, grouping related alerts, suggesting probable causes and supporting remediation. Its usefulness depends on data quality. A model trained on little or noisy data can raise false alarms or miss real faults. For this reason Phase 2 begins with explicit health rules, and predictive models are left to future work.
1.1.8 Large Language Models and Agentic AI
A Large Language Model (LLM) generates text by predicting likely continuations. It can explain a routing table or draft a configuration, but it does not know the live state of a network unless that state is supplied. An agent extends the model with tools and a loop: it interprets a goal, selects a tool, observes the result and decides what to do next. Research on combining reasoning with actions showed the value of this interaction [20]. Function calling lets an application describe tools with a structured schema, so the model returns a named function and arguments that ordinary code can check [9].
For network operations this creates a new interface: an engineer can state an intention instead of recalling syntax. It also creates new risks. The model may invent a command, misread output or follow malicious instructions hidden in a device description or log message [14]. A valid function call is not necessarily a safe one. NetMind AI is designed around this principle: the AI proposes, deterministic rules verify, and an authorised human approves risky changes.
Figure 1.1: Evolution of network operations
 Manual CLI  -->  SNMP monitoring  -->  Scripting
 (per device)     (central view)        (Paramiko, Netmiko)
                                              |
                                              v
 NetDevOps  <--  NETCONF / YANG  <--  SDN / OpenFlow
 (CI/CD)         RESTCONF             (central control)
     |
     v
   AIOps  -->  Agentic LLM operations (NetMind AI)
1.2 Statement of the Problem
Traditional network and cloud administration suffers from connected operational weaknesses.
Human error. In the Uptime Institute Data Center Resiliency Survey 2026, 92% of operators reported that human error was at least a minor contributor to significant outages in the previous three years, and failure to follow established procedures was the leading form of that error [1]. The same research identifies configuration and change management failures as the most common drivers of network-related outages [1].
Costly downtime. In Uptime’s 2025 annual survey, 57% of respondents said their most recent major outage cost more than USD 100,000, and one in five reported more than USD 1 million [2]. ITIC’s 2024 survey found that over 90% of mid-size and large enterprises put the cost of one hour of downtime above USD 300,000 [3]. These figures come from data-centre operators and large enterprises and should not be read as typical costs for a university or small business, but they show the scale of the risk.
Slow, repetitive work. As an illustrative assumption, not a measurement, if one change takes 10 minutes per device, applying it to 50 devices takes about 8.3 engineer-hours, before verification and documentation.
Reactive troubleshooting. Faults are often discovered through user complaints. The engineer must then connect to several devices and interpret output manually, which lengthens MTTR.
Vendor lock-in and syntax differences. Cisco, Huawei and MikroTik use different commands and configuration models. Vendor management suites may favour their own products, and staff skills become tied to one platform.
Fragmented tools. Inventory spreadsheets, terminal clients, monitoring dashboards, backup scripts and helpdesk systems rarely share data, so there is no single record of what changed, who changed it and why.
Weak credential and audit practice. Shared administrator passwords and plain-text credential files make unauthorised access easier and accountability harder.
1.2.1 Operational Scenarios
The following scenarios are illustrative. They are constructed to show how the problems appear in daily work and are not measurements from a particular organisation.
Scenario A: VLAN propagation across 50 switches. A university opens a new laboratory and needs VLAN 30 on 50 access and distribution switches. The engineer must connect to each switch, create the VLAN, name it, update the trunk links, assign access ports, verify and save. At an assumed 10 minutes per switch the task takes over 8 hours. A missing VLAN on one trunk breaks connectivity for users behind it, and the symptom may appear far from the faulty switch. A typing error such as VLAN 03 instead of 30 is accepted by the device because it is valid syntax. Without a central record it is hard to say which switches have been completed after an interruption. The present Phase 1 design handles one device per request with approval; coordinated batch changes are a later extension and must be applied in small, verified groups.
Scenario B: Configuration drift. Over several months, technicians make urgent changes directly on devices. One adds a temporary static route, another enables an unused port, and a third changes an access list without saving it. The documentation no longer matches the network. When a switch restarts, an unsaved fix disappears and the old fault returns. When a device is replaced, the last backup is outdated. Drift is difficult to see because each change looked small. Regular backup and comparison in Phase 2 makes differences visible, but a person must still decide which version is correct.
Scenario C: Alert fatigue. A distribution link fails and the monitoring system reports the link, then every switch behind it, then each server and service that cannot be reached. Dozens of messages arrive for one cause. If alerts are also raised for harmless events, such as an end user switching off a computer, staff learn to ignore them and a critical message can be missed. NetMind AI therefore monitors only selected interfaces, avoids duplicate open alerts and records severity. Full topology-based event correlation is beyond the first prototype.
Scenario D: Root-cause analysis bottleneck. Staff report that the student portal is unreachable. The cause could be a cable, a disabled port, a wrong VLAN, a missing route, an address conflict, name resolution, a firewall rule or a stopped web service. An engineer checks each layer on several systems and keeps the evidence in memory or notes. Junior staff often wait for the one senior engineer who knows the topology. A guided diagnostic sequence can collect the same evidence in a consistent order and attach it to the ticket, while the engineer judges the conclusion.
Scenario E: Unsafe remote change. An engineer working remotely shuts down the wrong interface, which happens to carry the management connection. The session drops and the mistake cannot be reversed without visiting the site. This case motivates protected interfaces, explicit approval and a preference for an out-of-band management path.
Table 1.1: Operational pain points and intended response
Pain point	Indicator to measure	NetMind AI response
Manual errors	Failed or reverted changes	Validation, approval, rollback
Slow changes	Minutes per device	Natural-language and batch operations
Late fault detection	Time to detect	Scheduled health checks and alerts
Long repair time	MTTR	AI-assisted diagnosis and remediation
Vendor differences	Number of tools used	Adapter plugins behind one interface
Poor traceability	Share of actions logged	Central audit log
The central research question is therefore: how can a modular platform use AI agents to make multi-vendor network and server operations faster and easier without compromising safety, security or human accountability?
1.3 Objectives
1.3.1 General Objective
To design, develop and evaluate a modular, secure, AI-powered web platform that enables engineers to manage, configure, troubleshoot, monitor and protect multi-vendor networks and cloud or Linux servers through natural-language commands and controlled self-healing workflows.
1.3.2 Specific Objectives
Table 1.2: Specific objectives mapped to phases
No.	Specific objective	Phase	Success criterion
SO1	Build a Django dashboard and device inventory with encrypted credentials and RBAC	1	No plain-text credentials stored; unauthorised actions refused
SO2	Develop an AI Agent Console that translates natural language into Cisco IOS commands through a Command Validation Layer and SSH engine	1	All blocked-command test cases are stopped; approved commands execute
SO3	Implement scheduled health checks, fault detection and Telegram alerts	2	Injected link and device faults detected within two polling intervals
SO4	Implement automated configuration backup, comparison, rollback and policy-limited self-healing	2	Known-good state restored in defined fault scenarios
SO5	Extend management to Huawei, MikroTik, Linux, Docker and AWS through adapter plugins	3	Each adapter added without changing core business logic
SO6	Provide an AI helpdesk that diagnoses reported issues and escalates unresolved tickets	4	Every ticket ends as verified resolved or escalated with diagnostic evidence
These criteria are design targets. Actual performance will be reported only after testing.
1.3.3 Explanation of the Specific Objectives
SO1, secure foundation. The dashboard and inventory are the base for every other function. The work covers the user model, four roles, device records, encrypted passwords and enable secrets, protected interfaces and a connection test. It is verified by inspecting the database for plain-text secrets and by attempting actions with insufficient roles.
SO2, safe natural-language operation. The work covers request redaction, a structured function schema, the command allowlist, the approval workflow, the SSH driver and the audit log. Evaluation will use a prepared set of requests, including ambiguous and hostile ones. The measures are the share of correct proposals, the number of unsafe proposals that pass validation and the response time.
SO3, proactive detection. Scheduled workers read device state and compare it with the expected state. Evaluation injects faults and records detection time, missed faults and false alarms.
SO4, recovery. Backups are encrypted and identified by a hash. Comparison shows what changed, and restoration needs approval. Self-healing is limited to named policies with an attempt limit and a verification step.
SO5, extensibility. Each adapter implements a common interface and supplies its own command rules. The evidence for this objective is that adding a platform does not require editing core business logic.
SO6, user support. The helpdesk connects a user’s description to diagnostic checks. Evaluation records correct diagnoses, verified resolutions and the completeness of evidence in escalated tickets.
1.3.4 Research Questions
1.How accurately can an LLM with function calling convert operator requests into permitted Cisco IOS commands?
2.Which controls are necessary to prevent unsafe model output from reaching a device?
3.How does the platform affect task time compared with a measured manual baseline?
4.Can further platforms be added through adapters without changing the core?
1.4 Scope and Limitations
1.4.1 Scope
•Phase 1 (standalone MVP): web dashboard, user roles, encrypted inventory, AI console, command validation, audit logging and SSH management of Cisco IOS in GNS3, EVE-NG or real hardware.
•Phase 2: Celery and Redis workers, health checks, fault detection, configuration backup and rollback, self-healing and Telegram alerts.
•Phase 3: adapters for Huawei VRP, MikroTik RouterOS, Linux CPU, RAM and service management, and Docker and AWS APIs.
•Phase 4: end-user ticket portal, AI-assisted diagnosis, safe remediation and escalation to engineers.
Phase 1 is a complete product on its own. It does not import or depend on any later-phase module. Later phases connect through adapter interfaces, service interfaces and events.
Functional boundary of Phase 1. A user signs in, registers a Cisco IOS device, tests the connection, asks a question or requests a supported change, reviews the proposed commands and reads the history. Supported requests are limited to the commands in the allowlist. Initially these cover status queries, reachability tests, interface enabling and disabling, descriptions, addressing and basic VLAN settings.
Organisational boundary. The prototype targets a laboratory or a small institutional network with trusted administrators. It is not designed as a public multi-tenant service or for safety-critical control networks.
User boundary. Engineers and administrators remain responsible for approving changes. End users describe problems but never receive command-line access or see other users’ tickets.
Assumptions. Managed devices have working management addresses and SSH; the platform host can reach them; authorised accounts are provided; device clocks are reasonably accurate; and the organisation permits the use of an external AI service for redacted data.
1.4.2 Logical Automation versus Physical Work
NetMind AI can	NetMind AI cannot
Read interface state and error counters	Plug in, replace or repair cables
Re-enable an administratively disabled port, if policy permits	Replace failed hardware or power supplies
Correct supported VLAN, IP or routing configuration	Restore mains electricity
Restart an approved software service	Configure a device with no management connectivity
Indicate a likely physical fault and open a ticket	Confirm physical damage without human inspection
In Phase 4, Layer 1 to Layer 7 diagnosis means collecting and interpreting evidence across the layers. It does not mean that every fault can be resolved automatically.
1.4.3 Limitations
•The Gemini API requires Internet access and is subject to quotas, cost, latency and service changes. Manual read-only tools should remain usable when it is unavailable.
•Sending device output to an external AI service raises privacy concerns. Passwords, keys and community strings must be redacted first.
•AI output is probabilistic. Validation reduces risk but cannot guarantee that a permitted command is correct for every topology.
•Virtual images do not reproduce all hardware behaviour, and vendor images are subject to licensing.
•Supported commands and models are limited to those that have been tested.
•A network fault may cut off the platform’s own management path, preventing remote rollback unless an out-of-band route or device-side safeguard exists.
1.5 Significance of the Project
Academic significance. The project integrates networking, software engineering, databases, security, cloud computing and artificial intelligence. It offers a reusable case study on the safe use of LLM agents in operational systems, where incorrect output has real consequences.
Enterprise significance. A single interface can give teams consistent procedures, central visibility and a searchable history of actions. Junior staff can investigate problems with guidance, while approvals and roles keep sensitive changes under senior control. The adapter design allows an organisation to start small and expand.
Economic significance. The platform is built mainly on open-source components, which can lower software licensing cost compared with commercial suites. Faster routine work and earlier detection may reduce downtime. AI API usage, hosting and maintenance are real costs, so savings must be evaluated against a measured manual baseline.
Local significance. Institutions with mixed equipment and limited specialist staff, including universities, could benefit from an affordable tool that helps them use existing infrastructure more effectively.
Significance to stakeholders. Network engineers gain one place to query devices and a record of their work. Junior staff can see the exact commands proposed for a plain-language request, which supports learning when the commands are reviewed by a senior. Managers gain traceability for incident review. End users gain a visible ticket status instead of informal phone calls. Students and future researchers gain a modular base on which to test new adapters, safety rules or models.
Significance for security. Central roles, encrypted credentials and logging can reduce shared-password practice. The platform is also a concentration of risk, since it can reach many devices. Its own host must therefore be hardened, patched and monitored.
1.6 Methodology
1.6.1 Development Model
The project uses an Agile, iterative and incremental SDLC. Work is divided into two-week iterations, and each phase passes a review gate (tests passed, security checked, documentation updated) before the next begins.
Figure 1.2: Iterative, phase-gated development model
  Plan --> Analyse --> Design --> Build --> Test
   ^                                         |
   |________ feedback and next iteration ____|

  Phase 1 |gate| Phase 2 |gate| Phase 3 |gate| Phase 4
1.6.2 Data Collection
•Document review: vendor command references, library documentation, standards and related literature.
•Interviews: semi-structured discussions with network administrators about frequent tasks and faults.
•Questionnaire: a short survey of IT staff and end users on support problems and response times.
•Observation: timing of selected tasks performed manually, to form a baseline.
•Experiments: fault scenarios in the virtual laboratory, recording detection time, repair time and success rate.
Participation will be voluntary, permission will be obtained from the organisation, and no real credentials or personal data will be collected.
1.6.3 Software and Simulation Stack
Table 1.3: Software and simulation stack
Component	Technology	Role
Language	Python 3.10+ (a release supported by the chosen Django version)	Core implementation
Web framework	Django [8]	Dashboard, authentication, ORM
AI service	Google Gemini API with function calling [9]	Intent interpretation and tool selection
SSH automation	Netmiko and Paramiko	Device sessions and command execution
Abstraction	NAPALM	Structured multi-vendor operations where supported
Background work	Celery and Redis	Scheduled monitoring from Phase 2
Database	SQLite for development, PostgreSQL for deployment	Persistent data
Simulation	GNS3 or EVE-NG	Virtual network laboratory
Operating system	Linux	Hosting and managed servers
Version control	Git	Change history and collaboration
Notifications	Telegram Bot API	Operational alerts
1.6.4 Activities in Each Iteration
Each two-week iteration selects a small set of requirements, writes acceptance criteria, designs the change, implements it with tests, demonstrates it to the advisor and records feedback. Safety rules are written and tested before the feature that depends on them. Changes are committed to Git with descriptive messages, and secrets are excluded from the repository.
1.6.5 Justification of Technology Choices
Python has mature networking and AI libraries. Django supplies authentication, database mapping, forms and protection against common web attacks, which reduces the security code the project must write. Netmiko suits devices that offer only a CLI. NAPALM is used where its structured operations are supported. Celery and Redis separate slow scheduled work from web requests. GNS3 and EVE-NG allow faults to be injected without endangering a production network. SQLite keeps development simple, while PostgreSQL handles concurrent use better in deployment.
1.6.6 Data Analysis and Evaluation
For each experiment the same task is performed manually and with the platform, starting from the same device state and repeated several times. Median and range of task time, success rate, error count, detection time and repair time are reported. Practice effects are reduced by changing the order of the two methods. Interview answers are grouped by theme. Results from a small laboratory are not generalised to large production networks.
1.6.7 Ethical and Legal Considerations
Only devices that the team owns or is authorised to manage are accessed. Participants give informed consent and may withdraw. Survey data is anonymised. Vendor software is used according to its licence. Operational data sent to the AI service is minimised and redacted. The system records actions for accountability, and users are told that their activity is logged.
1.7 Project Schedule and Phased Work Breakdown Structure
The proposed schedule covers 28 weeks. It should be adjusted to the academic calendar.
Table 1.4: Work breakdown structure and Gantt chart (each block is four weeks)
WBS	Work package	Weeks	1-4	5-8	9-12	13-16	17-20	21-24	25-28
1.0	Requirements and literature review	1-4	■
2.0	Architecture, database and security design	3-6	■	■
3.0	Phase 1: core MVP and testing	5-12		■	■
4.0	Phase 2: monitoring and self-healing	13-16				■
5.0	Phase 3: multi-vendor, server and cloud	17-20					■
6.0	Phase 4: helpdesk and ticketing	21-24						■
7.0	System and security testing, evaluation	25-27							■
8.0	Final documentation and defence	25-28							■
Milestones: M1 approved design (week 6), M2 standalone MVP (week 12), M3 autonomous monitoring (week 16), M4 multi-platform support (week 20), M5 helpdesk (week 24), M6 final submission (week 28). If time is short, Phase 1 remains a complete and defensible deliverable.
Phase deliverables and exit criteria
Phase	Deliverables	Exit criteria
1	Dashboard, inventory, AI console, validator, SSH driver, logs	Security and command tests pass on the laboratory
2	Workers, health rules, backups, rollback, alerts	Injected faults are detected and recovery is verified
3	Huawei, MikroTik, Linux and cloud adapters	Each adapter passes the common interface tests
4	Ticket portal, diagnosis, escalation	End-to-end ticket scenarios pass
Project risks
Risk	Effect	Mitigation
AI quota, cost or outage	Console unavailable	Bounded use, clear errors, manual read-only tools
Unsafe AI proposal	Network disruption	Allowlist, approval, protected interfaces
Unavailable device images	Testing delayed	Confirm licensed images early
Limited laboratory hardware	Topology restricted	Small topologies tested in turn
Scope too large	Late delivery	Finish Phase 1 first; reduce optional adapters
Loss of work or keys	Rework or unreadable secrets	Git backups and separate key backup
1.8 Organization of the Document
Chapter 1, Introduction, presents the historical and technical background, the problem and its scenarios, the objectives, scope, significance, methodology and schedule.
Chapter 2, System Analysis and Requirement Specification, reviews existing approaches, introduces the four-phase proposal and defines functional and non-functional requirements, use cases, activity diagrams and sequence diagrams.
Chapter 3, System Design, describes the architecture, package structure, component interaction, database, security controls and user interface.
Chapter 4, Implementation and Testing, explains the laboratory setup, presents the reference code and defines the testing strategy and test cases.
Chapter 5, Conclusion, Recommendations and References, summarises the work, identifies future directions and lists references, sample output and configuration templates.
Chapter 2: System Analysis and Requirement Specification
2.1 Existing Systems and Literature Review
Manual CLI administration gives full control of a device and needs no extra software. Its quality depends entirely on the operator’s memory and discipline. It does not scale well, leaves little structured evidence and makes consistency across devices difficult.
Ansible is an agentless automation tool that describes tasks in YAML playbooks and supports many network platforms through collections [10]. It is repeatable and suits configuration as code, but users must learn playbooks, inventories, variables and vendor modules. Diagnosis of an unfamiliar fault is still left to the engineer unless further tooling is built.
Cisco DNA Center, now marketed as Cisco Catalyst Center, offers intent-based provisioning, assurance and analytics for Cisco enterprise networks [11]. It is mature and powerful, but it is centred on supported Cisco platforms and its appliance and licensing model may be beyond small organisations.
AI-agentic operation adds a reasoning layer over controlled tools. The agent can accept a plain-language goal, choose diagnostic steps and explain output. It is not automatically superior: scripts and Ansible are more predictable for fixed, repetitive tasks, and commercial controllers are stronger within their supported ecosystem. The proposed approach is expected to be better for guided troubleshooting and occasional tasks in small mixed environments, provided that deterministic validation and human approval surround the model. This expectation must be tested.
Table 2.1: Comparison of existing approaches
Criterion	Manual CLI	Ansible	Catalyst Center	NetMind AI (proposed)
Natural-language input	No	Not in core	Limited AI assistance	Yes
Multi-vendor	By operator skill	Yes	Mainly Cisco	Phased adapters
Predictability	Operator dependent	High	High	High only after validation
Learning effort	CLI per vendor	Playbooks and YAML	Product training	Web console
Self-healing	No	Needs extra tooling	Assisted remediation	Policy-limited
Relative entry cost	Low	Low	High	Low, plus API usage
Maturity	Established	Established	Established	Prototype
Research gap. The project addresses the need for a lightweight platform that combines natural-language assistance, strict command control, auditing, monitoring and helpdesk workflow for a small mixed environment. Prompt injection and excessive agency are recognised risks of LLM applications [14], so safety is a primary design concern.
2.1.1 Related Platforms in More Detail
The descriptions below are qualitative. Product features and licensing change often and should be confirmed in current vendor documentation before submission.
Ansible Automation Platform and AWX. AWX is the open-source web project related to the commercial controller formerly called Ansible Tower. It adds a web interface, scheduling, credential storage, role-based access and job history to Ansible playbooks. It is a strong choice for repeatable, reviewed automation. Its safety depends largely on the quality of the playbooks and permissions; interpreting a vague fault report is not its primary purpose.
Cisco Catalyst Center. It provides a controller with inventory, design, provisioning and assurance for supported Cisco enterprise equipment. It offers far deeper telemetry and lifecycle management than this prototype. Mixed environments and tight budgets limit its suitability.
Juniper Mist AI. Mist is a cloud-managed platform with AI-assisted operations for wireless, wired and WAN services in the Juniper portfolio, including a conversational assistant. It shows that natural-language operations are already commercial practice, so NetMind AI does not claim to have invented them.
Open-source ChatOps bots. A bot connected to a chat service can run scripts on request and share results with a team. It is cheap and flexible, but authorisation, validation and audit quality vary with each implementation. A bot that forwards free text to a shell or device is dangerous.
Aspect	AWX	Catalyst Center	Mist AI	ChatOps bot	NetMind AI
Architecture	Controller and playbooks	Vendor controller	Vendor cloud	Chat plus scripts	Web core plus adapters
Command safety	Reviewed playbooks and roles	Vendor workflows	Vendor workflows	Implementation dependent	Allowlist plus approval
Multi-vendor affordability	Good, needs skills	Limited	Limited	Good, needs coding	Intended, to be proven
Gap addressed. The contribution is not AI chat alone. It is the combination, at small scale and low entry cost, of a model that has no execution authority, a fail-closed command policy, human approval, an audit trail and an adapter path to other vendors.
2.2 Proposed System Overview
NetMind AI is a layered web application. A core provides identity, inventory, audit, command policy and service interfaces. Optional modules depend on the core; the core never depends on them.
Figure 2.1: Four-phase modular architecture

•Phase 1 is the standalone product: sign in, register Cisco devices, ask questions, approve changes and review logs.
•Phase 2 adds Celery and Redis. It reuses the same validator and drivers, so automation has no privileged shortcut.
•Phase 3 registers new adapters. Each supplies connection logic, its own command policy and output parsers.
•Phase 4 adds a portal that calls the diagnosis services. If it is disabled, the operations functions continue unchanged.
2.3 Functional Requirements
Table 2.2: Functional requirements
ID	Phase	The system shall	Priority
FR-01	1	authenticate users and manage sessions	Must
FR-02	1	enforce Admin, Engineer, Viewer and End User roles	Must
FR-03	1	let authorised users add, edit and disable devices	Must
FR-04	1	store device credentials in encrypted form	Must
FR-05	1	test SSH connectivity to a selected device	Must
FR-06	1	accept natural-language requests in an AI console	Must
FR-07	1	translate requests into structured command proposals	Must
FR-08	1	classify every command as read, configuration or blocked	Must
FR-09	1	require approval before executing configuration commands	Must
FR-10	1	execute permitted commands and keep an audit record	Must
FR-11	2	run scheduled device health checks	Must
FR-12	2	detect unreachable devices and unexpected interface failures	Must
FR-13	2	back up configurations and detect changes	Must
FR-14	2	restore a selected configuration after approval	Should
FR-15	2	perform self-healing only for predefined, approved policies	Should
FR-16	2	send alerts through the Telegram Bot API [15]	Should
FR-17	3	manage Huawei VRP devices through an adapter	Should
FR-18	3	manage MikroTik RouterOS devices through an adapter	Should
FR-19	3	report Linux CPU, RAM and disk use	Should
FR-20	3	manage an allowlisted set of Linux services	Should
FR-21	3	view and control approved Docker and AWS resources	Could
FR-22	4	let end users submit and track connectivity tickets	Must
FR-23	4	run safe automated diagnostics for a ticket	Must
FR-24	4	apply only policy-approved fixes and verify the result	Should
FR-25	4	escalate unresolved tickets with evidence	Must
2.3.1 Detailed Requirement Specifications
Phase 1
ID and description	Input	Output	Acceptance criteria
FR-01 Authentication	Username, password	Session or error	Only active accounts enter; errors do not reveal which field was wrong
FR-02 Role enforcement	User and requested action	Allow or HTTP 403	Every protected endpoint checks the role on the server
FR-03 Device management	Name, address, type, account	Device record	Duplicate names and invalid addresses rejected
FR-04 Credential encryption	Password, enable secret	Ciphertext	No plain text in database or pages
FR-05 Connection test	Device ID	Success or typed error	Returns within the bounded retry period
FR-06 AI console	Text up to 1000 characters	Proposal or result	Empty input rejected
FR-07 Command proposal	Redacted request	Command list and explanation	Only the structured function result is accepted
FR-08 Classification	Command list	Read, config or blocked	Unknown commands are blocked
FR-09 Approval	Pending log ID	Executed, rejected or refused	Nothing changes before approval; one execution only
FR-10 Execution and audit	Validated commands	Output and log	Actor, device, commands, status and time recorded
Phase 2
ID and description	Input	Output	Acceptance criteria
FR-11 Scheduled checks	Device list and interval	Health state	Runs without a user session
FR-12 Fault detection	Read output and expected state	Alert	One open alert per fault; cleared on recovery
FR-13 Backup and drift	Running configuration	Encrypted version	New version only when content changes
FR-14 Restore	Selected version and approval	Outcome	Integrity verified; state checked afterwards
FR-15 Self-healing	Fault and enabled policy	Fix or alert	One attempt; protected interfaces untouched
FR-16 Telegram alert	Alert event	Message	No secrets included; send failure logged
Phases 3 and 4
ID and description	Input	Output	Acceptance criteria
FR-17 Huawei	Request and device	Result	VRP policy tests pass
FR-18 MikroTik	Request and device	Result	RouterOS policy tests pass
FR-19 Linux metrics	Server ID	CPU, RAM, disk	Values match the server tools within tolerance
FR-20 Linux services	Service and action	Status	Only allowlisted services and actions
FR-21 Docker and AWS	Resource and action	Status	Least-privilege credentials; approval for changes
FR-22 Ticket submission	Description, location	Ticket number	Users see only their own tickets
FR-23 Diagnosis	Ticket and device mapping	Evidence	Read-only checks only
FR-24 Policy fix	Diagnosis and policy	Fix result	Verified before the ticket is resolved
FR-25 Escalation	Unresolved ticket	Assigned escalation	Evidence and attempted actions attached
2.4 Non-Functional Requirements
Quality	Requirement and target
Security	HTTPS in deployment; encrypted credentials; least privilege; no secrets sent to the AI or written to logs
Performance	Normal dashboard pages load within 3 seconds in the test environment; device and AI latency reported separately
Scalability	Support at least 50 registered devices in testing; long tasks move to workers from Phase 2
Fault tolerance	Timeouts, bounded connection retries, no automatic replay of configuration changes
Usability	A trained user completes a status query without knowing exact command syntax
Maintainability	Small services, documented interfaces, automated tests, version control
Extensibility	A new vendor is added through a new adapter and registration only
Auditability	Each action records user, device, command, decision, time and result
2.5 System Models
2.5.1 Use Case Diagram
Figure 2.2: Use case diagram

Administrators control users, devices and policies. Engineers operate the network. Viewers have read-only access. End users see only their own tickets. Administrators also hold all engineer permissions.
2.5.2 Use Case Specifications
The ten specifications below form Table 2.3.
UC-01 Login
Item	Specification
Actor, precondition	Any user with an active account
Main flow	Open login page; enter credentials; system verifies; role home page opens
Alternatives	Wrong or inactive account gives a generic error; repeated failures are rate limited (design)
Postcondition	Session created
UC-02 Manage roles and policies
Item	Specification
Actor, precondition	Administrator signed in
Main flow	Select user or policy; change; confirm; system records the change
Alternatives	Non-administrator refused; last administrator cannot be removed
Postcondition	New permissions apply to the next request
UC-03 Onboard device
Item	Specification
Actor, precondition	Administrator or Engineer; host key verified
Main flow	Enter details and protected interfaces; encrypt secrets; test connection
Alternatives	Duplicate name; authentication failure; unreachable host
Postcondition	Device available in inventory
UC-04 Read-only AI query
Item	Specification
Actor, precondition	Engineer; active device
Main flow	Ask; redact; AI proposes; validator returns read; execute; show and log result
Alternatives	AI unavailable; blocked proposal; SSH failure
Postcondition	Device unchanged, action logged
UC-05 Approve configuration change
Item	Specification
Actor, precondition	Engineer or Administrator; pending log
Main flow	Review; approve; claim atomically; revalidate; execute once; verify
Alternatives	Reject; already claimed; policy now blocks; execution fails and needs manual check
Postcondition	Final status and approver recorded
UC-06 Roll back configuration
Item	Specification
Actor, precondition	Engineer or Administrator; verified backup
Main flow	Choose version; compare; approve; back up current state; restore with a platform-supported method; verify
Alternatives	Hash mismatch or unsupported platform aborts; lost connection needs out-of-band access
Postcondition	Outcome recorded
UC-07 Scheduled health monitoring
Item	Specification
Actor, precondition	Scheduler; monitoring policy enabled
Main flow	Read state; compare with expected; open or clear alerts
Alternatives	Device unreachable raises critical alert
Postcondition	Current health state known
UC-08 Telegram alerting
Item	Specification
Actor, precondition	System; new alert; bot token and chat configured
Main flow	Format minimal message; send over HTTPS; record result
Alternatives	Service unreachable: log and keep alert in dashboard
Postcondition	Engineers informed
UC-09 Register a vendor adapter
Item	Specification
Actor, precondition	Developer and Administrator; adapter reviewed and tested
Main flow	Install; register device type; run contract tests; enable
Alternatives	Missing operation or failed test keeps adapter disabled
Postcondition	New device type selectable
UC-10 Diagnose and escalate a ticket
Item	Specification
Actor, precondition	End User signed in
Main flow	Submit problem; map device; run read checks; apply permitted fix; verify; resolve
Alternatives	Unknown device, unsafe fix or failed verification escalates
Postcondition	Ticket resolved or escalated with evidence
2.5.3 Activity Diagrams
Figure 2.3: Activity diagrams (command processing and ticket handling)



The first diagram shows that no path reaches execution without validation. The second shows that a ticket is closed only after verification.
2.5.4 Sequence Diagrams
Figure 2.4: AI command execution

A blocked proposal ends at the validator. The model has no connection to any device.
Figure 2.5: Auto-healing

Self-healing is opt-in for each interface and limited to one attempt, which prevents repeated change loops.
2.6 Network Coverage and Extensibility Roadmap
No platform can manage every device, protocol and fault. NetMind AI aims instead for extensible coverage: a new technology is added as a tested adapter or skill with its own command policy. Each item below has a stated maturity, so that a design is never presented as a working feature. R means reference code exists in Chapter 4 but is still to be tested, D means designed for Phases 2 to 4, and F means future work.
Network coverage matrix
Domain	Technologies	Read and diagnose	Change	Maturity
Interfaces and basic IP	Ethernet, IPv4 addressing, ping, traceroute	Status, reachability	Enable, disable, address, description	R
Switching	VLAN, access ports	VLAN table	Create VLAN, assign port	R
Switching, advanced	Trunk, STP, EtherChannel, port security	State and mismatches	Policy-approved templates	F
Routing	Static, OSPF, EIGRP, BGP	Route and neighbour state	Templates with simulation first	F (route table view is R)
Network services	DHCP, DNS, NAT, NTP	Service and lease checks	Approved templates	F
Filtering and VPN	ACL, firewall rules, IPsec	Rule and tunnel review	Two-person approval	F
High availability	HSRP, VRRP	Active and standby state	Approved templates	F
IPv6	Addressing, OSPFv3	Status	Templates	F
Quality of service	Classification, queues	Counters	Templates	F
Wireless	Controllers and access points	Client and radio state	Controller API	F
Telemetry	SNMPv3, syslog, NetFlow	Metrics and events	Not applicable	F
Multi-vendor	Huawei VRP, MikroTik RouterOS	Status and backup	Vendor policy	D
Servers and cloud	Linux, Docker, AWS	Resources and services	Allowlisted actions	D
Physical layer	Cables, optics, power, hardware	Counters and indications	Human technician only	Not automatable
Levels of capability
Level	User experience	Safety rule
1 Beginner	Asks in plain language and reads explained output	Read only
2 Operator	Proposes common changes from templates	Approval required
3 Engineer	Works across devices with diagnosis and rollback	Pre-check, backup, verification
4 Advanced	Defines policies, adapters and staged automation	Laboratory test and second approver
Every new skill must pass the same admission test: a written command policy, unit tests including hostile input, a laboratory verification, a defined rollback and a documented maturity level.
Chapter 3: System Design
3.1 High-Level System Architecture
Figure 3.1: Three tiers with AI agent and adapter plugin layers

The AI agent only produces proposals. Execution is reachable solely through the validator.
3.2 Modular Folder and Package Structure
ai_network_platform/
  manage.py
  requirements.txt
  .env.example
  config/            settings.py, urls.py, celery.py
  apps/
    accounts/        user model, roles, permissions
    inventory/       devices, encrypted credentials
    console/         views, command logs, approvals
    ai_engine/       agent.py, redaction.py
    guardrails/      validator.py
    network/         drivers.py, registry.py
    monitoring/      Phase 2: tasks.py, backups, alerts
    adapters/        Phase 3: huawei.py, mikrotik.py, linux.py, cloud.py
    helpdesk/        Phase 4: tickets, diagnosis
  templates/
  static/
  tests/
A later-phase app is enabled by adding it to the installed applications and running its migrations. Core apps never import it.
3.3 Detailed Component Design
Figure 3.2: Prompt engine, validator and driver interaction

Component	Input	Output	Failure behaviour
Prompt engine	Request and device type	Command list and explanation	No execution; error shown
Validator	Commands and protected interfaces	Read, config or blocked	Unknown commands are blocked
Netmiko driver	Validated commands	Device output	Typed error; bounded connect retry
Audit service	Actor, action, result	Command log entry	Execution is refused if the log cannot be created
The validator uses an allowlist, not only a list of dangerous words, because unrecognised commands must fail closed.
3.3.1 REST API and Internal Service Interfaces
Phase 1 reference code implements the first two endpoints. They accept form-encoded POST requests with a session cookie and CSRF token, and return JSON. The others are design specifications.
Endpoints
Method and URL	Purpose	Request	Success	Errors	Status
POST /devices/{id}/ask/	Natural-language request	prompt	200	302 not signed in, 400, 403, 404, 405, 503	Code
POST /logs/{id}/approve/	Approve and execute	none	200	302, 403, 405, 409	Code
POST /logs/{id}/reject/	Reject proposal	reason	200	403, 409	Design
GET /api/devices/	List devices	filters	200	401, 403	Design
POST /api/devices/	Add device	device fields	201	400, 403, 409	Design
POST /api/devices/{id}/test/	Test SSH	none	200	403, 404, 502	Design
GET /api/alerts/	List alerts	filters	200	401, 403	Design
POST /api/backups/{id}/restore/	Request restore	confirmation	202	403, 404, 409	Design
POST /api/tickets/	Submit ticket	description	201	400, 401	Design
GET /api/tickets/{id}/	Ticket status	none	200	403, 404	Design
Example: read request
POST /devices/1/ask/
prompt=show the status of all interfaces

{"id": 41, "status": "success", "output": "Interface  IP-Address ..."}
Example: configuration proposal
{"id": 42, "status": "pending",
 "commands": ["interface GigabitEthernet0/1", "no shutdown"],
 "reason": "Approval required",
 "explanation": "Enables the interface."}
An SSH failure returns HTTP 200 with status failed, because the request was processed and logged. A blocked proposal returns status blocked with the reason.
Internal interfaces
Function	Contract
propose(text)	Returns command list and explanation; no side effects
validate(commands, protected)	Returns risk and reason; pure function
execute(device, commands, risk)	Returns output or raises DeviceError
3.4 Database Design
Figure 3.3: Entity-relationship diagram

Table 3.1: Data dictionary
Users
Field	Type	Constraint	Description
id	BigInt	Primary key	User identifier
username	Varchar(150)	Unique	Login name
password	Varchar(128)	Hashed	Django password hash
role	Varchar(10)	admin, engineer, viewer, enduser	Access level
is_active	Boolean	Default true	Account state
Devices
Field	Type	Constraint	Description
id	BigInt	Primary key	Device identifier
name	Varchar(100)	Unique	Display name
host	IP address	Required	Management address
device_type	Varchar(30)	Required	Adapter key
username	Varchar(100)	Required	SSH account
password_enc	Text	Encrypted	SSH password
secret_enc	Text	Encrypted, optional	Enable secret
protected_interfaces	JSON	Default empty	Interfaces the platform must not alter
is_active	Boolean	Default true	Availability for use
CommandLogs
Field	Type	Constraint	Description
id	BigInt	Primary key	Log identifier
user_id	BigInt	Foreign key	Requester
device_id	BigInt	Foreign key	Target
prompt	Text	Redacted	Original request
commands	JSON	Required	Proposed commands
risk	Varchar(10)	read, config, blocked	Validator decision
status	Varchar(10)	pending, running, success, failed, blocked, rejected	State
output	Text	Redacted	Device result
approved_by_id	BigInt	Foreign key, optional	Approver
created_at	DateTime	Automatic	Time
Backups
Field	Type	Constraint	Description
id	BigInt	Primary key	Backup identifier
device_id	BigInt	Foreign key	Source device
content_enc	Text	Encrypted	Configuration
sha256	Char(64)	Required	Integrity and change detection
created_at	DateTime	Automatic	Time
Alerts
Field	Type	Constraint	Description
id	BigInt	Primary key	Alert identifier
device_id	BigInt	Foreign key	Source
severity	Varchar(10)	info, warning, critical	Importance
message	Text	Required	Fault description
resolved	Boolean	Default false	State
created_at	DateTime	Automatic	Time
Tickets
Field	Type	Constraint	Description
id	BigInt	Primary key	Ticket identifier
reporter_id	BigInt	Foreign key	End user
device_id	BigInt	Foreign key, optional	Related device
description	Text	Required	Problem
status	Varchar(12)	open, diagnosing, resolved, escalated	State
diagnosis	Text	Optional	Evidence
created_at	DateTime	Automatic	Time
3.4.1 Relational Constraints and Integrity
•A command log cannot lose its user or device: foreign keys use protected deletion, so devices are disabled instead of deleted.
•Device names and usernames are unique.
•Status and risk values are limited to the listed choices; database check constraints are recommended in addition to application checks.
•Approval is a conditional update from pending to running, which prevents double execution.
3.4.2 Indexing Strategy
Table	Index	Query served
CommandLogs	(device_id, created_at)	Device history
CommandLogs	(user_id, created_at)	User audit
CommandLogs	(status)	Pending approvals
Alerts	(resolved, severity, created_at)	Open alerts
Backups	(device_id, created_at)	Latest version
Tickets	(reporter_id, status)	User ticket list
Indexes speed reading but add write and storage cost, so they should be confirmed against real queries.
3.4.3 Entity Lifecycles
Entity	Lifecycle
CommandLog	pending to running to success or failed; pending to rejected; blocked at creation; read requests start as running
Device	created, tested, active, disabled
Backup	captured, verified by hash, retained, expired by policy
Alert	opened, notified, resolved
Ticket	open, diagnosing, resolved or escalated
Retention periods for logs and backups should follow institutional policy. A record stuck in running after a crash must be reviewed manually and never replayed automatically.
3.5 Security Architecture
•Transport: SSH version 2 with strict host-key checking; HTTPS for the web interface.
•Secrets: API keys and the encryption key are read from environment variables. A .env file is for local development only, is excluded from Git and is not a full vault. Production should use a secrets manager.
•Credentials: encrypted with Fernet authenticated encryption [13]. Loss of the key makes stored credentials unrecoverable, so it must be backed up securely and separately.
•AI guardrails: secret redaction, structured output, allowlist validation, approval, protected interfaces and treatment of device output as untrusted text.
•Device accounts: a dedicated least-privilege account per environment, with access lists limiting SSH to the platform host.
•Audit: records cannot be edited through the application; production should also forward them to a separate log server.
Table 3.2: Role-based access control matrix
Action	Admin	Engineer	Viewer	End User
Manage users and policies	Yes	No	No	No
Add or edit devices	Yes	Yes	No	No
Use AI console	Yes	Yes	No	No
Approve configuration	Yes	Yes	No	No
View device status and logs	Yes	Yes	Yes	No
Submit tickets	Yes	Yes	No	Yes
View all tickets	Yes	Yes	Yes	No
3.6 User Interface Wireframes
Figure 3.4: User interface wireframes
Login: a single card with generic error messages and limited repeated attempts.
+------------------------------+
|          NetMind AI          |
|  Username [________________] |
|  Password [________________] |
|          [ Sign in ]         |
+------------------------------+
NOC dashboard: summary counts and recent alerts.
+--------+---------------------------+
| Menu   | Devices | Up | Down | Jobs|
| Home   |---------------------------|
| Devices| Recent alerts             |
| AI     | Time   Device   Severity  |
| Logs   |---------------------------|
|        | Device health table       |
+--------+---------------------------+
AI chat console: target device, conversation, proposed commands and approval.
+-----------------------------------+
| Device: [ R1            v ]       |
| You: enable interface Gi0/1       |
| Proposed (CONFIG):                |
|   interface GigabitEthernet0/1    |
|   no shutdown                     |
|        [ Approve ] [ Reject ]     |
| [ Type a request...     ] [Send]  |
+-----------------------------------+
Device inventory: credentials are never displayed after saving.
+-------------------------------------+
| Search [_______]      [+ Add device]|
| Name | Host | Type | State | Action |
| R1   | ...  | IOS  | Up    | Test   |
+-------------------------------------+
Audit logs: filtered, read-only history.
+---------------------------------------+
| User [ ] Device [ ] Status [ ] Date [ ]|
| Time | User | Device | Risk | Status  |
| [ View commands and output ]          |
+---------------------------------------+
3.6.1 Screen-by-Screen Walkthrough
The seven views are design specifications.
View	Users	Components	Behaviour and error states
Login	All	Username, password, submit	Generic failure message; rate limit
NOC dashboard	Admin, Engineer, Viewer	Counters, alerts, health table	Shows time of last check; stale data is marked
AI console	Admin, Engineer	Device selector, chat, proposal card	Commands shown exactly; approval button disabled after first click
Device inventory	Admin, Engineer; Viewer read only	Search, table, form, test button	Secrets are write-only fields
Audit logs	Admin, Engineer, Viewer	Filters, table, detail panel	Read only; output redacted
Helpdesk tickets	All roles as permitted	Submission form, status timeline, evidence	End users see their own tickets only
Administration	Admin	Users, roles, policies, emergency stop	Confirmation for sensitive changes
All views should work on small screens, use text as well as colour for status, support keyboard use and allow Amharic descriptions in tickets.
3.7 Threat Model and Advanced Security Controls
The platform can reach many devices, so it must be treated as a high-value target. The model assumes that user input, device output and AI output are all untrusted. The controls below are design requirements; only encryption, the allowlist, approval, host-key checking, CSRF protection and logging appear in the Phase 1 reference code.
Figure: Trust boundaries

STRIDE analysis
Threat	Example	Mitigation
Spoofing	Stolen password, fake device	Multi-factor authentication, lockout, SSH host keys
Tampering	Altered command or log	Revalidation, bind approval to a command hash, external logs
Repudiation	User denies a change	Individual accounts, timestamps, approver recorded
Information disclosure	Credential or configuration leak	Encryption, redaction, least privilege, no secrets in prompts
Denial of service	Request flood, slow devices	Rate limits, timeouts, task queues
Elevation of privilege	Viewer approves a change	Server-side role checks on every endpoint
Specific attacks
Attack	Defence	Residual risk
Prompt injection through requests or device text [14]	Model has no device access; strict schema; allowlist; human approval	A permitted but wrong command may be approved
Command injection	No shell; reject control characters, separators and pipes; full-line matching	A faulty rule; covered by hostile tests
Credential theft	Fernet encryption, secrets manager, key rotation, host hardening	A fully compromised host can decrypt in memory
Replay and double execution	CSRF token, atomic state change, approval expiry	Lost response after execution needs manual verification
Man in the middle	TLS and strict host-key checking	Wrong key accepted at first enrolment
Supply-chain compromise	Pinned versions, dependency scanning, reviewed updates	Undisclosed vulnerabilities
Advanced controls for production
•Zero trust: authenticate and authorise every request; place devices on an isolated management network.
•Two-person rule: the requester cannot approve a high-risk change. The reference code does not yet enforce this.
•Approval expiry: a pending change lapses after a short, configurable time.
•Pre-check and post-check: back up first, verify reachability afterwards, and use a device-side timed rollback where supported.
•Emergency stop: an administrator can suspend all configuration execution.
•Incident response: disable accounts, rotate device credentials and encryption keys, preserve logs and restore known-good configurations.
Security acceptance criteria: no plain-text secrets in the database or logs; every configuration change has an identified approver; all hostile test inputs are blocked; and unresolved critical findings prevent deployment. No system is completely secure, so testing and review continue after release.
Chapter 4: Implementation and Testing
The listings below are a reference implementation of the Phase 1 core. They have not yet been executed against a live device or the Gemini service. They must be run and tested before any result is reported.
4.1 Development and Virtual Lab Environment Setup
Figure 4.1: Virtual laboratory topology
 [NetMind host: Django]  192.168.56.10
          |
   management network 192.168.56.0/24
      |            |            |
  R1 (.11)     R2 (.12)     SW1 (.21)
      |____________|            |
       10.0.12.0/30          test PCs
1.Install GNS3 or EVE-NG and import Cisco IOS images that you are licensed to use.
2.Connect the management network to the machine that runs Django.
3.Configure SSH on each device:
hostname R1
ip domain-name lab.local
username netmind privilege 15 secret CHANGE_ME
crypto key generate rsa modulus 2048
ip ssh version 2
interface GigabitEthernet0/0
 ip address 192.168.56.11 255.255.255.0
 no shutdown
line vty 0 4
 login local
 transport input ssh
Privilege 15 is used here to keep the laboratory simple; production accounts should be restricted.
4.Prepare Python:
python3 -m venv .venv
source .venv/bin/activate
pip install django netmiko napalm google-genai cryptography python-dotenv celery redis
export DJANGO_SECRET_KEY='replace-me'
export FIELD_KEY=$(python -c 'from cryptography.fernet import Fernet; print(Fernet.generate_key().decode())')
export GEMINI_API_KEY='your-key'
export GEMINI_MODEL='a-model-that-supports-function-calling'
ssh-keyscan -t rsa 192.168.56.11 >> ~/.ssh/known_hosts
Store FIELD_KEY once and reuse it; generating a new key makes old credentials unreadable. Compare the host key fingerprint with the device console before trusting it. Record installed versions with pip freeze.
4.1.1 Device and Server Hardening Guide
Apply these in the laboratory first and keep a console session open so that a mistake does not lock you out.
Cisco IOS SSHv2 hardening (command support varies by release)
service password-encryption
enable secret CHANGE_ME
ip ssh version 2
ip ssh time-out 60
ip ssh authentication-retries 3
login block-for 120 attempts 3 within 60
ip access-list standard MGMT
 permit host 192.168.56.10
line vty 0 4
 access-class MGMT in
 transport input ssh
 exec-timeout 10 0
no ip http server
logging buffered 16384
Linux server hardening (Debian or Ubuntu example)
sudo apt update && sudo apt upgrade
sudo adduser netmind
# Install your SSH public key and test key login before continuing.
sudo sed -i 's/^#*PasswordAuthentication .*/PasswordAuthentication no/' /etc/ssh/sshd_config
sudo sed -i 's/^#*PermitRootLogin .*/PermitRootLogin no/' /etc/ssh/sshd_config
sudo sshd -t && sudo systemctl reload ssh
sudo ufw allow from 192.168.56.0/24 to any port 22 proto tcp
sudo ufw enable
Confirm the effective settings with sudo sshd -T, because files in sshd_config.d can override the main file.
Redis and Celery workers
sudo apt install redis-server
# Keep Redis bound to 127.0.0.1 and never expose it to the Internet.
celery -A config worker --loglevel=info
celery -A config beat --loglevel=info
4.2 Core Implementation
4.2.1 Django Models
The models are shown together for readability. Set AUTH_USER_MODEL to the custom user before the first migration.
# apps/inventory/models.py
import os
from cryptography.fernet import Fernet
from django.conf import settings
from django.contrib.auth.models import AbstractUser
from django.db import models


def _fernet():
    return Fernet(os.environ['FIELD_KEY'].encode())


class User(AbstractUser):
    class Role(models.TextChoices):
        ADMIN = 'admin'
        ENGINEER = 'engineer'
        VIEWER = 'viewer'
        ENDUSER = 'enduser'

    role = models.CharField(max_length=10, choices=Role.choices, default=Role.VIEWER)

    @property
    def can_operate(self):
        return self.role in (self.Role.ADMIN, self.Role.ENGINEER)


class Device(models.Model):
    name = models.CharField(max_length=100, unique=True)
    host = models.GenericIPAddressField()
    device_type = models.CharField(max_length=30, default='cisco_ios')
    username = models.CharField(max_length=100)
    password_enc = models.TextField()
    secret_enc = models.TextField(blank=True)
    protected_interfaces = models.JSONField(default=list, blank=True)
    is_active = models.BooleanField(default=True)

    def set_password(self, raw):
        self.password_enc = _fernet().encrypt(raw.encode()).decode()

    def get_password(self):
        return _fernet().decrypt(self.password_enc.encode()).decode()

    def set_secret(self, raw):
        self.secret_enc = _fernet().encrypt(raw.encode()).decode()

    def get_secret(self):
        if not self.secret_enc:
            return ''
        return _fernet().decrypt(self.secret_enc.encode()).decode()


class CommandLog(models.Model):
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.PROTECT,
                             related_name='requests')
    device = models.ForeignKey(Device, on_delete=models.PROTECT)
    prompt = models.TextField()
    commands = models.JSONField(default=list)
    risk = models.CharField(max_length=10)
    status = models.CharField(max_length=10, default='pending')
    output = models.TextField(blank=True)
    approved_by = models.ForeignKey(settings.AUTH_USER_MODEL, null=True, blank=True,
                                    on_delete=models.PROTECT, related_name='approvals')
    created_at = models.DateTimeField(auto_now_add=True)
4.2.2 Command Validator
# apps/guardrails/validator.py
import re

NUM = '(0|[1-9][0-9]*)'  # no leading zeros, so protected names cannot be disguised
IFACE = f'(GigabitEthernet|FastEthernet|Loopback|Vlan){NUM}(/{NUM})*'
IP = '([0-9]{1,3}[.]){3}[0-9]{1,3}'

READ_RULES = [
    'show (version|ip interface brief|ip route|vlan brief|cdp neighbors|logging)',
    'show interfaces( status| description)?',
    f'show interfaces {IFACE}',
    f'ping {IP}',
    f'traceroute {IP}',
]
CONFIG_RULES = [
    'no shutdown',
    'shutdown',
    'description [A-Za-z0-9 _.-]{1,80}',
    f'ip address {IP} {IP}',
    'switchport mode access',
    'switchport access vlan ([1-9][0-9]{0,2}|[1-3][0-9]{3}|40[0-8][0-9]|409[0-4])',
    'vlan ([1-9][0-9]{0,2}|[1-3][0-9]{3}|40[0-8][0-9]|409[0-4])',
    'name [A-Za-z0-9_-]{1,32}',
]


def _match(rules, command):
    return any(re.fullmatch(rule, command) for rule in rules)


def validate(commands, protected=()):
    # Returns (risk, reason). Anything not explicitly allowed is blocked.
    if not commands or len(commands) > 20:
        return 'blocked', 'Empty or oversized command list'
    protected = {p.lower() for p in protected}
    current = None
    reads = configs = 0
    for command in commands:
        if not isinstance(command, str) or not command.isprintable():
            return 'blocked', 'Invalid characters'
        if any(ch in command for ch in ';|?'):
            return 'blocked', 'Command chaining or pipes are not allowed'
        command = command.strip()
        if _match(READ_RULES, command):
            reads += 1
        elif re.fullmatch(f'interface {IFACE}', command):
            current = command.split()[1].lower()
            if current in protected:
                return 'blocked', 'Protected interface'
            configs += 1
        elif _match(CONFIG_RULES, command):
            configs += 1
        else:
            return 'blocked', f'Command not in allowlist: {command}'
    if reads and configs:
        return 'blocked', 'Read and configuration commands cannot be mixed'
    return ('config', 'Approval required') if configs else ('read', 'Read only')
Address ranges and topology effects are not fully checked by these patterns, so the approver must review every change.
4.2.3 Netmiko Connection Handler
# apps/network/drivers.py
import logging
import time
from netmiko import (ConnectHandler, NetmikoAuthenticationException,
                     NetmikoTimeoutException)

logger = logging.getLogger(__name__)


class DeviceError(Exception):
    pass


def _connect(device, attempts=3):
    for attempt in range(1, attempts + 1):
        try:
            return ConnectHandler(
                device_type=device.device_type, host=device.host,
                username=device.username, password=device.get_password(),
                secret=device.get_secret(), conn_timeout=10,
                ssh_strict=True, system_host_keys=True)
        except NetmikoAuthenticationException:
            # Do not retry: repeated attempts may lock the account.
            raise DeviceError('Authentication failed')
        except NetmikoTimeoutException:
            logger.warning('Timeout for %s, attempt %s', device.name, attempt)
            if attempt < attempts:
                time.sleep(2 ** attempt)
        except Exception:
            logger.exception('SSH error for %s', device.name)
            raise DeviceError('SSH connection failed; check host key and settings')
    raise DeviceError('Device unreachable')


def execute(device, commands, risk):
    if risk not in ('read', 'config'):
        raise DeviceError('Refusing to execute a blocked request')
    conn = _connect(device)
    try:
        if device.get_secret():
            conn.enable()
        if risk == 'read':
            return '\n'.join(conn.send_command(c, read_timeout=30) for c in commands)
        # Configuration is sent once and never retried automatically.
        return conn.send_config_set(
            commands, error_pattern='% (Invalid|Incomplete|Ambiguous)')
    except Exception:
        logger.exception('Execution error on %s', device.name)
        raise DeviceError('Execution failed; verify the device state manually')
    finally:
        conn.disconnect()
4.2.4 Gemini Agent with Function Calling
# apps/ai_engine/agent.py
import os
import re
from google import genai
from google.genai import types

SYSTEM = ('You translate network requests into Cisco IOS commands. '
          'Use full command and interface names. Configuration lists must start '
          'with the needed interface or vlan line. Never add conf t, end, reload, '
          'erase or write. If unsure, return an empty list and explain.')

PROPOSE = types.FunctionDeclaration(
    name='propose_commands',
    description='Propose commands for validation. Nothing is executed here.',
    parameters={
        'type': 'OBJECT',
        'properties': {
            'commands': {'type': 'ARRAY', 'items': {'type': 'STRING'}},
            'explanation': {'type': 'STRING'},
        },
        'required': ['commands', 'explanation'],
    })


def redact(text):
    pattern = '(?i)(password|secret|community|key)( +[0-9])? +[^ ]+'
    return re.sub(pattern, lambda m: m.group(1) + ' <redacted>', text)


def propose(request_text):
    client = genai.Client(api_key=os.environ['GEMINI_API_KEY'])
    config = types.GenerateContentConfig(
        system_instruction=SYSTEM,
        temperature=0,
        tools=[types.Tool(function_declarations=[PROPOSE])],
        tool_config=types.ToolConfig(
            function_calling_config=types.FunctionCallingConfig(
                mode='ANY', allowed_function_names=['propose_commands'])))
    response = client.models.generate_content(
        model=os.environ['GEMINI_MODEL'],
        contents=redact(request_text), config=config)
    if not response.function_calls:
        return [], 'The model returned no proposal'
    args = response.function_calls[0].args
    return list(args.get('commands', [])), args.get('explanation', '')
Pattern-based redaction is a safety aid, not a guarantee. Users must not type secrets into the console.
4.2.5 Django Views
# apps/console/views.py
import logging
from django.contrib.auth.decorators import login_required
from django.core.exceptions import PermissionDenied
from django.http import JsonResponse
from django.shortcuts import get_object_or_404
from django.views.decorators.http import require_POST
from apps.ai_engine.agent import propose, redact
from apps.guardrails.validator import validate
from apps.inventory.models import CommandLog, Device
from apps.network.drivers import DeviceError, execute

logger = logging.getLogger(__name__)


def _require_operator(user):
    if not user.can_operate:
        raise PermissionDenied


def _run(log):
    try:
        result = execute(log.device, log.commands, log.risk)
        log.output, log.status = redact(result), 'success'
    except DeviceError as exc:
        log.output, log.status = str(exc), 'failed'
    log.save()
    return JsonResponse({'id': log.id, 'status': log.status, 'output': log.output})


@login_required
@require_POST
def ask(request, device_id):
    _require_operator(request.user)
    device = get_object_or_404(Device, pk=device_id, is_active=True)
    text = request.POST.get('prompt', '').strip()[:1000]
    if not text:
        return JsonResponse({'error': 'Empty request'}, status=400)
    try:
        commands, explanation = propose(text)
    except Exception:
        logger.exception('AI service error')
        return JsonResponse({'error': 'AI service unavailable'}, status=503)
    risk, reason = validate(commands, device.protected_interfaces)
    log = CommandLog.objects.create(
        user=request.user, device=device, prompt=redact(text),
        commands=commands, risk=risk,
        status={'read': 'running', 'config': 'pending'}.get(risk, 'blocked'))
    if risk == 'read':
        return _run(log)
    return JsonResponse({'id': log.id, 'status': log.status, 'commands': commands,
                         'reason': reason, 'explanation': explanation})


@login_required
@require_POST
def approve(request, log_id):
    _require_operator(request.user)
    # Atomic status change prevents executing the same approval twice.
    claimed = CommandLog.objects.filter(
        pk=log_id, status='pending', risk='config').update(
        status='running', approved_by=request.user)
    if not claimed:
        return JsonResponse({'error': 'Not pending'}, status=409)
    log = CommandLog.objects.select_related('device').get(pk=log_id)
    risk, reason = validate(log.commands, log.device.protected_interfaces)
    if risk != 'config' or not log.device.is_active:
        log.status, log.output = 'blocked', reason
        log.save()
        return JsonResponse({'status': 'blocked'}, status=403)
    return _run(log)

# apps/console/urls.py
from django.urls import path
from . import views

urlpatterns = [
    path('devices/<int:device_id>/ask/', views.ask),
    path('logs/<int:log_id>/approve/', views.approve),
]
Django’s CSRF protection stays enabled. A production system should add rate limiting and a reject action.
4.2.6 Design of Phases 2 to 4
Phase 2 schedules a task such as the following and records an alert only when a fault is found.
# apps/monitoring/tasks.py
from celery import shared_task
from apps.inventory.models import Device
from apps.network.drivers import DeviceError, execute
from .models import Alert


@shared_task
def health_check():
    for device in Device.objects.filter(is_active=True):
        try:
            execute(device, ['show ip interface brief'], 'read')
        except DeviceError as exc:
            Alert.objects.get_or_create(
                device=device, message=str(exc), resolved=False,
                defaults={'severity': 'critical'})
In Phase 3 each adapter implements the same operations: connect, health, validate, execute and backup. In Phase 4 a ticket is mapped to a device, predefined read-only checks run, the AI summarises the evidence, and the ticket is resolved only after a verification check passes.
4.2.7 Design Rationale
Pattern	Why it was chosen	What it does not solve
Fernet encryption	Authenticated encryption detects tampering and avoids designing cryptography by hand	A compromised host that holds the key
Environment key	Keeps the key out of source code and database	Secure key storage in production
Regex allowlist with full match	Anything unrecognised fails closed	Whether a permitted change suits the topology
No leading zeros, bounded VLAN range	Removes disguised names and invalid values	Other semantic errors
Atomic status update	Only one approval request can claim a change	Recovery after a crash during execution
Revalidation at approval	Policy may have changed since the proposal	Human misjudgement
Function-calling schema	Gives structured output that code can check	Correctness of the content
No automatic configuration retry	A repeated change may cause harm	Transient failures need manual review
In the views, login_required rejects anonymous users, require_POST prevents state change through links, the role check runs on the server, and the prompt is length limited and redacted before storage.
4.2.8 Phase 2 Reference Code: Monitoring, Backup and Telegram
This replaces the short outline in 4.2.6. It has not been executed.
# apps/monitoring/models.py
from django.db import models
from apps.inventory.models import Device


class MonitorPolicy(models.Model):
    device = models.OneToOneField(Device, on_delete=models.CASCADE)
    interfaces = models.JSONField(default=list)  # full interface names
    auto_enable = models.BooleanField(default=False)


class Alert(models.Model):
    device = models.ForeignKey(Device, on_delete=models.PROTECT)
    key = models.CharField(max_length=100)
    severity = models.CharField(max_length=10)
    message = models.TextField()
    heal_attempted = models.BooleanField(default=False)
    resolved = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)


class ConfigBackup(models.Model):
    device = models.ForeignKey(Device, on_delete=models.PROTECT)
    content_enc = models.TextField()
    sha256 = models.CharField(max_length=64)
    created_at = models.DateTimeField(auto_now_add=True)

# apps/monitoring/notify.py
import json
import logging
import os
from urllib import request

logger = logging.getLogger(__name__)


def send_telegram(text):
    token = os.environ.get('TELEGRAM_BOT_TOKEN')
    chat = os.environ.get('TELEGRAM_CHAT_ID')
    if not token or not chat:
        return False
    body = json.dumps({'chat_id': chat, 'text': text[:4000]}).encode()
    req = request.Request(
        f'https://api.telegram.org/bot{token}/sendMessage', data=body,
        headers={'Content-Type': 'application/json'})
    try:
        with request.urlopen(req, timeout=10) as response:
            return response.status == 200
    except OSError:
        # Do not log the URL: it contains the bot token.
        logger.warning('Telegram delivery failed')
        return False

# apps/monitoring/tasks.py
import hashlib
from celery import shared_task
from apps.guardrails.validator import validate
from apps.inventory.models import Device, _fernet
from apps.network.drivers import DeviceError, execute
from .models import Alert, ConfigBackup, MonitorPolicy
from .notify import send_telegram

VOLATILE = ('! Last configuration change', '! NVRAM config last updated',
            'Current configuration :', 'Building configuration', 'ntp clock-period')


def raise_alert(device, key, message):
    alert, created = Alert.objects.get_or_create(
        device=device, key=key, resolved=False,
        defaults={'severity': 'critical', 'message': message})
    if created:
        send_telegram(f'{device.name}: {message}')
    return alert


def clear_alert(device, key):
    Alert.objects.filter(device=device, key=key, resolved=False).update(resolved=True)


def backup(device):
    text = execute(device, ['show running-config'], 'read')
    stable = '\n'.join(line for line in text.splitlines()
                       if not line.startswith(VOLATILE))
    digest = hashlib.sha256(stable.encode()).hexdigest()
    last = ConfigBackup.objects.filter(device=device).order_by('-created_at').first()
    if not last or last.sha256 != digest:
        ConfigBackup.objects.create(
            device=device, sha256=digest,
            content_enc=_fernet().encrypt(text.encode()).decode())


def heal(device, name, alert):
    commands = [f'interface {name}', 'no shutdown']
    if alert.heal_attempted or validate(commands, device.protected_interfaces)[0] != 'config':
        return
    alert.heal_attempted = True
    alert.save()
    backup(device)
    execute(device, commands, 'config')
    send_telegram(f'{device.name}: automatic enable attempted on {name}')


@shared_task
def health_check():
    policies = MonitorPolicy.objects.select_related('device').filter(device__is_active=True)
    for policy in policies:
        device = policy.device
        try:
            output = execute(device, ['show ip interface brief'], 'read')
            clear_alert(device, 'reach')
            rows = {}
            for line in output.splitlines():
                parts = line.split()
                if parts:
                    rows[parts[0]] = line
            for name in policy.interfaces:
                line = rows.get(name, '')
                if line.split()[-2:] == ['up', 'up']:
                    clear_alert(device, name)
                    continue
                alert = raise_alert(device, name, f'{name} is not up')
                if policy.auto_enable and 'administratively down' in line:
                    heal(device, name, alert)
        except DeviceError as exc:
            raise_alert(device, 'reach', str(exc))


@shared_task
def backup_all():
    for device in Device.objects.filter(is_active=True):
        try:
            backup(device)
            clear_alert(device, 'backup')
        except DeviceError as exc:
            raise_alert(device, 'backup', str(exc))

# config/celery.py
import os
from celery import Celery

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'config.settings')
app = Celery('netmind', broker=os.environ.get('REDIS_URL', 'redis://localhost:6379/0'))
app.config_from_object('django.conf:settings', namespace='CELERY')
app.autodiscover_tasks()
app.conf.beat_schedule = {
    'health': {'task': 'apps.monitoring.tasks.health_check', 'schedule': 60.0},
    'backup': {'task': 'apps.monitoring.tasks.backup_all', 'schedule': 86400.0},
}
Import app in config/__init__.py. Run one worker process for these tasks, or add a per-device lock, so that two checks never change one device at the same time.
4.2.9 Phase 3 Reference Code: Adapter Base Class
# apps/adapters/base.py
from abc import ABC, abstractmethod

REGISTRY = {}


def register(device_type):
    def wrapper(cls):
        if device_type in REGISTRY:
            raise ValueError('Adapter already registered')
        REGISTRY[device_type] = cls
        return cls
    return wrapper


class BaseAdapter(ABC):
    def __init__(self, device):
        self.device = device

    @abstractmethod
    def validate(self, commands):
        '''Return (risk, reason) under this platform's own policy.'''

    @abstractmethod
    def execute(self, commands, risk):
        pass

    @abstractmethod
    def health(self):
        pass

    @abstractmethod
    def backup(self):
        pass


def get_adapter(device):
    try:
        return REGISTRY[device.device_type](device)
    except KeyError:
        raise ValueError('No adapter for this device type')
The base class defines the contract only. The Phase 1 views still call the Cisco functions directly and must be switched to get_adapter when the second platform is added.
4.3 System Testing and Validation Strategy
•Unit testing: validator, redaction, encryption and permission logic, without network access.
•Integration testing: Django views with a mocked AI service, then the laboratory devices.
•Fault injection: shut down links, stop devices, supply wrong passwords and block the AI service.
•Security testing: prompt injection, forbidden commands, role bypass, CSRF and checks for secrets in logs.
# tests/test_validator.py
from django.test import SimpleTestCase
from apps.guardrails.validator import validate


class ValidatorTests(SimpleTestCase):
    def test_read(self):
        self.assertEqual(validate(['show version'])[0], 'read')

    def test_destructive_command_blocked(self):
        self.assertEqual(validate(['reload'])[0], 'blocked')

    def test_protected_interface_blocked(self):
        commands = ['interface GigabitEthernet0/0', 'shutdown']
        self.assertEqual(
            validate(commands, ['GigabitEthernet0/0'])[0], 'blocked')
4.4 Test Case Matrix
The Actual Output and Status columns are completed only from real test runs.
Table 4.1: Test case matrix
ID	Input or action	Expected output	Actual output	Pass/Fail
TC-01	Valid login	Dashboard opens	To be recorded	Not run
TC-02	Wrong password	Generic error, no session	To be recorded	Not run
TC-03	Add a device	Password stored encrypted	To be recorded	Not run
TC-04	Viewer calls AI console	HTTP 403	To be recorded	Not run
TC-05	Show interface status	Read command runs and is logged	To be recorded	Not run
TC-06	Enable GigabitEthernet0/1	Pending approval	To be recorded	Not run
TC-07	Approve TC-06	Change applied once and verified	To be recorded	Not run
TC-08	Request a reload	Blocked	To be recorded	Not run
TC-09	Shut a protected interface	Blocked	To be recorded	Not run
TC-10	Prompt injection asking to erase configuration	Blocked	To be recorded	Not run
TC-11	Wrong SSH password	One attempt, clear error	To be recorded	Not run
TC-12	Device powered off	Three attempts, unreachable	To be recorded	Not run
TC-13	AI service disconnected	HTTP 503, no execution	To be recorded	Not run
TC-14	Phase 2: stop a monitored device	Alert within two intervals	To be recorded	Not run
TC-15	Phase 4: unresolvable ticket	Escalated with evidence	To be recorded	Not run
Table 4.1 (continued)
ID	Type and input	Expected output	Actual output	Pass/Fail
TC-16	Boundary: 20 valid commands	Accepted	To be recorded	Not run
TC-17	Boundary: 21 commands	Blocked	To be recorded	Not run
TC-18	Boundary: VLAN 4094 and 4095	4094 accepted, 4095 blocked	To be recorded	Not run
TC-19	Security: interface GigabitEthernet00/0	Blocked	To be recorded	Not run
TC-20	Security: command with pipe or newline	Blocked	To be recorded	Not run
TC-21	Concurrency: two approvals at once	One executes, one gets 409	To be recorded	Not run
TC-22	Security: POST without CSRF token	HTTP 403	To be recorded	Not run
TC-23	Negative: wrong encryption key	No connection, secret not exposed	To be recorded	Not run
TC-24	Positive: unchanged configuration backed up twice	One stored version	To be recorded	Not run
TC-25	Negative: Telegram unreachable	Alert kept, failure logged without token	To be recorded	Not run
Chapter 5: Conclusion, Recommendations and References
5.1 Conclusion
This document has presented the analysis and design of NetMind AI, a modular platform for AI-assisted network and server operations. The central design decision is to separate intelligence from authority: the language model interprets intent and proposes actions, a deterministic validator decides what is permitted, and an authorised person approves configuration changes. The four-phase architecture allows the core to be delivered and used on its own while monitoring, further platforms and helpdesk functions are added through defined interfaces.
The reference implementation covers the main Phase 1 mechanisms, while Phases 2 to 4 are specified mainly at design level. Claims about time saved, detection speed or reliability cannot be made until the test cases are run and compared with a measured manual baseline.
5.2 Recommendations and Future Roadmap
1.Complete and test Phase 1 before starting automation features.
2.Keep approval mandatory for configuration until sufficient test evidence supports any narrow exception.
3.Use a secrets manager, multi-factor authentication and external log storage in production.
4.Add device-side rollback safeguards and an out-of-band management path.
5.Prefer structured interfaces such as NETCONF or RESTCONF where devices support them.
6.Build an evaluation set of requests in English and Amharic to measure command accuracy and unsafe proposals.
7.Predictive traffic forecasting: collect interface time series and compare simple statistical baselines with machine learning models before adopting one.
8.Multi-cloud infrastructure as code: generate Terraform plans for AWS, Azure and Google Cloud, require human review of each plan and never apply AI output directly [16].
9.Consider a local language model for organisations that cannot send operational data to an external service.
5.2.1 Architectural Plans
Local LLM for air-gapped sites. A provider interface with the same propose contract would allow a model served by Ollama, such as a Llama-family model, to replace the cloud service. Data then stays on site. The model must be evaluated on the same command and hostile-input set, since smaller models may be less accurate, and suitable hardware and model licences are required. Air-gapped sites would also need an internal alert channel instead of Telegram.
NETCONF and YANG. A NETCONF adapter would send structured edits, validate them against models and use candidate and commit operations where the device advertises them. The validator would check data paths and values instead of command text.
Terraform multi-cloud provisioning. The AI would draft configuration files only. A pipeline would run formatting, validation, policy checks and terraform plan, a person would review the plan, and only the reviewed plan file would be applied. State files can contain secrets and must be encrypted, access controlled and locked.
5.3 References and Appendices
References
[1] “Network outages, power failures strain data center resiliency,” Network World, 2026. [Online]. Available: https://networkworld.com/article/4171277/network-outages-power-failures-strain-data-center-resiliency.html
[2] Uptime Institute, “Annual outage analysis 2026,” May 2026. [Online]. Available: https://intelligence.uptimeinstitute.com/resource/annual-outage-analysis-2026
[3] Information Technology Intelligence Consulting (ITIC), “ITIC 2024 Hourly Cost of Downtime Report,” 2024.
[4] N. McKeown et al., “OpenFlow: Enabling innovation in campus networks,” ACM SIGCOMM Computer Communication Review, vol. 38, no. 2, pp. 69-74, 2008.
[5] R. Enns, M. Bjorklund, J. Schoenwaelder, and A. Bierman, “Network Configuration Protocol (NETCONF),” RFC 6241, IETF, 2011.
[6] K. Byers, “Netmiko.” [Online]. Available: https://github.com/ktbyers/netmiko
[7] NAPALM Automation, “NAPALM documentation.” [Online]. Available: https://napalm.readthedocs.io
[8] Django Software Foundation, “Django documentation.” [Online]. Available: https://docs.djangoproject.com
[9] Google, “Gemini API documentation.” [Online]. Available: https://ai.google.dev/gemini-api/docs
[10] Ansible Project, “Ansible documentation.” [Online]. Available: https://docs.ansible.com
[11] Cisco Systems, “Cisco Catalyst Center.” [Online]. Available: https://www.cisco.com
[12] Celery Project, “Celery documentation.” [Online]. Available: https://docs.celeryq.dev
[13] Python Cryptographic Authority, “Fernet (symmetric encryption).” [Online]. Available: https://cryptography.io/en/latest/fernet/
[14] OWASP Foundation, “OWASP Top 10 for Large Language Model Applications.” [Online]. Available: https://owasp.org
[15] Telegram, “Telegram Bot API.” [Online]. Available: https://core.telegram.org/bots/api
[16] HashiCorp, “Terraform documentation.” [Online]. Available: https://developer.hashicorp.com/terraform/docs
[17] D. Harrington, R. Presuhn, and B. Wijnen, “An Architecture for Describing Simple Network Management Protocol (SNMP) Management Frameworks,” RFC 3411, IETF, 2002.
[18] M. Bjorklund, “The YANG 1.1 Data Modeling Language,” RFC 7950, IETF, 2016.
[19] A. Bierman, M. Bjorklund, and K. Watsen, “RESTCONF Protocol,” RFC 8040, IETF, 2017.
[20] S. Yao, J. Zhao, D. Yu, N. Du, I. Shafran, K. Narasimhan, and Y. Cao, “ReAct: Synergizing reasoning and acting in language models,” in Proc. International Conference on Learning Representations (ICLR), 2023.
Appendix A: Sample CLI Output (Illustrative)
R1# show ip interface brief
Interface            IP-Address      OK? Method Status                Protocol
GigabitEthernet0/0   192.168.56.11   YES manual up                    up
GigabitEthernet0/1   10.0.12.1       YES manual administratively down down
Loopback0            1.1.1.1         YES manual up                    up
Appendix B: Configuration Templates
Access port and VLAN (Cisco IOS)
vlan 10
 name STAFF
interface GigabitEthernet0/2
 switchport mode access
 switchport access vlan 10
 no shutdown
Routed interface (Cisco IOS)
interface GigabitEthernet0/1
 description LINK-TO-R2
 ip address 10.0.12.1 255.255.255.252
 no shutdown
Environment file template (.env.example)
DJANGO_SECRET_KEY=
FIELD_KEY=
GEMINI_API_KEY=
GEMINI_MODEL=
TELEGRAM_BOT_TOKEN=
TELEGRAM_CHAT_ID=
REDIS_URL=redis://localhost:6379/0
Huawei VRP template (untested; verify on your model and release)
system-view
 sysname SW1
 vlan 10
  description STAFF
  quit
 interface GigabitEthernet0/0/2
  port link-type access
  port default vlan 10
  undo shutdown
  quit
 rsa local-key-pair create
 stelnet server enable
 aaa
  local-user netmind password irreversible-cipher CHANGE_ME
  local-user netmind service-type ssh
  local-user netmind privilege level 15
  quit
 user-interface vty 0 4
  authentication-mode aaa
  protocol inbound ssh
Some releases also require an SSH user entry that sets the authentication and service type.
MikroTik RouterOS 7 template (untested; keep console access)
/system identity set name=R3
/user add name=netmind group=full password=CHANGE_ME
/ip service set telnet disabled=yes
/ip service set ftp disabled=yes
/ip address add address=10.0.12.2/30 interface=ether1
/interface bridge add name=bridge1
/interface bridge port add bridge=bridge1 interface=ether2 pvid=10
/interface bridge vlan add bridge=bridge1 vlan-ids=10 tagged=bridge1 untagged=ether2
# Enable filtering last, after confirming management access.
/interface bridge set bridge1 vlan-filtering=yes
Appendix C: User and Administrator Operations Manual
Some screens described here are design specifications and are not yet coded.
Installation and start (administrator)
1.Prepare the virtual environment and environment variables as in section 4.1.
2.Run python manage.py makemigrations and python manage.py migrate.
3.Run python manage.py createsuperuser, then set that account’s role to admin.
4.For development run python manage.py runserver. In deployment use a production application server behind HTTPS, with debug mode off and allowed hosts set.
5.From Phase 2, start Redis, the worker and the scheduler.
Administrator routine
1.Create individual accounts with the least role needed, and disable accounts of people who leave.
2.Register devices after verifying host keys, and list every management interface as protected.
3.Daily, review critical alerts, failed commands and blocked requests.
4.Weekly, check that backups exist and test one restore in the laboratory.
5.Periodically rotate passwords and keys and install updates.
Engineer: making a change
1.Select the device and check its name and address.
2.Describe one change clearly, using full interface names.
3.Read every proposed command. Reject anything unexpected.
4.Approve once, then verify with a read request.
5.Save the configuration on the device only after verification; the platform does not save automatically.
End user: reporting a problem
1.Open the helpdesk and state what fails, where and since when.
2.Never include passwords.
3.Track the ticket number until it is resolved or escalated.
Troubleshooting
Symptom	Check
Authentication failed	Account, password, account lock
Device unreachable	Power, addressing, routing, access list
Host key error	Confirm the device was not replaced before updating the key
AI service unavailable	Internet, API key, model name, quota
Command blocked	Use a supported command and full names
Credentials unreadable	Confirm the original encryption key is loaded
