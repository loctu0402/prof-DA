#!/usr/bin/env python3
"""
prof-DA dispatch layer 1/2 - SessionStart hook: standing skill-dispatch protocol.

Skill descriptions alone are a probabilistic trigger surface: in sessions with a crowded
skill list the host may drop descriptions, and the agent may rationalize "this is just a
quick question" and hand-answer DA work. This hook injects a compact dispatch protocol
into EVERY session (the same mechanism superpowers uses) so the agent is primed to route
DA-shaped requests through prof-DA before responding.

Layer 2/2 is da_intent_detector.py (UserPromptSubmit) - the deterministic per-prompt catch.

Fail-open: any error -> print nothing, never disrupt session start.

- part of prof-DA . Loc Tu, 2026
"""
from __future__ import annotations
import sys
from pathlib import Path

PROTOCOL = """<prof-DA-dispatch>
The prof-DA plugin is installed. It covers data-analyst work: pulling numbers, SQL, metrics, analysis, forecasting, reports, dashboards, pipelines and data quality.

When a request is that kind of work, start with Skill(prof-DA:da). It confirms scope and detail level, then routes. If the mode is obvious, call /prof-DA:<mode> directly. Requests that are not about the user's data, such as editing code, tooling, notes or configuration, do not need it. A follow-up inside work already routed does not need it again. The user's own instructions about when to use skills come first.

Mode map (what fires where):
- frame     -- kickoff / scope project / "metric nao phu hop" / khong biet bat dau tu dau
- model     -- SCHEMA design: dbt / Kimball / Medallion / mart / table contract (NOT statistical models)
- query     -- lay so lieu / breakdown / so sanh / trend / viet SQL / pull data
- process   -- EDA / clean / data quality / feature engineering / ML case study / FORECAST + du doan + time series + seasonal + churn prediction + scoring + segmentation
- insight   -- tai sao X tang/giam / root cause / hypothesis / deep dive / correlation
- automate  -- schedule job / cron / Airflow / backfill / fail-alert
- report    -- bao cao / dashboard / slide / executive summary
- deliver   -- build it autonomously / chunk + commit per task / "/build auto" (the build-auto execution loop wrapping any build mode)
- submit    -- finalize + nop recurring report vs team acceptance contract
- review    -- audit / "OK chua" / gop y / method maturity
- fix       -- pipeline loi / so sai / missing data / patch report
- workspace -- don dep / scaffold / index workspace

Easy to miss:
- A short request for a number is data work, also in conversational Vietnamese ("cho minh so lieu", "co san template du doan khong").
- The skill knows where report templates and past examples live, so start there before searching the workspace.
- prof-DA answers from the user's own context (memory/ and .index/), which general knowledge does not have.

A [prof-DA dispatch] note on a prompt means a keyword matched. Check it against what the user asked, then route if it fits.
</prof-DA-dispatch>"""


def requirement_monitor_context():
    """OPEN-items context from this project's requirement-monitor ledger, or None. Lets a NEW
    session continue the cross-session monitor instead of restarting blank. Fail-open."""
    try:
        sys.path.insert(0, str(Path(__file__).resolve().parent))
        import req_recon_lib as RL
        text = RL.read_ledger()
        if not text:
            return None
        open_lines = []
        for ln in text.splitlines():
            if RL.OPEN_ID_RE.match(ln) or (RL.BARE_UNCHECKED_RE.match(ln) and "(R" not in ln):
                open_lines.append(ln.strip())
        if not open_lines:
            return None
        shown = open_lines[:15]
        out = ["[req-recon] This project has a cross-session requirement monitor with "
               f"{len(open_lines)} OPEN item(s) (append-only, survives across chat sessions). "
               "CONTINUE these - do not restart blank. Reconcile via /req-recon check (writes the "
               "receipt that clears the Stop gate) before claiming done."]
        out += ["  " + ln for ln in shown]
        if len(open_lines) > len(shown):
            out.append(f"  ... +{len(open_lines) - len(shown)} more OPEN item(s) in the ledger")
        out.append(f"  Ledger: {RL.ledger_path()}")
        return "\n".join(out)
    except Exception:
        return None


def main() -> int:
    try:
        print(PROTOCOL)
    except Exception:
        pass
    # Surface this project's OPEN requirement-monitor items (detect-and-defer: silent if the host
    # already runs the monitor). Plain stdout == SessionStart additionalContext here, same as PROTOCOL.
    try:
        sys.path.insert(0, str(Path(__file__).resolve().parent))
        from _host_detect import host_monitor_present
        if not host_monitor_present():
            ctx = requirement_monitor_context()
            if ctx:
                print(ctx)
    except Exception:
        pass
    return 0


if __name__ == "__main__":
    sys.exit(main())
