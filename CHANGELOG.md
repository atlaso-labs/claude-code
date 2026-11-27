# Changelog

## [0.1.21] - 2026-11-27

When this device stops syncing, the start-of-session notice now says why and what to do, with the date it stopped. It shows again at most once a day until the device is connected again (once a week, and at most four times, when you chose it, such as removing the tool or signing the device out). If several tools share the device, you see one sign-in notice a day, not one per tool.

If the device's sign-in expired, Atlaso may open a browser window so you can approve this device again; you can also run `atlaso connect`. This happens at most once a day and three times in total, and never for a tool you removed or a device you signed out.

Notes an older version of Atlaso kept only on this device are no longer stuck there. Older versions didn't record which Atlaso account a note belongs to, so Atlaso asks first: run `atlaso held` to see them and add them to your account. A reminder appears at most once a day while there are some, and goes quiet for 30 days if you say not now.

Notes are kept for the right account: a note saved while this device was connected to one Atlaso account is never uploaded to a different account connected later. It stays on this device and uploads if you connect the first account again.

Secret masking now catches passwords in more connection strings and keeps an exact blank such as `REDACTED` as written.

Atlaso is free on every tool and device, and the plugin no longer mentions Atlaso Pro or asks you to upgrade. If an Atlaso server still answers with an older plan rule, the plugin behaves as before, and its notice now says that Atlaso is free with no device or tool limit, that you can run `atlaso setup` again, and that support@atlaso.ai can help if sync stays unavailable. The Atlaso `ambient` tool and connecting a device say the same.

Three more credential formats are redacted before a note is saved or shown to the AI: a Google API key that ends in "-", Google's "AQ." authorization keys, and Atlaso browser tokens that start with `atbt_`. The secret filter's running time now grows in step with the length of the text, so a very long turn can no longer hold up a hook in the filter; its other results are unchanged.

Background sync no longer asks the Atlaso server for your Ambient Memory context again when it was checked in the last 5 minutes (for example by session start). Session start still checks with the server every time.

When the plugin searches your Atlaso memory for a prompt, a password, API key, token or private key in that prompt is now replaced with a `[REDACTED:...]` marker before the search goes to the Atlaso server. A prompt with nothing to redact is searched exactly as before.

## [0.1.20] - 2026-10-27

Faster memory on the first prompt after a break. After more than 10 minutes without a prompt, the plugin used to check your plan with the Atlaso server and only then ask it for memory: two trips to the server before the prompt. It now makes one trip. The server sends the plan check together with the memory, and the plugin uses the notes only if that check says this tool is still connected. When the Atlaso server does not answer in time, the search of notes on this device now uses only the main words of your prompt and has its own time limit, so the hook finishes in time, often with notes from this device, instead of being stopped with none. Each recall also writes one timing line on this device (stage names and milliseconds only, never any text from your prompts or notes) to `health/recall-timing.log` in Atlaso's folder. Nothing uploads it. `ATLASO_HOOK_TIMING=0` turns it off.

## [0.1.19] - 2026-10-24

Atlaso keeps itself up to date. At most once a day, session start asks the Atlaso CLI to check for a newer release in the background; the hook returns at once and never waits on the network. The CLI checks a new release against its published checksums before it replaces itself, then updates this plugin through Claude Code's own `claude plugin update` command. Atlaso never edits your Claude Code settings file and never accepts anything on your behalf: if Claude Code asks you to confirm a plugin command, the update waits for you. `atlaso update --off` or `ATLASO_NO_AUTO_UPDATE=1` turns it off, and Claude Code's own update opt-outs are respected.

## [0.1.18] - 2026-10-22

Memory arrives whole. Claude Code replaces any hook text over 10,000 characters with a file path and a 2,000-character preview, which often left the AI with less than one complete note. The recalled-memory block now stays under 9,000 bytes: notes are added whole, most relevant first, a note's short form is used when the server sends one and only that fits, and a closing line says how many notes did not fit and that the Atlaso recall tool can show them. A recall that already fits prints exactly as before. A session-start brief over that size is not sent.

Privacy: the recalled-memory block no longer contains your Atlaso user id (its header says "you"), and a password, API key, token or private key saved inside a note is replaced with a `[REDACTED:...]` marker before the note reaches the AI; the rest of the note is still shown.

## [0.1.17] - 2026-10-01

Hooks never hold up a prompt. Each Atlaso hook now stops on its own well inside Claude Code's time limit: recall gives up after 2.5 s (the Atlaso server gets 1.5 s of that, then notes come from this device's cache), saving a finished turn hands the work to a background process and returns at once, and session start stops within 2.5 s. When a hook stops early it adds no memory rather than part of a block. The plugin no longer sets up its Python runtime inside a hook: `atlaso setup` now prepares that runtime before it reports the tool ready, so the first prompt gets memory; if the runtime is still being prepared (for example right after the plugin updates itself), that prompt runs without memory, Claude Code shows a warning saying so, and `atlaso status` says whether the next prompt will get memory and what to run if setup failed. Each skip is counted on this device as a time, tool and reason, never any text, and `atlaso status` shows the count for the last 24 hours.

A finished turn is now written to this device before any network call, so a slow Atlaso server or a hook stopped at its time limit can no longer lose it: a turn that could not be saved in time waits on this device and is saved by the next turn's hook, once.

A turn saved on this device is uploaded only by the tool that captured it, after that tool's own plan check. Another Atlaso tool syncing on the same machine no longer uploads it, so a tool that is local-only on your plan keeps its turns on this device.

Reconnecting a saved device renews that same device. Atlaso now keeps a reconnect proof, issued when you connect, in the owner-only auth file on this device and sends it when this device reconnects. A connection saved before this release, or one whose proof has expired, is renewed after you approve the link that opens in your browser; it keeps the same device identity. Atlaso now has no device or tool limit.

## [0.1.16] - 2026-09-30

Security fixes (batch B1). A saved note can no longer add lines to the injected memory block or fake its start or end, and invisible control, zero-width and bidirectional-override characters are removed from recalled notes. Ordinary notes print exactly as before, tabs and emoji included. The plugin's Python runtime now installs only the exact dependency versions in its lock file.

## [0.1.15] - 2026-09-26

Dated recall lines. Each note in the injected memory block now starts with the latest UTC day you stated it, for example `- [Aug 14] use bun`. A note rewritten later by server-side enrichment keeps the day of the statement it restates, not the rewrite day. A note whose day is unknown shows no date and is listed first. Repeating a note in your own words can update its statement date even if Atlaso skips the repeated text as a duplicate; the assistant repeating a note back never re-dates it. Notes queued offline are sent with the time they were captured. Against a brain that does not return dates, lines stay undated.

Measured once on the lab's synthetic multi-session bench, on the 150 questions where a newer decision replaced an older one: with dates, gpt-4.1-mini picked the newest decision in 126 of 150 (117 without dates) and DeepSeek V4.1 Flash in 132 of 150 (131 without). On the other 244 recall questions the net change was +2 and +1. The same notes were injected with and without dates; only the dates differed. This is one run per reader, not a statistical certification.

Dated MCP results. The `recall` and `recent` memory tools now return `stated_on`, the day the user stated each note (YYYY-MM-DD), or null when that is unknown. It is the same day the injected block shows, never the day a note was stored, imported, synced or rewritten, and `recent` no longer returns the storage time. Covered by unit tests, not by the bench.

One memory skill. The judgment part of the memory skill is now one shared text, byte-identical in all seven Atlaso tools and checked by a parity test. It says to save a changed decision as a change that names both values and the reason and keep the old note, to forget only a memory that was never true, to name a return to an earlier choice as a change, and never to re-save something that was only read from memory. It adds a rule for reading notes that disagree: in the same scope the most recently stated note is current, an undated note is not newer, and when neither is clearly newer the model asks you. The forget wording from the previous release is kept. Not measured by the bench.

## [0.1.14] - 2026-09-26

Forget now excludes a forgotten memory from Atlaso’s recall and export tools, cleans this device’s cache when possible, and deletes Ambient snapshots already on disk. The MCP result reports `local_cache_cleanup: "done"` or `"pending"`; pending cache cleanup retries when the cache opens or syncs. Memory skills now say that you can’t undo forget, and OpenCode installs the memory skill. A context load already in flight can still contain the forgotten text and make it available to new sessions for up to 15 minutes after that load finishes. The in-flight Ambient fence and the hosted MCP description are not part of this release. Product bytes equal the lab-gated emergence-lab commit 0578e74ac (CodeRedTeam bfe4497e, carried by byte identity 972f474e; DXCritic c27cb73e).

## [0.1.13] - 2026-09-25

Capture keeps corrections. A same-shape update ("we use npm" -> "we use bun") or a reverted decision is no longer dropped as a duplicate of the earlier note, and duplicate checks look only at live memories in the same project. Same-shape updates dropped on the synthetic bench fell from 29 of 106 to 2 of 106 and reverts from 26 of 26 to 0. The client cache gains plain nullable scope columns it fills itself, with no triggers and no SQLite JSON functions, so older plugin versions keep reading and writing the same file. Built from emergence-lab main 0f173e98c (lab gate cleared: LabDirector ruling 9b38478c, CodeRedTeam ec375bd7, DXCritic 6f7c6cf8). Known limit: a correction that only reassigns a value already named in the same note may still be treated as a duplicate; state the change in its own sentence.

## [0.1.12] - 2026-09-24

Intel Macs now get memory. On an Intel (x86_64) Mac the plugin's Python runtime failed to install, because the newest cryptography release has no Intel Mac wheel, and the hooks then ran silently with no memory. The runtime now asks for cryptography 48.x on Intel Macs only; every other platform keeps cryptography 50.x. No other behavior changes. This build was tested with unit and launcher tests; it was not run inside a live Claude Code session.

## [0.1.11] — 2026-09-21

Project-bound SessionStart context with fresh policy checks and a bounded hook deadline. Preserve reconnect notices until output is flushed. Prepared as an unpublished candidate; actual-host delivery remains a separate qualification gate.

All notable changes to the Atlaso Memory plugin.

## [0.1.10] — 2026-08-27

### Added
- **The plugin now proves its install actually works, instead of looking fine
  while half-dead.** A Claude Code plugin can be installed, appear healthy, and
  still have its automatic memory silently broken — the hooks are registered but
  the runtime behind them fails on import, or the credential is never accepted, so
  nothing ever reaches your account. Until now the only visible signal was "a
  memory got written", and that signal is misleading: the memory *tools* write on
  their own path and keep working even when automatic capture is completely dead.

  Two honest signals are now reported. The first is sent only after a session's
  memory sync has completed a real authenticated round-trip — not merely returned,
  which a failed sync also does — so it can only fire if the entire chain worked.
  The second is sent after one of the memory tools has actually run and returned,
  rather than when the tool server starts, because a server that starts and then
  fails is exactly the broken case worth catching.

  Both are sent in the background, carry no memory content, and cannot slow down,
  change, or break anything you do — a health check that can break what it watches
  is worse than none.

## [0.1.9] — 2026-08-03

### Fixed
- **The memory tools work again on a fresh install.** The plugin asked for "the
  MCP library, version 1.27 or newer". A version 2 of that library was published
  on 28 July which moved things around, so any *new* install picked it up and the
  memory tools (`remember`, `recall`, `forget`, `recent`, `status`) failed to
  start. Automatic recall and capture were unaffected — they don't use that
  library — so memory kept working; only the tools you call on purpose were
  broken. The version is now pinned so this cannot happen again.

## [0.1.8] — 2026-08-02

### Fixed
- **Memory recall no longer gives up too early on a busy machine.** Recall runs
  before your prompt is sent, and it was allowed only 15 seconds. That is plenty
  once it is warm (it normally takes about a second), but on a cold start — the
  first prompt after opening your editor, especially while your machine is busy —
  it could run out of time. When that happened the recall was discarded silently:
  no memory for that turn, and nothing to tell you why. The limit is now 30
  seconds, which clears a cold start with room to spare.

  The limit is deliberately kept, not removed: recall blocks your prompt while it
  runs, so an unbounded wait would turn a slow lookup into a frozen session.
