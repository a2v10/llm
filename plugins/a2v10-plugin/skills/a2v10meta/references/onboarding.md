# Onboarding — from a request to a running application

Reached from `SKILL.md` §6 when the project has no `CLAUDE.md`. It ends with `CLAUDE.md` written; from then on every session takes step 1 of the workflow instead and never comes back here.

## Which way this goes — one check

**Are any endpoints already declared?** A `<kind>/` subfolder with a `metadata.json` in it, or any endpoint folder with a `model.json` — a classic one, `references/classic.md` — under a module root from `a2 app config`. A folder with no host yet has none: there `a2 app config` answers `Root host not found`. Another error is a host that is there and broken — it says what is wrong; tell the user.

- **none** → **a new application.** Everything below applies as written.
- **some** → **an application that exists and was simply never recorded.** Nothing is being created: **do not copy `scaffold/`, do not touch a declaration that is already there.** Missing are `CLAUDE.md` and `DOMAIN.md`, and nothing else — except in a classic application whose host does not reference `A2v10.Metadata`: it also needs the package and `services.UseAppMetadata()`, as `scaffold/WebApp` has them. Name both to the user; the host project is theirs.

A missing `CLAUDE.md` says nothing about whether the application exists — it is written by this file and by nobody else, so an application built by hand has never had one.

### When the application already exists

Phase 1 changes its subject: nothing is being designed, so nothing is proposed. Read the declarations and **state back what you understood** — what the application is for, what each entity is, which words the domain uses for them. The gate is the same single one: the user corrects that reading and agrees to it.

Files written by hand are where a file in another encoding turns up. Mojibake instead of Cyrillic in one means its content never reached you: do not read the application off it, do not edit it or write it back, and do not convert it — tell the user to re-save `<path>` as UTF-8, wait, re-read it, then continue.

What the reading cannot recover is exactly what these two files are for. The declarations give the entities and their kinds; they do not give the purpose, the customer's vocabulary, the boundaries, or why anything was decided that way. Those come from the user, and asking for them is the whole conversation.

Then Phase 2, **steps 5 and 6 only** — `CLAUDE.md` and `DOMAIN.md`. Phase 3 is skipped: the application already runs, and deploying is a task of its own, on request.

## Two phases and one gate

Phase 1 is a conversation and writes **nothing** to disk. Phase 2 writes **everything**. Between them sits a single approval — on the domain structure, not on files. Once it is given, do not ask again: not per folder, not per entity, not per file.

## Phase 1 — agree the domain structure

**One question at the start.** A bare application, or an application *for* something?

- a purpose is named ("a warehouse", "stock tracking with reports") → continue here;
- no purpose ("just an A2v10 metaapplication") → go straight to Phase 2 and write the shell only, no endpoints;
- a purpose is named but too vague to model ("an app for accounting") → settle what it actually does first. A domain you cannot name you cannot classify.

**Propose the structure — do not interrogate.** The request already carries most of the answer. Restate the domain and lay out the entities you infer, each with its kind, and settle every choice yourself, naming it in the proposal as yours. The proposal ends with one question — does this match? A list of questions here is the wrong move; a proposal the user corrects is the right one.

**What the request needs, and nothing more.** Every entity you propose answers something the user said. One nothing in the request calls for — a transfer because there are several stores, VAT rates because the example has them, a report nobody asked for — is neither proposed nor asked about: the user adds it later as an ordinary task. A guess offered as a question is still a guess. This cuts entities of the domain, not what a document carries by default: documents are numbered (`autonum`) without being asked.

This step is **classification, not design** — the kind list is closed (`references/kinds.md`). Read the request against it:

- "приход, расход, перемещение" are **three documents** — three menu items, nobody switches a receipt into a transfer. They share one table — the root, each document over `storage`; a document gets its own table only for a different meaning that shares no journal with the root's documents (`references/document.md` → «`document` — таблиця й операції»). **Operations** are what the user switches inside one open document ("от поставщика", "безвозмездное получение"): one form, one register, several postings, one direction — a document with `operations`; money or goods coming in and going out are two documents even with the same form;
- stock levels, balances, debts are a `journal` — never a table someone writes into directly;
- "отчёты" are `report` endpoints over a journal surface;
- everything that is just a list of things — goods, warehouses, units, counterparties — is a `catalog`.

Propose the **application name** here as well: it becomes the folder, the project and the database name.

**Then state the list once more, compactly, and wait.** That agreement is the gate.

## Phase 2 — write it

No further questions. In this order — and `examples/warehouse/` is what the result looks like when it is done: one declaration file per folder, nothing else. Its entities are its own: take the form of its files, not its list.

1. **Shell.** Copy `scaffold/` into the project directory — the directory itself (`cp -r scaffold/. <dest>`), since a bash `*` glob skips the dotfiles: `MainApp/`, `WebApp/`, `Tests/`, `AppName.slnx`, and `.gitattributes`, `.editorconfig` — LF line endings, UTF-8 without BOM. Rename the solution file to `<AppName>.slnx`. Replace `{{AppName}}` in every copied file (`WebApp/appsettings.json`) and `{{Year}}` with the current year. The scaffold is already a metaapplication — the host carries the `A2v10.Metadata` and `A2v10.Metadata.Xaml` packages and registers `UseAppMetadata().UseAppMetadataXaml()`; nothing else is needed to make `metadataEnabled` true. Without `UseAppMetadataXaml()` data is served, and every generated page is refused (version >= 8671). It also opens `/mcp` to the user's model (`UseMcp`, the `A2v10.Mcp` package, `Mcp:PublicUrl` and `Application:PublicUrl`): what the model sees is step 4.

   **`{{BlobPath}}` — the folder for files** (`BlobStorage:Path` in `WebApp/appsettings.json`): images and attachments the users upload; tables keep only their ids. Choose it by these rules, without asking:
   - an absolute path, forward slashes: a relative one resolves against whatever folder the host process starts in;
   - outside the project folder and outside the repository: the files are data, not sources — inside, they would be committed, and lost on a clone;
   - one folder per application, next to the repository that holds the project, or next to the project folder when it is in none: `<parent of that folder>/<AppName>.Blobs`.

   The folder need not exist — the first upload creates it; the host process must be able to write there. Tell the user the path in the hand-off. On a server the folder is the deployment's choice, in that server's `appsettings.json`; it goes into the backup together with the database — rows and files are one whole, neither restores without the other.

   **Package versions stay as the scaffold pins them** — they are the platform generation this skill is written against. Do not look them up on NuGet: an application above the scaffold reads, to the update procedure, as a stale skill (SKILL.md §7 → update the platform). `A2v10.CheckUpdates` in `MainApp` warns at build time when a newer generation is out.

   **Then `MainApp/app.json`** — what is true of the application as a whole and no endpoint can state: `platformid` — the identifier base the database rests on, one of `bigint`, `int`, `uniqueidentifier`; write `bigint` unless the customer said otherwise. The same type goes into `MainApp/_sql/platformid.sql` — the scaffold's file creates `dbo.platformid` from `bigint`; change both together, or neither. That file runs first in `full.sql` and is the only creator of the type (version >= 8671); afterwards the database is the fact, a different `app.json` value fails the load, and the type is never changed. And `useGrants` (→ `references/permissions.md`). Leave `useGrants` off while the application is being written. Turned on, it closes every endpoint a role has no `grants` line for — the menu entry disappears and the URL is refused — for everyone but the admin.
2. **Endpoints.** One folder per entity under its kind, one declaration file in each. Write them in dependency order — enums → catalogs → journals → autonum → documents (the root of a shared table first, then the documents over it) → reports — so that every `target` written points at something that already exists.
3. **Menu.** `MainApp/menu.json` — until an endpoint is named there, nothing leads the user to it. Its sections and their order come from the words the customer used; what goes in and what never does → `references/menu.md`. `appTitle` is set here too.
4. **MCP.** `MainApp/mcp.json` — the scaffold's is empty; list every catalog, document and report the menu opens, and every catalog or chart of accounts a field or a report dimension of a listed entity refers to; `MainApp/mcp-instructions.txt` — what the application is, in a few lines → `references/mcp.md`. Nothing checks these files before the user's model connects, so compare the list with the menu and the documents' references yourself.
5. **Localization.** Generated screens are labeled with keys, not text — a field with `@[<FieldName>]`, an entity with `@[<Model>]`, a report with `@[Reports.<folder>]` — so every field, entity and report that reaches a screen gets a line in `MainApp/_localization/_default.<lang>.txt`. `<lang>` is the application's language: `Globalization:Locale` in `WebApp/appsettings.json` (the scaffold's `uk-UA` → `uk`); an application in another language changes that value (version >= 8679). The scaffold carries `_default.uk.txt` and `_default.en.txt`: keep the file of the application's language and delete the other; for a third language, rename one of them after it (`de-DE` → `_default.de.txt`) and translate it. What is still untranslated is listed after the build (Phase 3).
6. **`CLAUDE.md`** — the record of what was agreed (below).
7. **`DOMAIN.md`** — one entry per entity (below).

### `CLAUDE.md`

```markdown
# CLAUDE.md — <AppName>

## Platform

Metadata-driven **A2v10** application — always use the `a2v10meta` skill.
Per-entity domain knowledge lives in `DOMAIN.md`.

## What this app is for

<one paragraph, in the words the customer used>

## Vocabulary

<only where the customer's word differs from the entity name>

## Boundaries

<what this business does NOT do — "серийники не ведём", "партий нет">

## Decisions

<what was chosen and why, where it is not derivable from the files>

## Project structure

<AppName>/
  MainApp/   — the application (metadata, localization, sql)
  WebApp/    — ASP.NET Core host
  Tests/     — scenarios in Tests/scenarios; the rest is the shell
```

**No platform nouns in this file.** A table, a column, a schema, a procedure name here means the line is misplaced: either it is the platform's business — and then it is invisible at this level — or it is a fact about one entity, and then it belongs to that entity's declaration.

### `DOMAIN.md`

One entry per entity: heading = entity + kind, second line = the endpoint folder, then the meaning.

```markdown
## Товары — catalog
catalog/item

Что храним и продаём. Партий и серий не ведём — остаток считаем по складу
и номенклатуре, глубже не режем.
```

No fields, no types, no columns: they live in the declaration, and a copy here rots. Write what the code cannot say — the role in the business, the invariants, what deliberately does not exist.

The folder line is what separates the two files: a statement about **one** entity has an address and goes here; a statement about the whole application has none and goes to `CLAUDE.md`.

## Phase 3 — bring it up

1. **Build** — `dotnet build WebApp`. The build generates `WebApp/_sqlscripts/full.sql` — the platform's scripts plus the application's two (`deploydatabase.sql`, empty until the first deploy, and `app.sql`) → `references/cli.md` → «`a2 meta deploy` і `--full`».
2. **Validate every endpoint you wrote** — `a2 meta list` gives the addresses, `a2 meta validate <endpoint>` assembles one of them and throws the result away. It writes nothing and reads no database, so it is the one gate that costs nothing and it belongs here, before anything is created: a declaration that does not assemble is found now, not by the user in a browser. One error per run — fix it and run the endpoint again. → `references/validate.md`
3. **Translate what is missing** — `a2 localization validate <locale>`, the locale of `Globalization:Locale`, lists every key the application shows that `_default.<lang>.txt` does not translate, with the endpoints and files that use it. Translate the whole list and run it again until `missing` is empty (version >= 8679). → `references/cli.md`
4. **Hand the database to the user** — creating it is theirs, not yours. Tell them exactly one thing: create an empty database `<AppName>` on the server from `ConnectionStrings.Default` in `WebApp/appsettings.json`. Then wait until they say it is done.
5. **Deploy** — `a2 meta deploy --full`, then `a2 meta deploy`. The first puts the platform into the empty database; the second deploys the metadata, which the first cannot: the empty `deploydatabase.sql` of the scaffold is not generated against an empty database (→ `references/cli.md` → «`a2 meta deploy` і `--full`»).
6. **Hand off.** Say it is ready, give the address (`Application:PublicUrl`) and the login `admin@admin.com` / `Admin`, and the two commands that connect the user's model, as `references/mcp.md` → «Підключення» shows them; then stop. The first login asks for the user's own password; until it is set the connector is refused — say so (version >= 8675). **Do not run the application**: starting the host is the user's job, in their own environment, where they can see and stop it.

**Scenarios are not part of onboarding.** One is written when a requirement states an outcome, not a structure — and runs `dotnet test`, which creates `<AppName>_Test` on the user's server (→ `references/tests.md`).

## Done

The shell builds, the database holds the platform schema plus the deployed metadata, every endpoint is reachable from the menu, `CLAUDE.md` and `DOMAIN.md` record what was agreed. Every entity afterwards is an ordinary Dispatch task (`SKILL.md` §7), each one reading `CLAUDE.md` first.
