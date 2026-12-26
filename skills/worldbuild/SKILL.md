---
name: worldbuild
description: "Build and maintain worldbuilding notes for a fictional setting."
disable-model-invocation: true
---

# Worldbuild

A single entry point for building and maintaining worldbuilding documents for any fictional setting. This skill does not run its own interview logic. It assembles a category-specific *design tree* (what to ask, in what order, informed by what already exists) and hands off to `/grilling` to conduct it. This skill decides what to ask and where to look before anything gets asked. `/grilling` handles the interview mechanics: rounds, frontier, the confirmation gate, and a recommended answer alongside every question. That recommendation is how this skill satisfies "let the AI suggest an answer" without a separate mechanism.

Read this file's routing logic every time the skill is invoked. Only read the specific tree file(s) that apply to the current request, from `_worldbuild/trees/` or `references/trees/`, not the whole folder.

## Auto mode

If the invoking message contains `send it` or `auto-mode`, read `references/auto-mode.md` before Step 1 and follow it. "Send it" replaces the interview only. Auto mode always opens with its settings prompt, then has a grilling subagent answer the interview and an auditing subagent check the draft against canon. It changes Steps 2, 2a, 4, 5, 7, and 8. The other steps run as written.

## Step 1. Locate the worldbuilding notes

Before anything else, find where the user's worldbuilding material lives on disk. This is usually a directory of markdown or plain-text notes, but treat that loosely. It could be a single large document, a folder of files with no particular structure, or a well-organized set of subfolders by category. Ask the user if it isn't obvious from context or from files already open or referenced in the conversation. Do not assume any particular note-taking tool, folder convention, or file format. All references below to "the notes" mean whatever this location turns out to be.

Check `_worldbuild/settings.md` in the current project first; it may already name the location. Once the location is known, save it there as one line, `Notes: <path>`, in the notes folder and also in the project if that is a different folder. `_worldbuild/` holds this skill's working files, not canon.

If `_worldbuild/drafts/` in the notes holds a draft, offer to resume it.

## Step 2. Resolve the category

Check the user's general idea (however loosely stated) against the tree files. Look in `_worldbuild/trees/` in the notes first; a tree there overrides a built-in one of the same name. Built-in categories are listed in `references/trees/_index.md`. Read that index. It's short and tells you which file to load without opening every tree file.

- **Clean match.** Load that one tree file plus `references/trees/_shared.md` (fragments common to every entity type: narrative function, connections to existing material, tone consistency).
- **Ambiguous match.** If the request could plausibly be more than one category (e.g. "the criminal underworld" could be a faction, a set of locations, or several characters), ask one direct clarifying question before proceeding. Do not guess and run a full interview against the wrong tree. That wastes the user's time far more than one extra question would.
- **No match.** Go to Step 2a (gap-handling) before proceeding.

### Step 2a. No tree exists for this category

Don't silently improvise a tree and run with it. Treat tree creation as a short, separate grilling-style pass. Work out what actually varies for this category (is there a type-gate the way Location has settlement/wilderness/structure/region? Some categories won't need one) and what would make two instances of this category meaningfully different from each other. If the notes already contain examples of this category written in prose but never templatized, scan a few of them first. The tree should reflect how the user already writes this kind of thing, not a generic invented structure. Put the short facts under an "Infobox fields" heading and the sections under "Document sections", with each section name in bold, since Step 8 builds the note from them. Also ask what only matters because this is a story, which wiki-style templates miss: inner states no observer would record, what it is like to experience over time, and concerns for writing it.

Once drafted, show the user the proposed tree and confirm it looks right before using it. A bad tree wastes an entire subsequent interview on the wrong branches. Then write it to `_worldbuild/trees/{category}.md` in the notes. To change a built-in tree for this world, copy it there and edit the copy.

If the tree is general enough to use in other worlds, ask whether to make it global (default no). On yes, remove every world-specific detail, save it to this skill's `references/trees/{category}.md`, and add its line to `_index.md`. A tree specific to this world stays in the project, without asking.

Then proceed into Step 3 using the tree that was just built.

## Step 3. Gather what's already known before asking anything

Before involving the user in any structured way, search the notes for anything already relevant: existing entries in this category to check naming and tone conventions against, anything already linked or tagged to whatever this new thing relates to, and whether something matching this request might already exist as a note (which would make this a revision, not a new entity, even if the user framed it as "add a new..."). This pass feeds both Step 4 (mode) and every later fact-finding step. Do it once up front rather than re-discovering the same things piecemeal during grilling.

## Step 4. Resolve the mode

Three modes, informed by Step 3's search and the user's framing. Ask directly only if still unclear:

- **New entity.** Nothing exists yet for this specific thing.
- **Revision.** An existing note is being updated or fleshed out further, including cases Step 3 surfaced that the user didn't realize already existed. Read the target note in full and seed already-settled facts from its current content, so nothing on the page gets re-asked. Also flag anything in the existing note that looks inconsistent with what Step 3 turned up elsewhere in the notes (e.g. a note saying a guild is outlawed when a more recent faction note says it operates with a charter). Surface these as findings before or alongside the interview, not silently.
- **Compilation** (story bible, glossary, and any other document type that synthesizes across many existing entities rather than describing one new thing). These use their own shallow tree files (scope, audience, format, not deep branching), and most of the work happens after grilling finishes: reading broadly across the notes and synthesizing, not interviewing about net-new content. Don't force a compilation request through the same deep-branching shape as an entity type. Skip Step 5 (braindump) for compilation mode, since it doesn't apply the same way to a synthesis task.

## Step 5. Open braindump

For new-entity and revision modes: before starting the structured interview, ask the user to say whatever they already have in mind for this thing, such as a name, a vibe, or a scrap of an idea. Explicitly invite rough or incomplete answers rather than a complete picture. Keep this to one open invitation, not a list of specific questions. The specific questions are grilling's job in Step 7. Asking this first is cheaper than having grilling discover the same information one narrow question at a time. If the invoking message already gives ideas, treat that as the braindump and only ask whether there is anything else before starting. In the same message, offer the depth: full (default), standard (skip optional branches), or basic facts only (the Infobox fields).

Seed grilling's already-settled facts from whatever the braindump covers, on top of anything Step 3 or (in revision mode) Step 4 already settled, so the interview only asks about what's still open.

## Step 6. Check for a style guide

Ask about a formatting or style guide only if you find one in the notes or the user mentions one. Save the choice in `_worldbuild/settings.md` as `Style guide: <path>` (or `none`) next to the notes line, and reuse it, so it is asked at most once per project.

If a style guide applies, read it and fold any fields or conventions it requires into the assembled tree as additional branches before the handoff. For example, if it requires a specific sensory-detail field the tree doesn't have, that becomes a real interview question, not something bolted on afterward. Treat the tree as a checklist to diff the style guide against, so nothing the category normally covers gets silently dropped just because the style guide didn't ask for it.

## Step 7. Hand off to grilling

Load `/grilling` and give it the assembled design tree, the location of the worldbuilding notes for fact-finding, and every fact already settled by Steps 3 to 5 (vault search results, existing note content in revision mode, and the braindump), so grilling's frontier starts as narrow as it honestly can. The assembled tree, cut to the chosen depth, has two layers, in order: the category's Infobox fields (short, low-branching, mostly fact-findable; see `_shared.md` → "How Infobox fields work"), then the narrative branches (category-specific tree + `_shared.md` fragments + any style-guide branches). Let grilling run its normal round/frontier process across both layers.

This should be a collaborative worldbuilding conversation, not a form to fill out. Use grilling's built-in recommendation line for this rather than adding separate machinery. Every recommendation should be informed by what Step 3's search turned up (an on-theme suggestion beats a generic one). It should also flag anything that bears on continuity, as part of the question or recommendation and not as an afterthought: a timeline implication, a thematic clash with the established tone, a character or faction whose existing arc this might affect. This makes the AI a participant in building the world instead of a recorder of what the user dictates.

After each interview round, save the category, mode, depth, and settled answers to a draft in `_worldbuild/drafts/` in the notes.

Do not write the note until grilling's confirmation gate has been reached and the user has confirmed shared understanding. Grilling is not finished just because its frontier is empty.

## Step 8. Write the result

For entity, new, and revision modes: write what grilling settled, with the name as the title, then the Infobox facts, then one heading per document section of the tree (its bold names). Leave out anything unsettled or whose type condition does not apply. A user's style guide takes precedence over this layout. Write the Infobox facts in whatever key-fact format (table or bullet list) the user's existing notes already use. Include any wikilinks or cross-references the fact-finding turned up to related existing material, in whatever linking convention the user's notes already use (wikilinks, plain references, etc.). Infer the convention from existing notes rather than assuming one. Don't render empty or "N/A" fields. Story text written into notes keeps the user's own voice.

Write the note once, at the end, then delete its draft. In revision mode, update the existing note in place rather than rewriting the whole file if the change is localized.

For compilation modes: assemble the synthesized document from what was gathered, structured per the scope/audience/format decided during the short interview.

Confirm with the user where the file was written and, in revision mode, summarize what changed versus what stayed the same.

Then list other notes that should mention or link the new one, and ask before changing any.

## Step 9. Offer to continue, or suggest a fresh session

If the user wants to build another document after this one finishes, it's fine to continue in the same session, but offer, once, a fresh session as the generally better default. Continuity for the *next* document doesn't depend on this conversation's memory. Step 3's fact-finding searches the notes on disk fresh every time, so a new session checking the just-written note for consistency works as well as an in-context memory of writing it. A fresh session saves the accumulated, now-irrelevant context from the finished document, which a long-running session resends on every subsequent turn. The tradeoff is losing conversational flow if the user is deliberately building several tightly linked things in one sitting (a faction, its headquarters, and its founder, discussed together). So make this suggestion once per finished document, never as a requirement, and honor "let's keep going" without friction.
