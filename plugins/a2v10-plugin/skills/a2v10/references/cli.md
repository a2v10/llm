# CLI — principles (LLM-first)

## Working directory

Run `a2` from the **application root** — the project root, **not** the host folder or a module folder. The CLI resolves config, modules, and DB connection relative to the current directory; from the wrong folder it will not work.

## Availability

Before using it, make sure the `a2` CLI is available — check with `a2 --version`. It is a .NET global tool ([A2v10.CLI](https://www.nuget.org/packages/A2v10.CLI) on NuGet), one per machine; it requires the .NET SDK.

**The CLI's version is the version of `A2v10.Platform` the host pins** — for a new application, which has no host yet, the scaffold's. The CLI carries its own copy of the platform: `a2 view validate` loads a view through that engine, so a CLI of another version checks against an engine the application does not run.

Missing → install exactly that version:

```
dotnet tool install --global A2v10.CLI --version <version>
```

Installed with another version → do not change it; tell the user both versions. The tool serves every application on the machine, and bringing it and the packages to one version is the platform update (`update-platform.md`), done on the user's request.

An **unknown command or flag** that this skill documents means the CLI is older than this skill — another version than the host's, or a host below the scaffold. Either way it is the case above, not a missing command.

## Core principle: a CLI for the LLM, not for a human

Every call is isolated. The LLM gets only what the command answers. What it doesn't answer, the LLM doesn't know.

**The tool describes itself, tersely** — `a2 <group> <command> --help` gives the argument spelling and a one-line summary, and it is never out of date: when it and this file disagree about a name or a flag, the help is right and this file is stale. But a one-liner is not a contract. This file carries what does not fit there: the shape of the JSON that comes back, what each field means and what it does *not* prove, what a short phrase in the help actually covers, and the traps.

## What follows from this

**There is no:**
- `init` / `new` / scaffold — the LLM reads the references and writes files directly.
- Interactive prompts — an "Are you sure?" would hang. Never.
- ANSI colors — noise for the parser.
- `--json` as opt-in — JSON is always on.

**There is:**
- JSON output by default, always.
- Idempotency — safe to run twice.
- Verbose by default — the LLM needs completeness, not brevity.
- A full description of what changed, not just success/fail.
- Structured errors with `available` / actionable guidance.

## Response format

Success:
```json
{ "success": true, "data": { ... } }
```

Error:
```json
{ "success": false, "error": { "message": "..." } }
```

## Canonical table format

`schema.[Table]` — used everywhere: as a command argument and in responses.

Examples: `cat.[Agents]`, `doc.[Invoice]`, `cat.[Agent.Addresses]`.

Brackets are mandatory — a table name may contain a dot.

## Command `a2 app config` — project configuration

Returns application-level decisions that must be **written into CLAUDE.md** during onboarding of an existing project (SKILL.md §6 → `existing-project.md`), plus the list of modules.

```json
{
  "success": true,
  "data": {
    "multiTenant": false,
    "hostRoot": "WebApp",
    "modules": [
      { "prefix": "$admin",    "root": null },
      { "prefix": "",          "root": "MainApp" },
      { "prefix": "$meta",     "root": null },
      { "prefix": "$workflow", "root": null }
    ]
  },
  "error": null
}
```

- `multiTenant` — the **deployment mode**, not the schema. `true` implies a multi-tenant schema (a single-tenant application started in that mode simply fails); `false` proves nothing — an MT application may be deployed single-tenant. Never decide `TenantId` in tables or procedures from this flag; read it from the schema (→ `sql-procedures.md`).
- `hostRoot` — the ASP.NET Core host folder, a path **from the project root, without a leading slash** (same contract as a module's `root`); always present. The host is the opposite of a module: it has no `model.json`, **endpoints are never written there**, and you never build or run it yourself.
- `modules` — the list of application modules (see below).

`data` may contain other fields too — **not yours**: they serve other tools. Ignore them, read only `multiTenant`, `hostRoot` and `modules`.

**Errors.** `Root host not found` — the folder `a2` runs from has no host: no application here. Any other error is a host that is there and cannot be read — two host folders or two projects, an `appsettings.json` or `.csproj` that does not parse, a module `Path` to a folder that does not exist; the message names the file. Tell the user.

### `modules` — modules and routing

An endpoint URL may start with a module prefix: `/[$<module>]/<path>/<action>/<id>`. Each entry:

- **`prefix`** — the literal URL token of the module, **including the `$`** (`"$admin"`); `""` — the main application (no prefix).
- **`root`** — the module's source folder, a path **from the project root, without a leading slash** (`"MainApp"`). `null` — the module has no local folder.

From these fields the LLM builds two formulas:

- **URL** = `prefix` + `/<path>/<action>/<id>` — always (works even for `root: null`).
- **File** = `root` + `/<path>/...` → `…/model.json` — **only when `root` is not `null`**.

The `prefix`↔`root` mapping exists **only in this config**. The names are unrelated — never derive one from the other lexically (`$store` does not imply `StoreApp/`, nor a folder name a prefix), and never create a `$`-named folder on disk: the prefix is a URL token, the file system never contains it.

`root: null` → the module's endpoints exist only as a built artifact: they can be invoked and linked (the `prefix` formula), but **there is nowhere to write them — the source location physically does not exist**. Do not create folders for them.

## Commands `a2 db`

`a2` is the **only** door to a database, by design; this skill uses only `a2 db …`, and these
commands only read. Any other path (any tool, any language, any credentials you find) is forbidden;
applying the SQL this skill writes is the user's action (SKILL.md §4).

**Every `a2 db …` refuses to run against a system database** — see the guard under `a2 db info`.

### `a2 db info`

Where the connection points — which database every other `db` command reads, and which file to edit when that is the wrong one.

```json
{
  "success": true,
  "data": {
    "server": "localhost",
    "database": "StandardModules2",
    "source": "user secrets (secrets.json)",
    "exists": true,
    "platform": true
  },
  "error": null
}
```

- **`server`**, **`database`** — the target as the config spells it (`localhost`, `.\SQLEXPRESS`). The connection string itself is never printed: it may carry a password.
- **`source`** — the configuration layer that supplied the string, i.e. **the file to edit**: a path from the project root (`WebApp/appsettings.json`) or `user secrets (secrets.json)`. Never derive this from `hostRoot` — the string may come from secrets, and then `appsettings.json` is the wrong file to send anyone to.
- **`exists`** — whether that database exists on that server.
- **`platform`** — it carries the A2v10 schema; `false` on an existing database means it belongs to something else.

Nothing here says the schema is *current*: `platform: true` is not "agrees with your sources".

An unreachable server or a rejected login is **not** `exists: false` but `success: false` — an answer about the database versus no answer at all.

**System-database guard.** `Database=` resolving to `master`, `model`, `msdb` or `tempdb` fails this command and every other `a2 db …`; the error names the same file as `source`.

### `a2 db tables [schema]`

A list of tables grouped by schema. `schema` — an optional filter.

```json
{ "success": true, "data": ["cat.[Agents]", "cat.[Units]", "doc.[Invoice]"] }
```

### `a2 db table-columns cat.[Agents]`

Table structure. Conventions: `Id` — always PK, FK columns nullable.

```json
{
  "success": true,
  "data": {
    "columns": [
      { "name": "Id",    "type": "bigint" },
      { "name": "Name",  "type": "nvarchar(255)" },
      { "name": "Agent", "type": "bigint", "ref": "cat.[Agents]" }
    ]
  }
}
```

`ref` — the canonical table format.

### `a2 db referenced-by cat.[Agents]`

Tables and columns that reference the given table.

```json
{
  "success": true,
  "data": [
    { "table": "doc.[Invoice]", "column": "Agent" },
    { "table": "doc.[Order]",   "column": "Agent" }
  ]
}
```

## Commands `a2 endpoint`

Two grains. **`list`** enumerates the exposed surface — cheap, reads `model.json` only, works **before deploy**; it locates endpoints at task time. **`resolve-*`** resolves one element deeply — needs a deployed DB (see its caveat below); per-element depth, on touch.

### `a2 endpoint list`

Every endpoint across the application's modules — a flat array of **endpoint paths**, nothing else; a module endpoint carries its `prefix` (`$store/catalog/store`), the main app carries none. The path is a self-sufficient join key: the source (strip the prefix, look up that module's `root` in `app config` → `<root>/<rest>/model.json`), the runtime view (the same path plus an element name = the `resolve-*` route argument), and — via the procedure that resolves — the table. The list carries no model/table/section data on purpose: it stays compact at 150–200 endpoints, and everything else is reachable from the path.

```json
{ "success": true, "data": ["catalog/agent", "document/invoice", "$store/catalog/store"] }
```

Reads source only (no DB, no procedure call), so it works on a project that isn't deployed. **Does not correlate paths to tables** — that link is recovered per element on touch (heuristic + `resolve` + the procedure body); keeping the axes (`list` vs `db tables`) independent is what lets their mismatch flag a dead/renamed entity.

### The `resolve-*` family

One command per model.json section. Each resolves a single element the way the runtime sees it: which procedures and files it is bound to, and which model shape it returns.

**Two halves, two sources — and one of them may be stale.** The bindings (`route`, `view`/`template`, `sqlProcedures`) are derived from your `model.json`; `dataModel` comes from **invoking the deployed procedure**, i.e. it describes the database as it currently stands, which may be older than the SQL on disk. **Whether the two agree is not observable from here.** So a matching shape confirms the *deployed* procedure, not the file you just wrote, and a mismatch does not say which side is stale. Read it as the runtime's report on real state — it does not verify authoring.

One argument: `<route>` — the element's route: the `list` path plus the element name (`catalog/agent` + `edit` → `catalog/agent/edit`), carrying the `$prefix` for a module. E.g. `a2 endpoint resolve-action catalog/agent/edit`. **No `id`** — types come from the schema of the result sets (column metadata), not from data; an actual record is not needed.

`dataModel` is obtained by **invoking** the `load`/`index` procedure, so if it doesn't exist the command fails entirely (`success: false`, `error`) rather than returning a partial result.

**When to call — post-deploy, discretionary.** This is the verification half of the "wrote → verify" loop, not authoring-time: the procedures must already exist in the DB — the **module you edited** rebuilt so its bundle (`outputFile` in `sql.json`) is regenerated, and that script applied. Rebuild **just that module** — `dotnet build <root>`, the module's `root` folder (from `a2 app config`) — **never the solution**: a solution build also rebuilds the host (`hostRoot` in `a2 app config`) and fails when the user is running it (its output DLLs and port are locked), while the module build is untouched by the running host. (Whole-solution build belongs only to first-time setup, before the host has ever run → `new-project.md`.) Before deployment the command fails **by design** — that means "not deployed yet", not "broken". Calling it is not mandatory after every small change; the deploy may not be in the LLM's hands — then there is simply nothing to verify.

For now: the three renderable commands below. `resolve-command` (callables — the `commands`
section), `resolve-report`, `resolve-files` — **planned, not yet implemented**; until then read a
command's procedure binding straight from the `commands` section of `model.json`.

### `a2 endpoint resolve-action <route>` · `a2 endpoint resolve-dialog <route>` · `a2 endpoint resolve-popup <route>`

Renderable — `actions` (page), `dialogs` (modal), and `popups` (popup). **The output shape is identical**; the only difference is which model.json section to look the name up in (the command = a mirror of the section, not a difference in contract).

```json
{
  "success": true,
  "data": {
    "route": "catalog/agent/edit",
    "model": "Agent",
    "view":     { "route": "catalog/agent/edit", "file": "edit.view.vxaml" },
    "template": { "route": "catalog/agent/edit", "file": "edit.template.ts" },
    "sqlProcedures": {
      "load":   "cat.[Agent.Load]",
      "update": "cat.[Agent.Update]"
    },
    "dataModel": {
      "types": {
        "TRoot":  { "props": { "Agent": { "type": "TAgent", "len": null } }, "id": null, "name": null },
        "TAgent": { "props": { "Id":    { "type": "number", "len": null },
                               "Name":  { "type": "string", "len": 100 },
                               "Store": { "type": "TStore", "len": null } }, "id": "Id", "name": "Name" },
        "TStore": { "props": { "Id":   { "type": "number", "len": null },
                               "Name": { "type": "string", "len": 100 } }, "id": "Id", "name": "Name" }
      }
    }
  },
  "error": null
}
```

- **`route`** — the resolved element's **semantic route**, prefix-aware (`$store/...` for a module, none for the main app); it echoes the argument and is the currency `list` speaks — **not a filesystem path**.
- **`model`** — the main editable object; other root props (lookup lists for combos) are not the entity.
- **`view`/`template`** — `{ route, file }`: `route` — the same value as the top-level `route` (each block is self-contained), **not the file's folder**; `file` — the real name with extension. `template.file` — the **source to edit** (`.ts`; if absent — `.js`), not the compiled `.js`. There is deliberately no existence check: a missing or misnamed file is surfaced by `build`, not by resolve.
- **`sqlProcedures`** — verb (lowercase) → the real SQL procedure name the runtime will call, ready for `CREATE OR ALTER` (schema without brackets, like the `cat.[T]` canon). The set depends on the element: `edit` → `load`+`update`, no `index`. Explicit and derived are not distinguished — the name is what's needed, not the origin.
- **`dataModel.types`** — the type tree the runtime generated from the result-set schema; a 1:1 projection of the platform model description. Each prop has `type` + `len`: `len` = `null`, except for a string with a given length (`"string"`, `len: 100`). Primitives — lowercase (`number`/`string`/…); a named type — `T…`; an array → `{ "item": "T…" }`. `id`/`name` are always present (`null` when absent, as in `TRoot`). This is what you cross-check XAML binds against and what your SQL markers were supposed to return.
- **`dataModel.filters`** — per root array, the filters the procedure echoed in `$System` via `!Filter` (`sql-rules.md`): filter name → `{ type }`, where `type` follows the marker form — `value` (scalar), `period` (the `Period.From`/`Period.To` pair as one node), `reference` (+ `refType`: the `T…` it points to). Absent when the procedure echoes none — an `edit` has no filters by nature. These are the names the view's `FilterItem Property="…"` and `{Bind …Filter.<name>}` must use; a name not here is not a filter, whatever the view binds.
- **`$meta` in a slot** — `model`, a `sqlProcedures` verb, `view.file`, `template.file` — means the slot is built by another component and has no file behind it (SKILL.md §3, *`$meta` → not yours*). An element `model.json` does not declare may still resolve this way. For such an element `dataModel` is the shape handed to you — the only source for your binds, and the stale caveat above does not apply to it.

## Commands `a2 view`

### `a2 view validate <view-file>`

`a2 view validate --help` lists what it checks and how the argument is spelled. What the help does **not** say:

- **It is the authoring-time check.** Sources only — no database, no build, no deploy — so it answers on the file you have just written, and it is the only command here that does. Run it on every view you write or edit. Everything else in this CLI reports deployed state.
- **The argument is an endpoint address, not a filesystem path** — the same addressing as everywhere else (SKILL.md §3), with the view file in the last segment: `[$<module>/]<endpoint-path>/<view-file>`. Both `catalog/agent/index.view` and `/$store/catalog/item/edit.dialog` are right; the module folder on disk (`MainApp/catalog/…`, `StoreApp/…`) is not — a source folder never appears here.
- **The last segment is the file, not the element.** `view:` in `model.json` names that file (`index.view`); the element name (`index`) is what `resolve-*` takes and here it names a different file or none. Not found → the message echoes the path it tried, so you can see which of the two you wrote.
- **One problem per run** — the first; instantiation stops there. Re-run after each fix.
- **What the help's short list means exactly.** Malformed markup — the message carries line and position. Unknown element / property / enum value — named with the engine's own type (`Class A2v10.Xaml.Bogus not found`, `Property Border not found in type A2v10.Xaml.Grid`, `Invalid enum value 'Sometimes' for 'CommandBarVisibility'`); so an element, property or enum value you **invented** cannot survive this command (SKILL.md §5, *don't invent platform surface*). "Missing includes" — the `Components` file must resolve, and errors *inside* the dictionaries it pulls in are reported too.
- **What it stays silent about**, beyond the bindings the help mentions — each still fails silently at runtime:
  - **attached properties** — `Toolbar.Alignn="Right"` passes; only plain properties are resolved against the type;
  - **`<Component Name="…"/>`** — the dictionary file is verified, a name missing inside it is not;
  - **whether an element belongs in that container** — enforced only where the container's child collection is typed narrowly (a `DataGridColumn` under `<Toolbar>` fails the cast); a well-typed but nonsensical child passes, `<ComboBox>` inside `<Toolbar>` included.