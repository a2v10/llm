---
name: a2v10meta
description: >
  A2v10 endpoints declared in metadata.json (catalog, document, journal,
  report) and deployed with the a2 CLI.
  USE if the project contains metadata.json files, or the request mentions
  metadata.json, metaendpoint, metadata-driven, or a2 meta.
  ALSO USE, ahead of the a2v10 skill (it matches the same request on the
  word A2v10), when asked to create or start a new A2v10 application and
  the folder has no model.json and no metadata.json yet, unless the request
  already says classic: this skill asks whether metadata-driven or classic;
  classic then hands off to the a2v10 skill. Also ahead of it when the
  project contains metadata.json files and has no CLAUDE.md: the
  onboarding is this skill's.
  Endpoint folder without metadata.json: a2v10 skill.
  Platform build 8681.
---

# A2v10 Metadata-Driven Skill

## 1. What a metaendpoint is

Every A2v10 application is metadata-driven. A **metaendpoint** is an endpoint declared by its `metadata.json`: the platform generates schema, behavior and forms from that file.

**The marker is `metadata.json` in the endpoint folder.** Present → this skill; it is the only entity here. Absent → not a metaendpoint, not ours. No flag inside any file.

Absence decides because it has exactly one meaning: an endpoint folder is never without one (§4). Nothing is inferred from the other files in the folder — whatever else lies there is a materialization question, not an ownership one → `references/materialize.md`.

The engine does not distinguish endpoint types: the distinction is ours, and it exists to route between the two skills without asking.

## 2. Tooling

One CLI, **`a2`**, in the form `a2 <object> <action>`: it reads the project and applies metadata to the database. Whether an application is metadata-driven at all is its answer too, not a file in the repository. → `references/cli.md`

**Windows: PowerShell 7+ (`pwsh`) is required — check `$PSVersionTable.PSVersion` before any work.** Windows PowerShell 5.1 lacks what commands are written in by default — `&&`/`||`, `?:`, `??`, and its `>` writes UTF-16 — so they fail and get patched turn after turn. Below 7 → stop, tell the user why and the install command: `winget install --id Microsoft.PowerShell --source winget`.

## 3. Mechanics

An endpoint is **one model** — one business entity the engine processes as a single unit, backed by one or more related tables. A document with its rows is one endpoint, not two; that is why addressing stops at the endpoint and never reaches inside.

- **URL = `/[$<module>]/<kind>/<endpoint>/<action>/<id>`** — the platform's addressing model: `/document/waybillin/edit/2222`, or `/$admin/document/waybillin/edit/2222` inside a module.
- **`$<module>`** (optional) relocates the path's root — a `$`-prefixed segment is the one thing the runtime interprets. Modules and their roots come from `a2 app config`.
- **`<kind>/<endpoint>`** locates the folder. For a raw endpoint both segments are opaque — free names the runtime does not read. **For us the first one is neither free nor opaque**: `kind` is the parent folder name (`catalog/agent/` → `catalog`), it comes from a fixed set, and it is **interpreted** — it decides what gets generated. → `references/kinds.md`. A kind may also have **aliases** — more folders of it, named in `app.json` (`"aliases": { "document": ["sale"] }`): `sale/invoice/` is of kind `document` and is addressed `/sale/invoice`, never `/document/invoice`. Other first segments are possible in an application; they are not ours — pay them no attention.
- **Endpoint** = a `<kind>/` subfolder. → `references/metadata.md`
- **`<action>` and `<id>` are never authored.** For a raw endpoint an action is an element name, freely declared. For a metaendpoint the set is **fixed and interpreted** by the runtime (`index`, `edit`, …) and declared nowhere — you will not find it in `metadata.json`, and there is nothing to add there. The names surface in exactly one place: `model.json`, and only for an artifact that has been materialized → `references/materialize.md`. **What you write in `target` and in the `endpoint` key of `menu.json` (version >= 8673) is `/<kind>/<endpoint>`.** Only the menu completes it; a page address anywhere else is full — a `Navigate` in a materialized or classic view is `/<kind>/<endpoint>/index/0`, and one with no action is an error.

## 4. Must — break it and it does not work

- **The schema is converged, never edited.** It comes from `metadata.json` through `a2 meta deploy` — the same sequence the runtime runs. Do not write DDL to fix it: a change made by hand is invisible to the deploy hash, so the drift is silent and stays. What deploy will not do by itself — drops, narrowing, renames, changes to data — is proposed in `diff.sql` or written as a data migration, and **the author applies it**. → `references/deploy_and_migrations.md`
- **Generated files are products, not sources.** `deploydatabase.sql` is regenerated from the metadata byte for byte, `app.sql` and `full.sql` are assembled from their `sql.json` on every deploy; an edit inside any of them is gone on the next one — fix the source it came from. `diff.sql` is a proposal — never execute it as part of a task.
- **`model.json` decides which layer serves a folder, not the folder's parent.** No `model.json`, or `"model": "$meta"` → the metadata layer, and a missing `metadata.json` or `{}` is an error. Any other `model` → a classic folder, under a `<kind>/` too, and not yours. → `references/classic.md`
- **Every `metadata.json` says where its shape comes from, explicitly.** One axis, three keys: `table` — its own table; `storage` — a table declared elsewhere that it writes into; `surface` — a shape it only reads. **The folder decides which of them is legal** (`document`, `catalog`, `journal` — one of `table`/`storage`; `report` — `surface`; everything else — `table`), **the file decides which one is used**. No defaults, never two, never none. → `references/metadata.md`, checks → `references/validate.md`
- **A document is what the menu opens; an operation is what is switched inside an open document** — an entry of the document's `operations`, one `<op>.operation.json` holding its `post` and nothing else. waybillin / waybillout / waybillmove are three documents over one table, not three operations: nobody switches a receipt into a transfer. → `references/document.md` → «`document` — таблиця й операції»
- **A document over `storage` owns no table, therefore declares no structure** — only behavior. It is not a rule to remember: it is the file that wrote `storage` instead of `table`.

## 5. Discipline — orthogonal to the engine

§4 is the engine's contract; this one is yours. Nothing here fails loudly — a metaendpoint that renders proves only that it rendered.

- **Do not invent surface.** The loader does not reject an unknown key: it drops it silently, so a misspelled or invented key gives no error at runtime and no effect — the endpoint works, your rule is simply not there. `a2 meta validate` rejects it (version >= 8670): run it on the endpoint you edited. Not in `references/`, not in an existing `metadata.json` → it does not exist. What is caught before deploy, and what is not → `references/validate.md`.
- **Write `$schema` in every `metadata.json`.** The pointer is relative to the application — `"../../@schemas/metadata-endpoint-json-schema.json#"`; which file per kind → `references/kinds.md` → Kinds (`menu.json` and `app.json` have theirs). **That folder is not yours to write and is not kept in this skill:** the `A2v10.App.Assets2026` package lays it into the project, so it is there after the first build and moves with the package on update. What it buys is what the bullet above says the loader will not give you: a key written into the wrong place, or spelled in the wrong casing, is marked in the editor as you type; `a2 meta validate` reads the same schema. It checks the shape of the file, not whether the declaration is right — the rules are here and in `references/`.
- **Two markers in `references/`, and they say different things.** 🟡 — the decision is provisional; the form may still change. 🚧 — the form is settled and **the platform does not execute it yet**. A 🚧 surface is written down so the decision is not taken twice, not so it can be used: never put it in a `metadata.json`. Say which construct is missing and stop there — the norm names no substitute, and one improvised in its place is invented surface (above).
- **A rule marked `(version >= N)` needs the platform at build N or later.** The build is the last number of the `A2v10.Metadata` package the host project references (`10.1.8667` → `8667`). Read it there each time the marker matters; never carry it over — the user updates packages without telling you. Below N the loader does not know the construct and drops it silently (first bullet): do not write it; tell the user which rule needs which build and that the packages must be updated — updating them is not yours (`references/cli.md`). A rule without the marker holds on any build.
- **An endpoint with no files of its own is finished, not unfinished.** Every scaffolder you have ever seen generates once and lets go, so a folder holding only a `metadata.json` reads as a draft and invites XAML or SQL "so that something is there". A file exists **only** because that artifact was ejected on purpose; a file with nothing behind it is an error, not a spare. → `references/materialize.md`
- **Declared is not reachable.** The rule above is about the files inside the folder; this one is about the application around it. An endpoint no `menu.json` item names loses its **own entrance**, not its existence — a catalog still opens in a Ref lookup, and records are still created there — but nothing leads the user to its register, and nothing says so: deploy succeeds, validation passes, the URL works when typed by hand. Every endpoint you declare, you also place → `references/menu.md`.
- **A document over `storage` does not describe its entity completely, and must not try.** Every file you have seen elsewhere is self-contained, so repeating `fields` from the table's owner will feel like completeness. Those keys are read by nobody and reported by nothing: the endpoint works, and the copy quietly rots next to the original.
- **Mojibake instead of Cyrillic means the file is not UTF-8 — its content never reached you.** `Ð¿Ñ€Ð¸`, `?????`, `���` where words belong: the bytes were decoded wrong, and the text is unrecoverable from what you hold. **Do not edit that file and do not write it back** — saving makes the corruption permanent. Tell the user to re-save `<path>` as UTF-8, wait, **re-read it**, then continue. Never convert it yourself.
- **Do not carry priors from 1C, Frappe or an ORM.** This format splits what they merge, and the merged reading drifts back under pressure.

## 6. Workflow

1. **The project has a `CLAUDE.md`** → read it first, before any action. What it fixes, do not ask again.
2. **No `CLAUDE.md`** → onboarding, exactly once → `references/onboarding.md`. It forks there on one check — **are any endpoints already declared?** — because an application that exists must never have the shell written over it.

   **Open the project with `a2 app config`, never with the file tree** — it is what says where the files go (`hostRoot`, `modules`). Reading that off the tree is guessing.

Unsure → ask; never guess.

## 7. Dispatch — find the task

| Action | Go to |
|---|---|
| create an application — the user has not said metadata-driven or classic → ask; classic → the `a2v10` skill | `references/onboarding.md` |
| create an endpoint — which kind is it | `references/kinds.md` → `references/metadata.md` |
| add or change a field | `references/metadata.md`; its type (domain) — `references/types.md` |
| set initial values, or how a reference is picked | `references/metadata.md` |
| turn on a trait | `references/metadata.md` |
| make a field required, conditional, computed (get / set), inherited | `references/rules.md` |
| add a document over a shared table, or operations switched inside a document | `references/document.md` |
| spread a kind's endpoints over several folders (hundreds of documents) | `references/kinds.md` → aliases |
| make a document or an operation post into a journal | `references/document.md` → `references/journal.md` |
| create a document on basis of another (a return from a shipment, a payment from an order) | `references/document.md` → `basedOn` |
| a button on a document card that fills it by the author's procedure (rows from the ledger) | `references/document.md` → `fill` |
| declare what a journal stores | `references/journal.md` |
| number documents with a series | `references/kinds.md` → `references/document.md` |
| declare a chart of accounts | `references/accplan.md` |
| declare a ledger, make a document post double-entry | `references/ledger.md` |
| declare a report over a journal | `references/report.md` |
| attach a print blank to an endpoint | `references/print.md` |
| lay out a form | `references/forms.md` |
| eject / materialize | `references/materialize.md` |
| the application has classic folders (`model.json` with procedures) — live beside them, reference one, move one onto metadata | `references/classic.md` |
| apply metadata to the database, plan a migration | `references/deploy_and_migrations.md` |
| wire app navigation | `references/menu.md` |
| open the application to the user's model (MCP) — which entities it sees, what it is told, how to connect | `references/mcp.md` |
| restrict access — declare roles, grant verbs, hide a menu item | `references/permissions.md` — roles, `grants`, the menu filter and the gate in the SQL work (`useGrants`); 🚧 the boundary (which store) and the toolbar flags do not: read it before promising either |
| manage users — create one, set a password, assign roles, block | `references/permissions.md` → `/admin/user`: the platform's own screen; the application writes only its menu item |
| add or change localization keys | `references/localization.md` |
| check metadata before deploying | `references/validate.md` — `a2 meta validate <endpoint>`, one endpoint at a time |
| check that the application does what was asked — write a scenario | `references/tests.md` |
| build the application and bring up its database | `references/onboarding.md` → Phase 3 |
| call the CLI, read its output | `references/cli.md` |
| update the platform — CLI and package pins; the build's `A2V0001` warning | the `a2v10` skill's update-platform procedure, with **this** skill's `scaffold/` as the reference: it pins `A2v10.Metadata`, `A2v10.Metadata.Xaml` and `A2v10.Mcp`, which that skill's scaffold does not. An application without `A2v10.Mcp` does not get it with an update: opening `/mcp` is its own task (`references/mcp.md`). Crossing 8671, the application also takes from the scaffold `UseAppMetadataXaml()` in `Startup.cs` and `MainApp/_sql/platformid.sql` first in `WebApp/sql.json`, with the type of its `app.json` `platformid` |

**No row matches?** Do not force-fit. Route by what you are declaring: the shape of a record → `references/metadata.md`; a rule tying its fields together, or a value computed from them → `references/rules.md`; what it looks like on screen → `references/forms.md`. Still unclear → ask.

**Materialized artifacts** — XAML, SQL, `template.ts` — are written in the **`a2v10`** skill's formats; their syntax is that skill's job, not this one's. Which artifact is materialized at all is stated in `model.json` → `references/materialize.md`.

