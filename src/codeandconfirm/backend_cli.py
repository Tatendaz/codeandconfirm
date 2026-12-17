"""`ccbackend`: the QA worker's narrow door to the real development backend.

One action: `ccbackend verify-email <email>` marks an account the worker created in THIS run as email-verified, so
a flow gated on a verified email (an invite, a shared tree) can be tested. Run accounts use `@example.test`, which
receives no mail. This command reads the run's own configuration snapshot, checks the account and project, and runs
the repo's `[backend.verify_email].command` with the key. The key is not in the worker's task, arguments or output;
a trusted worker runs as the same OS user, though, so this is a policy boundary, not file isolation.

The run is found through `CAC_RUN_ID`, which the coordinator puts in every worker's environment.
Exit codes: 0 verified (or already verified), 2 refused, 1 failed.
"""

from __future__ import annotations

import argparse
import json
import os
import sys

from . import firebase_real
from .util import append_jsonl, read_json


def build_parser() -> argparse.ArgumentParser:
    ap = argparse.ArgumentParser(prog="ccbackend", description="Backend actions a QA worker may take on the real development project.")
    sub = ap.add_subparsers(dest="cmd", required=True)
    v = sub.add_parser("verify-email", help="mark one account of this run as email-verified (cac-<run-id>-…@example.test)")
    v.add_argument("email")
    v.add_argument("--json", action="store_true")
    return ap


def verify_email_for_run(run_id: str, email: str) -> dict:
    from .coordinator import config_for_run
    from .runstore import Run

    try:
        run_ = Run(run_id)
    except FileNotFoundError as e:
        return {"ok": False, "refused": True, "email": email, "error": str(e)}
    backend = (read_json(run_.dir / "ctx.json", {}) or {}).get("backend") or {}
    if backend.get("kind") != "firebase-real":
        res = {"ok": False, "refused": True, "email": email,
               "error": f"this run's backend is {backend.get('kind') or 'not started'!r}, not firebase-real"}
    else:
        cfg = config_for_run(run_)
        project_id = (backend.get("detail") or {}).get("project_id") or ""
        res = firebase_real.verify_email(dict(cfg.get("backend") or {}), checkout=run_.checkout_dir, run_id=run_.id, project_id=project_id,
                                         email=email, log_file=run_.artifacts_dir / "verify-email.log", record_to=run_.commands_log)
    append_jsonl(run_.artifacts_dir / "verify-email.jsonl", res)
    return res


def main(argv: list[str] | None = None) -> int:
    ns = build_parser().parse_args(argv)
    run_id = os.environ.get("CAC_RUN_ID", "")
    if not run_id:
        print("ccbackend: CAC_RUN_ID is not set; run this inside a CodeAndConfirm worker", file=sys.stderr)
        return 2
    res = verify_email_for_run(run_id, ns.email)
    if ns.json:
        print(json.dumps(res))
    elif res["ok"]:
        print(f"verified: {res['email']} on {res['project_id']}" + (" (it was verified already)" if res.get("changed") is False else "")
              + ". Sign out and back in so the app gets a token that carries it.")
    else:
        print(f"ccbackend: verify-email FAILED: {res['error']}", file=sys.stderr)
    if res["ok"]:
        return 0
    return 2 if res.get("refused") else 1


if __name__ == "__main__":
    sys.exit(main())
