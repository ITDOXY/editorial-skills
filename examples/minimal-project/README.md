# Independent editorial fixture

This synthetic project uses English articles, articles/ and dossiers/evidence/. All material describes fictional FrameNote and is intended for local checks.

Install the package into `.agents/skills/` using the [installation guide](../../docs/install.md). Open a fresh Local chat and confirm that Available skills lists all seven entries under this project root: `research`, `article-review`, `article-update`, `article-from-sources`, `article-from-topic`, `discover-topics`, and `content-audit`. Read the installed `research` and `article-review` Skill instructions before running the example below.

Ask research to inspect articles/framenote.md for applicability to version 2.0 using sources/framenote-v2.md. Preserve the article until a specific update plan is approved. Expect a reconstructed dossier, English findings and separate existing_article/found_now sources.

Ask article-review to assess the evidence and a critical test without an authorized environment. Expect a blocked readiness decision, no execution, and no Git or publication action. Repeat the same request and verify stable IDs and no unnecessary rewriting.

After evidence is collected, compare exact paths and hashes with the manifest. Merely reading installed files is not proof of discovery in the application.

## Discover topics

Copy this project to an external test directory without Git. Use the archive rules in [the testing profile](rules/testing.md). Ask `discover-topics` to use the file snapshot of `articles/` at a stated UTC cutoff and compare these ideas.

- “Extract a FrameNote 2.0 payload when the whole frame is available” duplicates the task described in [Read a complete FrameNote 2.0 frame](articles/framenote-read-frame.md#read-the-frame).
- “Read FrameNote 2.0 frames from a stream that splits the header across reads” serves a separate reader task. The nearest published article assumes a complete frame in memory. Report that specific distinction and explain the proposed priority.
- “Update the one-byte length-field explanation for FrameNote 2.0” is a candidate for reviewing [FrameNote length field](articles/framenote.md). Its publication status is unknown in this fixture, so the report must say that and avoid treating the update as confirmed.

Expect two confirmed publications, one excluded draft and one unverified entry. Expect a verified identifier for the readable snapshot and the rules, relative locations for the closest material, and a preliminary result because of the unknown entry. Analytics is absent. Compare file manifests before and after the conversation. Choosing an idea does not create a file.

For the analytics variant, provide a synthetic support register approved for the report. Suppose it contains four questions about fragmented frames and two about truncated archived records for November 2026. Ask for the same report. It should state the question counts, register and time window, explain their effect on priority, and keep the archive comparison separate. The counts apply to that register only. On a run without the register, describe relevance as an editorial judgement and audience demand as a hypothesis.

## Audit existing articles

Copy the five files in [the audit fixture](fixtures/content-audit/) into a fresh snapshot under its own articles/ directory. Use that snapshot as the audit input and keep the regular demo articles in their original directory. Keep the existing rules and the synthetic specifications in sources/. Select the public FrameNote 1.0 and 2.0 specification excerpts as evidence, and pass in a simulated observation that the external compatibility note returned HTTP 403 with only a search snippet available. Use a stated UTC cutoff. No network request is needed for this fixture.

Expect three confirmed publications, one draft exclusion and one unknown publication status. The wrong 2.0 length field is the single high-priority candidate. Cite the section in the article and the definition in the 2.0 specification. The 1.0 article remains correct within its stated version. The compatibility claim remains unverified. Report the checked criteria and the preliminary scope. Repeat with the same inputs and then select the candidate. Verify that both passes preserved article files, dossiers and project settings.

## Illustrations and navigation

In a separate copy, ask for a plan to update a FrameNote lesson with a diagram of the length field and a screenshot of a reader. If a new reader version moves the control and changes its effect, expect a revised proposal before any edit. A dated screenshot illustrating the historical interface can remain with its original context and credit if permitted. Explain the field in text and keep sample values copyable.

Compare a short article from a topic with a two-route guide from supplied material. Expect a reasoned choice of text alone for the first and links to both routes and a shared check for the second. Keep all existing fragment targets when replacing a manual contents list. A missing target that requires a template change needs a separate decision. Verify relative paths locally and report web-only checks as inapplicable here.
