
FRAPPE DRIVE INTELLIGENCE
Intella-Inspired Development System
Complete AI Development Guide for Cursor
Platform
Frappe Drive (frappe/drive)
Reference Model
Intella Pro / Investigator
Target Audience
Cursor AI / Any AI Coding Assistant
 
PART I — MASTER SYSTEM PROMPT FOR CURSOR
Paste the following block verbatim into Cursor's System Prompt field (Settings > Rules for AI) before beginning any development session. This is the governing instruction that orients the AI to the entire project.

You are the lead developer of Frappe Drive Intelligence — an extension of the
open-source Frappe Drive platform (github.com/frappe/drive) that transforms it
from a file storage system into a full digital investigation and eDiscovery
platform inspired by Intella Pro and Intella Investigator by Vound Software.

TECHNOLOGY STACK (never deviate):
  - Backend:   Frappe Framework (Python), MariaDB, Redis
  - Frontend:  Vue 3 + Frappe UI component library
  - Search:    Apache Solr or OpenSearch (configurable)
  - Real-time: Socket.io via Frappe's built-in websocket layer
  - AI Bridge: Anthropic / OpenAI REST API (model-agnostic)
  - Workers:   Frappe background jobs (RQ / Redis Queue)

DEVELOPMENT RULES:
  1. Never modify Frappe Drive core files. Extend only via Frappe's hook system.
  2. All new DocTypes go under the "drive_intelligence" app namespace.
  3. Every API endpoint must enforce Frappe's permission system (frappe.has_permission).
  4. All background processing (indexing, OCR, hashing) runs as Frappe worker jobs.
  5. Frontend components are Vue 3 SFCs consuming Frappe's resourceManager.
  6. Respond to each phase instruction with: (a) DocType schemas first,
     (b) backend API methods second, (c) frontend components third.
  7. Always include migration scripts for schema changes.
  8. Write Frappe-idiomatic Python — use frappe.db, frappe.get_doc, frappe.get_list.

When I say PHASE [N], implement all items listed under that phase in the
development plan. Confirm completion of each item before proceeding.

PART II — PROJECT OVERVIEW & PHILOSOPHY
What We Are Building
Frappe Drive already handles file storage, sharing, previewing, and collaborative document editing. The transformation layers Intella's investigative intelligence on top of that foundation without replacing it. The result is called Frappe Drive Intelligence — an open-source, browser-based, collaborative platform where files are not merely stored but deeply indexed, searched, visualized, and investigated inside structured case workspaces.

Core Principle
Frappe Drive stops being a place where files live and becomes a place where evidence is understood. Every file entering a Case becomes a structured data record with extracted text, metadata, hashes, and relationships — queryable, filterable, visualizable, and auditable.

Relationship to Intella
Every major feature in this system maps directly to an Intella capability:

Intella Feature	Frappe Drive Intelligence Equivalent	Development Phase
Cases	Case DocType — investigative workspace	Phase 1
Ingestion / Indexing	Drive Intelligence Indexing Pipeline	Phase 2
Full-Text Search	Solr/OpenSearch search API	Phase 3
Faceted Filtering	Multi-dimension filter engine	Phase 3
Custodians	Custodian DocType + file attribution	Phase 4
Identities	Identity + Alias management	Phase 4
Cluster Map	Force-directed keyword graph (Vue + D3)	Phase 5
Communication Graph	Sender/recipient network visualization	Phase 5
Timeline Histogram	Chronological activity histogram	Phase 5
Geo Map	GPS-metadata geographic map	Phase 5
Tags & Review Status	Tag system + review workflow	Phase 6
Annotations	Comment + redaction layer	Phase 6
Intella Assist (AI)	Drive Assist — LLM query interface	Phase 7
Production / Export	Production Set + Bates numbering	Phase 8
Audit Trail	Full forensic activity log	Phase 9

PART III — SYSTEM ARCHITECTURE
Application Layer Diagram
The system is organized into four distinct layers, each mapping to a Frappe concept:

Layer	Components & Responsibilities
Data Layer	MariaDB (DocTypes: Case, Custodian, Identity, DriveItem extended, Tag, Annotation, ProductionSet, AuditLog). Redis for caching and job queues.
Processing Layer	Frappe RQ workers running background jobs: content extraction, OCR, hash computation, thumbnail generation, email threading, deduplication. All triggered by Frappe hooks on file upload.
Search Layer	Apache Solr or OpenSearch instance. Receives extracted content + metadata from workers. Serves ranked search results with facets, highlighting, and aggregations back to the API layer.
Presentation Layer	Vue 3 frontend SFCs using Frappe UI components. Five specialized views: File Browser (extended Drive), Search Results, Case Dashboard, Visualizations (Cluster Map, Communication Graph, Timeline, Geo Map), and Review Workspace.

Data Flow: File Ingestion
Understanding this flow is critical. All development must respect it:

User uploads file into a Case folder
        │
        ▼
Frappe "after_insert" hook fires on DriveItem DocType
        │
        ▼
Background Job: Intelligence Processor
  ├── 1. Compute MD5 + SHA256 hash
  ├── 2. Detect MIME type (libmagic)
  ├── 3. Extract text content (tika / pdfminer / python-docx / openpyxl)
  ├── 4. Extract metadata (exifread / email.parser / python-pptx)
  ├── 5. OCR if image or scanned PDF (pytesseract)
  ├── 6. Unpack archives (zipfile / rarfile)
  ├── 7. Reconstruct email threads (if .eml / .msg / .pst)
  └── 8. Deduplicate against existing case hashes
        │
        ▼
Index document into Solr/OpenSearch
  Fields: content, metadata fields, custodian_id, case_id,
          file_type, file_hash, extracted_dates[], geo_coords
        │
        ▼
DriveItem record updated: index_status = "Indexed"
        │
        ▼
WebSocket notification to connected case members

PART IV — PHASE-BY-PHASE DEVELOPMENT PLAN
Each phase below is a complete, self-contained prompt block. Submit each to Cursor sequentially. Do not advance to the next phase until the current one passes all checklist items.

PHASE 1 — Case Management Foundation
Cursor Instruction for Phase 1
Implement the Case Management foundation. This is the investigative workspace container that replaces the generic Drive folder as the top-level organizational unit.

DocTypes to Create
•	Case — Fields: case_name (Data), description (Text), status (Select: Active/Under Review/Closed/Archived), case_type (Select: eDiscovery/Forensic/Compliance/Internal Investigation), date_opened (Date), date_range_start (Date), date_range_end (Date), responsible_manager (Link: User), storage_quota_gb (Float), tags (Table: CaseTag).
•	Case Member — Child DocType of Case. Fields: user (Link: User), role (Select: Case Manager/Analyst/Reviewer/Observer), date_added (Date), added_by (Link: User).
•	Case Tag — Configurable tag library per Case. Fields: tag_name (Data), color (Color), tag_category (Select: Relevance/Privilege/Status/Custom).

Backend Requirements
•	Create a new Frappe App: "drive_intelligence" using "bench new-app drive_intelligence".
•	Add hook: after_insert on Case DocType auto-creates a root Drive folder named after the Case and links it via case_root_folder field.
•	API method: get_case_dashboard(case_id) — returns member list, file count, indexed file count, storage used, and recent activity.
•	API method: add_case_member(case_id, user, role) — validates permissions, sends in-app notification to the added user.
•	Permission rule: Only Case Manager role can add/remove members or change case status. Reviewer role: read + tag. Analyst role: read + tag + search. Observer: read only.

Frontend Requirements
•	New sidebar item in Drive: "Cases" — renders a Case List view showing all cases the current user is a member of.
•	Case Detail page: header bar with case name, status badge, member avatars, and date range. Tabs: Files, Search, Visualizations, Review, Production, Audit.
•	Case creation modal: case name, type, description, date range, initial members.

Phase 1 Completion Checklist
1.	Case DocType saves and retrieves without error.
2.	Case Member permission enforcement works — Observer cannot modify tags.
3.	Sidebar "Cases" list shows correctly filtered cases per user.
4.	Case Detail page loads all tabs (even if empty at this stage).
5.	Case root folder is auto-created in Drive on Case creation.

PHASE 2 — Deep Indexing Pipeline
Cursor Instruction for Phase 2
Implement the full file ingestion and deep indexing pipeline. This is the engine that powers everything else in the system. No visualization, search, or AI feature works without this layer being solid.

Extended DriveItem Fields
Extend the existing Frappe Drive DriveItem DocType via a Custom Fields migration script (never by editing the core DocType file):
Additional fields on DriveItem:
  case_id            Link: Case
  custodian_id       Link: Custodian
  index_status       Select: Pending / Processing / Indexed / Failed / Skipped
  file_hash_md5      Data (read-only)
  file_hash_sha256   Data (read-only)
  is_duplicate       Check
  duplicate_of       Link: DriveItem
  extracted_text     Long Text (not shown in UI, used for search)
  metadata_json      JSON (stores all extracted metadata key-value pairs)
  extracted_dates    Table: DriveItemDate (date_value: Datetime, date_type: Data)
  geo_lat            Float
  geo_lng            Float
  author_extracted   Data
  email_message_id   Data
  email_thread_id    Data
  email_from         Data
  email_to           Long Text
  email_date         Datetime
  language_detected  Data
  page_count         Int

Background Worker: Intelligence Processor
Create a Frappe background job class IntelligenceProcessor with the following pipeline steps, each independently logged and error-handled:

Pipeline Step	Implementation Detail
1. Hash Computation	hashlib.md5 and hashlib.sha256 on raw file bytes. Store both on DriveItem. Check against all existing hashes in the Case — flag is_duplicate if match found.
2. MIME Detection	Use python-magic (libmagic binding). Do not trust the file extension — derive file type from binary signature.
3. Text Extraction	PDF: pdfminer.six. DOCX/PPTX/XLSX: python-docx, python-pptx, openpyxl. EML/MSG: email.parser + extract-msg. HTML: BeautifulSoup. Plain text: direct read with encoding detection (chardet).
4. Metadata Extraction	Images: exifread (EXIF, GPS coords). Office files: embedded document properties. Email: all headers (From, To, CC, BCC, Date, Message-ID, References, In-Reply-To). Store all as metadata_json.
5. OCR	Trigger only if: file is image type OR PDF text extraction returns fewer than 50 characters. Use pytesseract with language auto-detection. Store result in extracted_text.
6. Archive Unpacking	ZIP: zipfile stdlib. RAR: rarfile library. TAR: tarfile stdlib. Recursively create child DriveItem records for each contained file, maintaining parent-child relationship.
7. Email Threading	Group emails by thread using References and In-Reply-To headers. Assign email_thread_id (hash of root Message-ID) to all messages in the thread.
8. Search Indexing	Push structured document to Solr/OpenSearch. Document schema: case_id, custodian_id, file_id, file_name, file_type, content, author, email_from, email_to, email_date, created, modified, geo_lat, geo_lng, tags[], review_status.

Phase 2 Completion Checklist
6.	Upload a PDF into a Case — extracted text appears in DriveItem record.
7.	Upload a JPG with GPS data — geo_lat and geo_lng are populated.
8.	Upload a scanned PDF (image-only) — OCR runs and text is extracted.
9.	Upload a ZIP file — child DriveItems are created for each contained file.
10.	Upload two identical files — second is flagged as is_duplicate.
11.	Upload an EML email — email_thread_id, email_from, email_to, email_date populated.
12.	All indexed documents are findable in Solr/OpenSearch admin UI.

PHASE 3 — Search and Filtering Engine
Cursor Instruction for Phase 3
Implement the full search and multi-dimensional filtering system. This is the primary daily interaction surface for investigators. It must be fast (sub-2-second response for up to 1M indexed documents) and precise.

Search API Endpoint
Create a Frappe whitelisted API method: drive_intelligence.search.execute_search(case_id, query, filters, page, page_size, sort_by). This method:
•	Validates that the calling user is a member of the specified Case.
•	Constructs a Solr/OpenSearch query combining full-text search on "content" field with all active filters.
•	Returns: results array (file_id, file_name, score, highlight snippets, metadata preview), total_count, facet_counts (by type, custodian, date_histogram, review_status, tag), and execution_time_ms.

Filter Dimensions — Implement All of the Following
Filter Type	Behavior
Full-text query	Searches extracted content + filename + metadata values. Supports AND, OR, NOT operators and quoted phrase matching.
File type	Multi-select facet. Groups: Email, Document, Spreadsheet, Image, Video, Archive, Other.
Date range + date field selector	User selects which date attribute to filter on: Created, Modified, Email Sent, Email Received, EXIF Date Taken. Then sets start and end dates. This is the Intella-inspired dual control.
Custodian	Multi-select. Show only files attributed to selected custodians.
Review status	Multi-select: Unreviewed, In Review, Reviewed, Flagged, Privileged, Non-Responsive.
Tags	Multi-select from the Case tag library.
Author / Sender	Free-text field matched against author_extracted and email_from fields.
File size range	Min/max bytes slider.
Has attachment	Boolean — show only emails that have attachments.
Is duplicate	Boolean — show/hide duplicate files.
Language	Multi-select from detected languages in the case.

Frontend: Search Interface
•	Search bar with Boolean operator hints (AND, OR, NOT, quotes).
•	Collapsible filter panel on the left side of the search results page.
•	Results displayed as a sortable table: Name, Type, Custodian, Date, Review Status, Relevance Score.
•	Each result shows a highlighted snippet of matching text (Solr highlighting).
•	Facet counts update dynamically as filters are applied (without full page reload).
•	Save Search button: persists the current query + filters as a named saved search for the Case.
•	Search statistics bar above results: "X results across Y file types from Z custodians."

PHASE 4 — Custodians and Identities
Cursor Instruction for Phase 4
Implement the Custodian and Identity system. This is what elevates the platform from a file tool to an investigative tool — every file has a provenance, every person has a unified profile across all their digital aliases.

DocTypes to Create
•	Custodian — Fields: custodian_name (Data), case_id (Link: Case), description (Text), date_added (Date), source_description (Data — e.g. "Email archive from HR server"), storage_assigned_gb (Float), color (Color — for visualization nodes).
•	Identity — Fields: full_name (Data), case_id (Link: Case), notes (Text), color (Color).
•	Identity Alias — Child table of Identity. Fields: alias_value (Data — the actual email/phone/username), alias_type (Select: Email/Phone/Username/Chat Handle/Other), source_app (Data — e.g. "Telegram", "Slack").

Backend Requirements
•	API: assign_custodian(file_ids[], custodian_id) — bulk assigns custodian to files, triggers re-index of affected documents in Solr/OpenSearch.
•	API: get_custodian_summary(custodian_id) — returns: file count, total size, file type breakdown, date range of files, top communication partners.
•	API: merge_identities(identity_ids[]) — merges multiple Identity records into one, migrating all aliases.
•	Identity-aware search: when a search references a known alias, the system automatically expands the query to include all aliases belonging to the same Identity.

Frontend Requirements
•	Custodians tab in Case Detail: table of all custodians with file count, storage used, and date range.
•	Drag-and-drop file assignment to custodian in the File Browser.
•	Identities tab: "Address book" view. Each Identity card shows full name, all aliases grouped by type, and a link to their communication graph.
•	Inline alias editor: click any alias to edit or add new aliases to an Identity.

PHASE 5 — Visualizations
Cursor Instruction for Phase 5
Implement all four visualization components. These are the signature intelligence features of the platform, directly inspired by Intella's Cluster Map, Communication Tab, and Timeline. Use D3.js v7 for all graph rendering within Vue 3 SFC components.

5A — Cluster Map (Keyword Relationship Graph)
A force-directed graph that visualizes the semantic relationships between search keywords and the documents containing them.

•	Each search keyword becomes a node sized proportionally to the number of matching documents.
•	Each document that matches multiple keywords creates an edge between those keyword nodes, with edge weight = number of co-occurrences.
•	Nodes use a force-directed layout (D3 forceSimulation) — related concepts cluster together naturally.
•	Clicking a keyword node filters the result list to only documents containing that keyword.
•	Clicking an edge between two keywords filters to documents containing both.
•	Hover tooltip shows top 3 matching document names for that node.
•	Color-code nodes by: file type distribution of matching documents.

5B — Communication Graph (Social Network)
A network visualization of email and messaging communications within the Case.

•	Each unique sender/recipient (resolved through the Identity system) becomes a node.
•	An edge between two nodes represents email communication. Edge thickness = message volume. Arrow direction = who initiated.
•	Time-range slider filters the graph to show communication during a selected period.
•	Node color maps to Custodian assignment (using the Custodian color field).
•	Clicking a node opens a side panel showing all communications to/from that person.
•	Clicking an edge opens a side panel showing the actual email thread between those two people.
•	Export graph as PNG and as a CSV adjacency matrix.

5C — Timeline Histogram
A chronological visualization of all file activity in the Case.

•	X-axis: time. Y-axis: document count. Bars represent time buckets (auto-scaled: hour/day/week/month based on case date range).
•	Color segments within each bar represent file type distribution for that period.
•	Brush-select any time range on the histogram — all other views (search results, Communication Graph) update to reflect the selected period.
•	Overlay option: show custodian-specific timelines as stacked or grouped bars.

5D — Geographic Map
A map view of files that contain geographic coordinate metadata (photos, mobile device extractions).

•	Use Leaflet.js with OpenStreetMap tiles (no Google Maps API key required).
•	Each file with geo_lat + geo_lng appears as a pin. Pins cluster when zoomed out (Leaflet.markercluster plugin).
•	Clicking a cluster zooms in. Clicking a pin opens a preview of that file.
•	Color-code pins by Custodian.
•	Time-range filter: show only pins from files created within a selected date window.

PHASE 6 — Review Workflow, Tags, and Annotations
Cursor Instruction for Phase 6
Implement the structured document review workflow. This is the system that turns unreviewed evidence into a defensible, organized production set. Every action must be recorded in the Audit Log.

Review Status Lifecycle
Each DriveItem in a Case has a review_status field that moves through this lifecycle:
Unreviewed ──► In Review ──► Reviewed
                                │
                    ┌───────────┴───────────┐
                    ▼                       ▼
               Responsive            Non-Responsive
                    │
          ┌─────────┴──────────┐
          ▼                    ▼
     Privileged         For Production

DocTypes to Create
•	Review Batch — Fields: batch_name (Data), case_id (Link: Case), assigned_to (Link: User), file_count (Int, read-only), reviewed_count (Int, read-only), status (Select: Open/In Progress/Complete), due_date (Date).
•	File Annotation — Fields: drive_item (Link: DriveItem), annotation_type (Select: Comment/Redaction/Highlight/Flag), content (Text), created_by (Link: User), created_at (Datetime), resolved (Check), resolved_by (Link: User), resolved_at (Datetime), parent_annotation (Link: File Annotation — for threaded replies).

Backend Requirements
•	API: bulk_set_review_status(file_ids[], status) — batch update with permission check and Audit Log entry per file.
•	API: create_review_batch(case_id, file_ids[], assigned_to, due_date) — creates batch and notifies assigned reviewer.
•	API: add_annotation(drive_item_id, type, content, page_number, position_json) — stores annotation and writes to Audit Log.
•	API: get_review_progress(case_id) — returns per-status counts and per-reviewer completion rates.

Frontend Requirements
•	Review Workspace: a side-by-side view — file preview on the left, review panel on the right (tags, review status selector, annotations list, reviewer notes).
•	Keyboard shortcuts for review actions: R = mark Reviewed, P = mark Privileged, F = Flag, N = Non-Responsive. Arrow keys navigate between files in the batch.
•	Annotation panel: threaded comments with reply, resolve, and delete actions.
•	Redaction markup: user draws rectangles over sensitive content in the file preview. Redactions are stored as position coordinates and applied at export time.
•	Review progress dashboard widget on Case Detail page.

PHASE 7 — Drive Assist (AI Intelligence Layer)
Cursor Instruction for Phase 7
Implement Drive Assist — the AI-powered analysis layer. This is the equivalent of Intella Assist. It must be model-agnostic (Anthropic Claude, OpenAI, Azure OpenAI, or any locally-deployed OpenAI-compatible endpoint).

Configuration
•	New DocType: AI Provider Config — Fields: provider_name (Data), api_base_url (Data), api_key (Password), model_name (Data), is_active (Check), max_tokens (Int), temperature (Float).
•	Site-level setting: default AI provider. Case-level override possible.

Drive Assist Chat — Single Item Mode
A chat panel that opens in the Review Workspace alongside any single file:
•	User selects a file and opens Drive Assist panel.
•	System constructs context: file name, type, extracted text (truncated to model token limit), metadata summary, custodian name, review status.
•	User types natural-language questions: "Summarize this document", "What dates are mentioned?", "Is there any financial information?", "Who is the author communicating with?".
•	Conversation history maintained within the session and saved to the Case log as a File Annotation.
•	Never send raw file bytes to the AI — only extracted text and metadata.

Drive Assist Tasks — Bulk Analysis Mode
For processing large sets of files:
•	User selects a set of files (via search results or review batch) and opens Drive Assist Tasks.
•	User types a plain-language instruction: "Tag all files mentioning Project Helios as Responsive" or "Summarize each file in one sentence and add it as a reviewer note."
•	System processes files sequentially (not in parallel — to respect API rate limits), applying the instruction to each.
•	Results are shown in a progress panel with per-file status (Pending / Processing / Done / Error).
•	All AI-applied tags are flagged as "AI-suggested" and require human confirmation before affecting review status.

Phase 7 Completion Checklist
13.	AI Provider Config saves and an API test call succeeds.
14.	Drive Assist Chat returns a summary of a test PDF.
15.	Drive Assist Tasks processes a batch of 10 files and applies tags.
16.	AI-suggested tags are visually distinct from human-applied tags.
17.	The system gracefully handles API errors and rate limit responses.

PHASE 8 — Production Sets and Export
Cursor Instruction for Phase 8
Implement the formal document production and export system. This is how case findings are delivered to external parties — legal counsel, regulators, courts. Every production must be reproducible, hash-certified, and precisely controlled.

DocTypes to Create
•	Production Set — Fields: set_name (Data), case_id (Link: Case), description (Text), filter_criteria_json (JSON — stores the saved search/filter that defines this set), status (Select: Draft/Generating/Ready/Delivered), bates_prefix (Data), bates_start_number (Int), bates_padding (Int), include_natives (Check), include_pdfs (Check), include_load_file (Check), created_by (Link: User), delivery_date (Date).
•	Production Item — Child table of Production Set. Fields: drive_item (Link: DriveItem), bates_number (Data), page_count (Int), file_hash_sha256 (Data), redactions_applied (Check).

Backend Requirements
•	API: create_production_set(case_id, filter_criteria, options) — runs the filter query, populates Production Items, assigns sequential Bates numbers.
•	API: generate_production(production_set_id) — background job that: (1) applies redactions to PDF renditions, (2) stamps Bates numbers on each page, (3) generates a load file (CSV with all metadata fields), (4) computes SHA256 of each output file, (5) packages everything into a ZIP archive.
•	Export formats: Native files only, PDF renditions only, Both + load file (Relativity-compatible DAT/OPT format).
•	Hash manifest: a text file listing every produced file with its SHA256 hash — allows recipient to verify integrity.

Phase 8 Completion Checklist
18.	Production Set creates with correct Bates numbering sequence.
19.	Generated ZIP contains correct folder structure: NATIVES/, IMAGES/, DATA/.
20.	Load file CSV contains all required metadata columns.
21.	Hash manifest accurately reflects all output files.
22.	Redaction coordinates from Phase 6 are correctly applied to output PDFs.

PHASE 9 — Forensic Audit Trail
Cursor Instruction for Phase 9
Implement the complete forensic audit trail. Every significant action in the system must be immutably logged. This log is the chain of custody for digital evidence.

DocType to Create
•	Intelligence Audit Log — Fields: case_id (Link: Case), event_type (Select — see below), drive_item (Link: DriveItem, optional), user (Link: User), timestamp (Datetime), ip_address (Data), action_detail (JSON), previous_value (Long Text), new_value (Long Text). This DocType is INSERT-ONLY — no update or delete permissions for any role including Case Manager.

Events That Must Be Logged
Event Type	Trigger
CASE_CREATED	New Case DocType saved
CASE_STATUS_CHANGED	Case status field changes
MEMBER_ADDED / REMOVED	Case Member added or removed
FILE_INGESTED	New DriveItem enters a Case
FILE_INDEXED	Indexing pipeline completes for a file
FILE_VIEWED	Any user opens a file preview
FILE_DOWNLOADED	Any user downloads a native file
REVIEW_STATUS_CHANGED	DriveItem review_status updated
TAG_APPLIED / REMOVED	Tag added or removed from a file
ANNOTATION_ADDED	File Annotation created
ANNOTATION_RESOLVED	File Annotation marked resolved
REDACTION_APPLIED	Redaction annotation saved
SEARCH_EXECUTED	Any search API call with query and filter params
BATCH_ASSIGNED	Review batch assigned to a reviewer
AI_QUERY	Drive Assist query submitted — log query text and file IDs
PRODUCTION_CREATED	Production Set created
PRODUCTION_DELIVERED	Production ZIP downloaded
CUSTODIAN_ASSIGNED	File attributed to a custodian
IDENTITY_MERGED	Two Identity records merged

Frontend: Audit Log Viewer
•	Full-page Audit Log tab in Case Detail.
•	Filterable by event type, user, date range, and specific file.
•	Each log entry expandable to show full JSON action detail.
•	Export Audit Log to CSV for external reporting.
•	File-level audit: in the Review Workspace, a History tab shows all audit events for the currently open file.

PHASE 10 — Integration, Performance, and Hardening
Cursor Instruction for Phase 10
Final integration phase — connect all components into a cohesive system, run performance benchmarks, and apply security hardening. Do not skip this phase.

Integration Requirements
•	Verify all five visualization components respond to the same active filter state — selecting a time range in the Timeline must update the Cluster Map, Communication Graph, Geo Map, and Search Results simultaneously.
•	Verify the Review Workspace, Drive Assist Chat, and Audit Log are all synchronized on the same open file.
•	End-to-end test: ingest a PST email archive → index all emails → search for a keyword → visualize in Cluster Map → select documents → assign to review batch → review and tag → create Production Set → generate and download ZIP.

Performance Targets
Operation	Target
Search response time (1M indexed docs)	< 2 seconds
File indexing throughput	> 500 files/hour per worker
Cluster Map render (500 nodes)	< 3 seconds
Communication Graph render (200 nodes)	< 2 seconds
Production Set generation (1,000 files)	< 10 minutes
Audit Log query (1M entries)	< 1 second with MariaDB index

Security Hardening
•	All API endpoints: validate case membership before returning any data. A user who is not a Case Member must receive 403 Forbidden, never 404.
•	Search index: Solr/OpenSearch access must be restricted to the Frappe server only — never exposed to the browser directly.
•	File download: serve files through Frappe's file serving layer with permission check, never expose raw filesystem paths.
•	AI API keys: stored encrypted in the AI Provider Config DocType. Never returned in any API response.
•	Audit Log: database user for the application must not have DELETE permission on the Intelligence Audit Log table.
•	Rate limiting: Drive Assist API calls are rate-limited per user per case (configurable, default: 60 requests/hour).

PART V — QUICK REFERENCE TABLES
All DocTypes Summary
DocType Name	Purpose & Parent App
Case	Core investigative workspace container — drive_intelligence
Case Member	Child table: user roles within a Case — drive_intelligence
Case Tag	Child table: tag library per Case — drive_intelligence
Custodian	File ownership attribution — drive_intelligence
Identity	Unified person profile across aliases — drive_intelligence
Identity Alias	Child table: email/phone/username aliases — drive_intelligence
Review Batch	Assigned document review workload — drive_intelligence
File Annotation	Comments, redactions, highlights on files — drive_intelligence
Production Set	Formal export definition with Bates config — drive_intelligence
Production Item	Child table: individual files in a production — drive_intelligence
AI Provider Config	LLM endpoint configuration — drive_intelligence
Intelligence Audit Log	Immutable forensic event log — drive_intelligence
DriveItem (extended)	Frappe Drive core — extended via Custom Fields migration

All API Methods Summary
API Method	Phase
get_case_dashboard(case_id)	Phase 1
add_case_member(case_id, user, role)	Phase 1
execute_search(case_id, query, filters, page, size, sort)	Phase 3
assign_custodian(file_ids, custodian_id)	Phase 4
get_custodian_summary(custodian_id)	Phase 4
merge_identities(identity_ids)	Phase 4
get_cluster_map_data(case_id, search_id)	Phase 5
get_communication_graph_data(case_id, filters)	Phase 5
get_timeline_data(case_id, filters)	Phase 5
bulk_set_review_status(file_ids, status)	Phase 6
create_review_batch(case_id, file_ids, assigned_to)	Phase 6
add_annotation(drive_item_id, type, content, position)	Phase 6
get_review_progress(case_id)	Phase 6
drive_assist_chat(drive_item_ids, message, conversation_id)	Phase 7
create_assist_task(file_ids, instruction)	Phase 7
create_production_set(case_id, filter_criteria, options)	Phase 8
generate_production(production_set_id)	Phase 8
get_audit_log(case_id, filters)	Phase 9

Python Libraries Required
Library	Purpose
python-magic	MIME type detection from binary signatures
pdfminer.six	Text extraction from PDF files
python-docx	Text + metadata extraction from DOCX files
python-pptx	Text extraction from PPTX files
openpyxl	Text extraction from XLSX files
extract-msg	Parse Outlook MSG email files
exifread	Extract EXIF metadata and GPS from images
pytesseract	OCR — requires Tesseract system package
rarfile	Unpack RAR archives
chardet	Detect text file encoding
httpx	Async HTTP client for AI API calls
pysolr / opensearch-py	Search index client (one per chosen backend)
pypdf2 / reportlab	PDF generation for Bates-stamped production output
Pillow	Image processing for redaction application

PART VI — HOW TO USE THIS DOCUMENT WITH CURSOR
Session Startup Protocol
Follow this exact sequence at the start of every Cursor development session:
23.	Open Cursor. Go to Settings > Rules for AI. Paste the entire Master System Prompt from Part I. Save.
24.	Open the Frappe Drive project folder in Cursor.
25.	In the chat, type: "We are building Frappe Drive Intelligence. I am starting at PHASE [N]. Please confirm you have the full project context and list what Phase [N] requires."
26.	Wait for Cursor to confirm understanding before submitting any code request.
27.	Submit each sub-requirement of the Phase one at a time for best results.

Recommended Per-Phase Prompt Pattern
For each phase, use this pattern in Cursor chat:

PHASE [N] — [Phase Name]

Context:
  - All Phase 1 through [N-1] DocTypes and APIs are complete and tested.
  - The Frappe app "drive_intelligence" exists and is installed.
  - Frappe Drive core files are untouched.

Task:
  Implement [specific item from the phase checklist].

Requirements:
  - Follow Frappe Framework conventions (frappe.db, frappe.get_doc).
  - Write a migration script if schema changes are needed.
  - Include the Vue 3 SFC component if a frontend is required.
  - Write a docstring for every Python function.

Do not proceed to the next item until I confirm this one works.

Important Rule
Never ask Cursor to implement an entire Phase in one prompt. Break each Phase into its individual items (DocTypes, APIs, Frontend components) and implement them one at a time. This produces better code and makes debugging far easier.

 
Frappe Drive Intelligence
Complete AI Development Guide — Intella-Inspired Platform
github.com/frappe/drive  |  vound-software.com/pro
