> **Note:** This file is a **product vision / concept** narrative. For **what is implemented today** in the Drive + Drive Intelligence stack (APIs, UI tabs, optional OpenSearch/Solr, gaps that require your infrastructure), see **`apps/drive_intelligence/PROJECT_STATUS.md`** and **`apps/drive_intelligence/README.md`**.

---

# Frappe Drive — Evolved into an Intella-Inspired Investigation & Intelligence Platform

## The Core Vision

The fundamental idea is this: **Frappe Drive already does what Intella does with files — it stores, organizes, shares, and previews them. The transformation is to make Drive understand what is *inside* those files, not just that they exist.**

Intella's genius is not file management. It is **evidence intelligence** — the ability to take a mountain of unstructured files and turn it into a map of relationships, timelines, identities, and meaning. The goal of this project is to embed that investigative intelligence layer directly into Frappe Drive, converting it from a passive storage platform into an active analysis environment, while keeping it 100% open-source and web-based.

The result would be: **Frappe Drive Intelligence** — a collaborative, browser-based platform where files are not just stored, but indexed, interrogated, visualized, and investigated.

---

## Conceptual Pillars

There are five conceptual pillars that drive this transformation, each directly inspired by what Intella does.

### Pillar 1 — The Case

In Frappe Drive today, the top-level container is a "My Drive" or a shared folder. In the new concept, the top-level container becomes a **Case**. A Case is the investigative workspace. Everything — every file, tag, annotation, timeline entry, identity, and cluster — lives inside a Case.

A Case has a name, a description, responsible custodians, a date range of relevance, and a status (Active, Under Review, Closed). Cases can be created from scratch or initialized by ingesting an existing Drive folder. Multiple users can be assigned to a case with differentiated roles: Case Manager, Reviewer, Analyst, or Read-Only Observer.

This directly mirrors Intella's case-centric architecture, where all processing and review happens inside a defined investigative container, not in a generic file browser.

---

### Pillar 2 — Ingestion and Deep Indexing

In Frappe Drive today, when you upload a file, Drive knows its name, size, type, and modification date. Nothing more.

The transformation here is **deep content indexing**. When a file enters a Case, it is not merely stored — it is processed. This means:

**Content extraction:** The text content of every supported file type is extracted and indexed. PDFs, Word documents, spreadsheets, presentations, emails (MSG, EML, PST), plain text files, and HTML pages all have their full text extracted and made searchable at the word level, not just by filename.

**Metadata extraction:** Every file carries invisible metadata — author name, creation date, last modified date, GPS coordinates in photos, device identifiers, embedded software versions. All of this is extracted and stored as structured fields that can be searched and filtered independently of content.

**OCR processing:** Images and scanned PDFs that contain no machine-readable text are passed through Optical Character Recognition, converting visual text into searchable content. A photograph of a handwritten document becomes fully searchable.

**Email threading:** When email files are ingested, the system reconstructs conversation threads automatically, grouping related messages by subject, references, and timestamps so that a reviewer sees a conversation as a coherent dialogue rather than isolated messages.

**Deduplication:** Files that are identical — measured by MD5 or SHA-256 hash comparison — are flagged and deduplicated so that reviewers are not shown the same content twice from different sources or copies.

**Archive unpacking:** ZIP files, RAR archives, and similar containers are automatically unpacked and their contents indexed individually, with the relationship between archive and contents preserved.

This is the engine that powers everything else. Without deep indexing, a file is just a name on a shelf. With it, every file becomes a structured data record that can be queried, correlated, and visualized.

---

### Pillar 3 — The Intelligence Layer (Search, Filter, and Facets)

With files deeply indexed, the search experience transforms completely.

**Full-text search** operates across all extracted content simultaneously. A search for a name, a number, a phrase, or a keyword scans not just filenames but the inside of every document, email body, attachment, and OCR-processed image.

**Faceted filtering** allows a reviewer to narrow results across multiple dimensions simultaneously: by file type, by date range (with granular control over which date field to use — created, modified, sent, received), by file size, by author, by custodian, by tags, by review status (reviewed / not reviewed / flagged), and by hash match.

**Boolean and proximity search:** The system supports AND, OR, NOT operators, as well as proximity searches ("fraud" within 5 words of "transfer"), phrase matching, and wildcard searches.

**Date range filtering inspired directly by Intella's approach:** rather than a single date filter, users choose which date attribute they are filtering on. Searching for emails sent in a given week is different from searching for documents *created* in that same week, and the system respects that distinction.

**Saved searches:** Any search query, including all its filters, can be saved as a named search that can be re-run at any time or shared with other case members.

**Search result statistics:** After any search, the interface surfaces a breakdown of results by type, by custodian, by time period, and by source — giving the analyst an immediate sense of the shape of the data before they begin reading individual items.

---

### Pillar 4 — Identities and Custodians

This is the concept that most decisively lifts Frappe Drive from a file manager into an investigative platform.

**Custodians** are the people whose data lives inside the Case. A custodian might be an employee whose laptop was imaged, a contractor whose email archive was collected, or a person of interest in an investigation. Files ingested into the Case are assigned to custodians, meaning every document, email, and attachment carries attribution. When you filter by a custodian, you see their data. When you run a communication analysis, you see their network.

**Identities** go one level deeper. A real person rarely has a single digital footprint. They have a work email, a personal email, a phone number, a Telegram handle, a Slack username. The Identity system allows a Case Manager to bundle all of these aliases under a single named identity — "Ahmed Al-Rashidi" — so that when analyzing communications, all of that person's activity is correlated regardless of which channel or alias they used.

This transforms the search from "find emails from ahmed@company.com" into "find all communications from Ahmed Al-Rashidi across every channel and alias."

---

### Pillar 5 — Visualization: The Cluster Map and Communication Graph

This is Intella's most visually distinctive feature, and it becomes the signature experience of Frappe Drive Intelligence.

**The Cluster Map** is a force-directed graph that appears after any search. Keywords and concepts appear as nodes. Files that contain those keywords are clustered around them. When multiple keywords appear together in the same document, their clusters overlap visually, revealing the intersection. An analyst can see at a glance which concepts are densely connected, which documents sit at the center of multiple keyword clusters, and where the unexpected relationships are. They can click into any cluster node to drill down to the actual documents.

**The Communication Graph** is a separate visualization specifically for email and messaging data. Senders and recipients appear as nodes. A line between two nodes represents communication. The thickness of the line represents the volume of messages. The directionality of the line shows who initiated contact. An analyst can immediately see who the central communicators are (large, heavily-connected nodes), who was a peripheral recipient, and which pairs had unusually high communication volume during a specific time window.

**The Timeline** is a chronological histogram across the full date range of the Case. Files are plotted by date, allowing an analyst to see spikes of activity, periods of silence, and the chronological shape of events. The timeline is interactive — clicking on a spike zooms into that period and filters all other views to that time window.

**The Geographic Map** (for cases involving files with GPS metadata, such as photos or mobile device data) plots file origins on a map. Photographs taken at a specific location cluster together, making it possible to see where a person was, or where a communication originated from.

All four visualizations are interconnected. Applying a filter in one automatically updates all others, so the analyst is always looking at a coherent, synchronized view of their case.

---

## Collaborative Review Workflow

Frappe Drive already has sharing. The new concept replaces informal sharing with a **structured review workflow**.

Each file in a Case has a review status that moves through a defined lifecycle: Unreviewed → In Review → Reviewed → Flagged for Production. A Case Manager can assign specific document batches to specific reviewers. Reviewers can only see their assigned batch plus items that have been explicitly shared with them.

**Tags and Labels** are applied to files by reviewers to classify content: Responsive, Non-Responsive, Privileged, Confidential, Key Document, Needs Translation. Tags are multi-valued and user-defined per Case.

**Annotations and Comments** can be placed on specific items. Comments can be threaded, replied to, and resolved — identical to Intella's annotation and resolution system, and to the way Frappe Drive's document editor already supports annotations in Writer documents.

**Redaction** allows a reviewer to mark specific content within a document for redaction before it is exported or produced to a third party, ensuring sensitive or privileged material is never accidentally disclosed.

**The Activity Log** records every action taken on every file: who viewed it, when, what tags they applied, what comments they left, when the review status changed. This creates a forensically sound audit trail of the review process itself.

---

## AI Assistance (Intella Assist Equivalent)

Intella's most recent major feature is Intella Assist — an AI layer that sits over the case data. The equivalent in Frappe Drive Intelligence would be called **Drive Assist**.

Drive Assist operates through a chat interface within the Case. A reviewer can select one or many files and ask natural-language questions: "Summarize this email chain," "What is the main topic of these documents?", "Are there any dates or financial figures mentioned in this set?", "Identify any anomalies in this file compared to others in the case."

For bulk operations, Drive Assist Tasks allow the analyst to issue an instruction — "Tag all documents mentioning Project Helios as responsive" — and the AI processes the batch, applying tags automatically based on content analysis, which a human reviewer can then confirm or override.

Drive Assist would be model-agnostic, supporting OpenAI, Azure OpenAI, and locally-deployed open-source models via a standard API interface — so organizations with data sovereignty requirements can run the AI entirely on-premises.

---

## Export and Production

A Case is not complete until its findings are produced. The production module handles the formal output of reviewed material.

**Export formats** include native files (original file types), PDF renditions, load files in standard eDiscovery formats (CSV, DAT), and structured reports in HTML or PDF format that present findings with their associated tags, custodian assignments, and review notes.

**Bates numbering:** Exported documents can be stamped with sequential Bates numbers for legal production, with configurable prefix and padding.

**Production sets:** Rather than exporting everything, a Case Manager defines a Production Set — a named, filtered subset of the Case (e.g., "All responsive non-privileged documents from Q3 2023") — which is then rendered and packaged as a discrete delivery.

**Hash certification:** Each exported file is accompanied by its cryptographic hash, allowing the recipient to verify that the file has not been altered since it was produced.

---

## Technical Architecture Concept (Non-Code)

The entire system is built as a Frappe App that extends Frappe Drive. Frappe's existing DocType system defines the data models: Case, Custodian, Identity, DriveItem (extended), ReviewBatch, ProductionSet, Tag, Annotation. Frappe's existing permission system controls who can see which cases and which items within them.

The indexing pipeline runs as a background Frappe worker job. When a file arrives in a Case folder (via upload or assignment), the worker extracts text, metadata, and triggers OCR if needed, then pushes the extracted content into a search index (Apache Solr or Elasticsearch/OpenSearch, both of which Frappe supports as backends).

The visualizations are built as Vue components in the Frappe UI layer, consuming data from dedicated API endpoints that return pre-aggregated cluster, graph, timeline, and geographic data for a given search result set.

The AI Assist interface is a Vue-based chat panel that sends selected item content to a configurable LLM endpoint and returns the response within the Drive interface, with the full conversation attached to the Case log.

---

## Summary of the Conceptual Transformation

| Frappe Drive Today | Frappe Drive Intelligence |
|---|---|
| Files stored by name and folder | Files indexed by full content, metadata, and hash |
| Search by filename | Search by content, author, date field, custodian, tag |
| Folder-based organization | Case-based investigative workspaces |
| Share with users | Assign to custodians, identities, review batches |
| Preview files | Review, tag, annotate, redact, and produce files |
| Activity log per file | Full forensic audit trail per case |
| No visualization | Cluster Map, Communication Graph, Timeline, Geo Map |
| No AI | Drive Assist for natural-language case querying |
| Download files | Produce document sets with Bates numbers and hash certification |

The philosophical shift is complete: Frappe Drive stops being a place where files live and becomes a place where **evidence is understood**.