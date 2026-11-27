"""SessionStart notice: while this device is LOCAL-ONLY, tell the user why and the fix.

Prints a Claude Code SessionStart hook result with a ``systemMessage`` (a banner
the USER sees in the terminal — NOT injected into the model's context) when the
device is running local-only. The wording and cadence live in
atlaso_client.notice_policy: the banner names the reason (sign-in expired, signed
out, needs reconnecting, tool removed) and the one fix, and re-shows at most once
a day (weekly for states the user chose) until the device is linked again
(ATLASO_OFFLINE_NOTICE_REPEAT=off: once per local-only episode, as before). It
also carries the one-time "Atlaso added N notes" notice after held notes were
uploaded. A cloud-linked device with nothing to report prints nothing. Fast +
file-only (no network). Never breaks the session — any error → silent exit 0.
"""
from __future__ import annotations

import json
import sys

from . import _shim



def _grace_message(grace: dict) -> str:
    """Compatibility with old subscription state; grace never requires payment."""
    return (
        "Atlaso is free on every tool and device. There is no device or tool limit, "
        "and no subscription is needed to keep sharing memory."
    )


_TOOL_LABEL = "Claude Code"


def build_message(mode: dict) -> str | None:
    """The user-facing banner: a downgrade-grace warning (shown while still
    linked), else a local-only notice naming the reason and the one fix
    (atlaso_client.notice_policy), else nothing."""
    grace = mode.get("grace")
    if grace and grace.get("in_grace"):
        return _grace_message(grace)
    got = _offline(mode)
    return got[0] if got else None


def _offline(mode: dict) -> tuple[str, int] | None:
    """(message, repeat period) for a local-only verdict; not_connected stays quiet (the
    autoconnect flow handles first-time linking)."""
    from atlaso_client import notice_policy

    return notice_policy.offline_banner(mode, _TOOL_LABEL, getattr(_shim, "TOOL", None))


def _marker_path():
    from atlaso_client import config

    return config.atlaso_dir() / "notice_seen"


def _already_shown(since) -> bool:
    """Key-only check (grace / degraded banners): shown for this episode already?"""
    from atlaso_client import notice_policy

    return notice_policy.read_marker(_marker_path())[0] == str(since)


def _mark_shown(since) -> None:
    from atlaso_client import notice_policy

    notice_policy.write_marker(_marker_path(), str(since))


def _dedupe_key(mode: dict) -> str:
    """What makes this banner 'the same' for de-dupe. For grace we key on the day
    count so the COUNTDOWN re-shows as it ticks down (5→4→…), but not twice on the
    same day. For local-only we key on the episode (reason, cause, `since`); while it
    lasts, notice_policy's repeat period re-shows it (daily, or weekly for states the
    user chose)."""
    grace = mode.get("grace")
    if grace and grace.get("in_grace"):
        return f"grace:{grace.get('days_left')}"
    from atlaso_client import notice_policy

    return notice_policy.offline_key(mode)


def _degraded_banner(mode: dict) -> tuple[str, str] | None:
    """(message, dedupe_key) when the device is LINKED but server recall keeps
    failing — the fail-open path that otherwise degrades recall to the local
    keyword floor with nobody told. Keyed on the episode nonce
    (_fallback.episode_key — first_ts alone collided on same-second reform, cc61a3cf) so it shows
    once per episode, and clears itself on the next successful server recall."""
    if mode.get("mode") != "linked":
        return None
    try:
        from atlaso_client import _fallback
        ep = _fallback.episode()
    except Exception:
        return None
    if not ep:
        return None
    return (
        "Atlaso · cloud recall isn't responding: memory is running from this "
        "device's local cache (results may be shallower). Capture and sync are "
        "unaffected; this clears on its own once the service responds.",
        _fallback.episode_key(ep),   # nonce-keyed: same-second clear-and-reform is a NEW episode (cc61a3cf)
    )


class NoticeOutput(dict):
    """Serializable hook output with un-serialized pending acknowledgements."""

    def __init__(self, output=None, *, key: str | None = None):
        super().__init__(output or {})
        self.notice_key = key
        self.extra_acks: list = []

    def take_acks(self, other) -> None:
        """Carry another output's pending acknowledgements (start.py merges outputs)."""
        self.notice_key = getattr(other, "notice_key", None)
        self.extra_acks = list(getattr(other, "extra_acks", []) or [])

    def acknowledge(self) -> None:
        # Call only after the complete hook JSON has been written and flushed.
        # A timeout, broken pipe or aborted construction leaves the notice due.
        if self.notice_key is not None:
            _mark_shown(self.notice_key)
        for ack in self.extra_acks:
            try:
                ack()
            except Exception:
                pass


def run(client) -> NoticeOutput | None:
    """Prepare the banner(s) without consuming any marker: the grace banner, else the
    local-only banner (atlaso_client.notice_policy: reason, one fix, daily / weekly
    cadence, one device-wide sign-in timer), else (linked) the degraded-recall banner;
    plus the held-notes lines. Each is consumed by acknowledge() after the hook output
    was written."""
    from atlaso_client import notice_policy

    mode = client.cloud_mode()
    parts: list[str] = []
    key = None
    grace = mode.get("grace")
    if grace and grace.get("in_grace"):
        k = _dedupe_key(mode)
        if not _already_shown(k):
            parts.append(_grace_message(grace))
            key = k
    elif mode.get("mode") != "local_only":
        degraded = _degraded_banner(mode)
        if degraded and not _already_shown(degraded[1]):
            parts.append(degraded[0])
            key = degraded[1]
    acks = []
    for msg, ack in notice_policy.standard_notices(client, mode, _TOOL_LABEL, _marker_path()):
        parts.append(msg)
        acks.append(ack)
    if not parts:
        return None
    out = NoticeOutput({"systemMessage": "\n".join(parts)}, key=key)
    out.extra_acks.extend(acks)
    return out


def main() -> int:
    try:
        client = _shim.make_client()
    except Exception:
        return 0
    out = None
    try:
        out = run(client)
    except Exception as e:
        _shim.log("notice", f"error {e!r}")
    finally:
        try:
            client.close()
        except Exception:
            pass
    if out:
        try:
            print(json.dumps(out), flush=True)
        except OSError:
            return 0
        out.acknowledge()
    return 0


if __name__ == "__main__":
    sys.exit(main())
