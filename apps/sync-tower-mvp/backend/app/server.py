"""Loopback-only ThreadingHTTPServer for Sync-Tower MVP (zero external web framework deps)."""

from __future__ import annotations

import argparse
import json
import mimetypes
import sys
import threading
import time
from http import HTTPStatus
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from typing import Any
from urllib.parse import parse_qs, unquote, urlparse

from .artifact_service import ArtifactAccessError, ArtifactService
from .config import MvpSettings, get_anchored_sha
from .inbox_service import InboxService, OracleBridgeError, StagingMoveError
from .night_crew_service import NightCrewService
from .outbox_service import OutboxService
from .resources_hub_service import ResourcesHubService
from .roadmap_service import RoadmapService
from .seed_overlay import read_seed_overlay
from .session_service import SessionService
from .snapshot_service import SnapshotService
from .transition_service import TransitionService
from .workspace_service import WorkspaceService

_VERSION_FILE = Path(__file__).resolve().parents[2] / "VERSION"
APP_VERSION = _VERSION_FILE.read_text(encoding="utf-8").strip() if _VERSION_FILE.is_file() else "0.2.0-mvp"
ALLOWED_CORS_ORIGINS = {
    "http://127.0.0.1:8787",
    "http://localhost:8787",
    "http://127.0.0.1:8788",
    "http://localhost:8788",
    "http://127.0.0.1:5174",
    "http://localhost:5174",
}


class SyncTowerMvpServer(ThreadingHTTPServer):
    allow_reuse_address = True

    def __init__(self, settings: MvpSettings) -> None:
        self.workspace_svc = WorkspaceService(settings)
        self._items_compile_lock = threading.Lock()
        self._compiled_items_sig: dict[Path, tuple[tuple[str, int, int], ...]] = {}
        self._failed_items_sig: dict[Path, tuple[tuple[tuple[str, int, int], ...], float]] = {}
        super().__init__((settings.host, settings.port), SyncTowerMvpHandler)

    def maybe_compile_for_items(
        self,
        cfg: MvpSettings,
        current_sig: tuple[tuple[str, int, int], ...],
        *,
        retry_backoff_sec: float = 15.0,
    ) -> bool:
        """Single-flight snapshot recompile when continuity/items/*.yaml changes for a workspace."""
        root = cfg.move_root.resolve()
        if not self._items_compile_lock.acquire(blocking=False):
            return False
        try:
            prev = self._compiled_items_sig.get(root)
            if prev is None:
                # First observation for this workspace: record baseline without compiling.
                self._compiled_items_sig[root] = current_sig
                return False
            if prev == current_sig:
                return False
            failed = self._failed_items_sig.get(root)
            now = time.monotonic()
            if failed is not None and failed[0] == current_sig and (now - failed[1]) < retry_backoff_sec:
                return False
            try:
                SnapshotService(cfg).compile_snapshot()
            except (OSError, RuntimeError):
                self._failed_items_sig[root] = (current_sig, now)
                return False
            self._compiled_items_sig[root] = current_sig
            self._failed_items_sig.pop(root, None)
            return True
        finally:
            self._items_compile_lock.release()


class SyncTowerMvpHandler(BaseHTTPRequestHandler):
    server: SyncTowerMvpServer

    def log_message(self, format: str, *args: Any) -> None:  # noqa: A002
        # Quiet concise logging
        pass

    def _set_cors(self) -> None:
        origin = self.headers.get("Origin", "")
        if origin in ALLOWED_CORS_ORIGINS:
            self.send_header("Access-Control-Allow-Origin", origin)
            self.send_header("Vary", "Origin")
            self.send_header("Access-Control-Allow-Methods", "GET, POST, OPTIONS")
            self.send_header("Access-Control-Allow-Headers", "Content-Type")

    def _send_json(self, payload: Any, status: int = HTTPStatus.OK) -> None:
        body = json.dumps(payload, ensure_ascii=False).encode("utf-8")
        self.send_response(status)
        self._set_cors()
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.send_header("Cache-Control", "no-store")
        self.end_headers()
        self.wfile.write(body)

    def _read_json_body(self) -> dict[str, Any]:
        length = int(self.headers.get("Content-Length") or "0")
        if length <= 0:
            return {}
        if length > 256 * 1024:
            raise ValueError("Request body too large.")
        raw = self.rfile.read(length).decode("utf-8")
        data = json.loads(raw)
        if not isinstance(data, dict):
            raise ValueError("JSON body must be an object.")
        return data

    def do_OPTIONS(self) -> None:  # noqa: N802
        self.send_response(HTTPStatus.NO_CONTENT)
        self._set_cors()
        self.end_headers()

    def do_GET(self) -> None:  # noqa: N802
        parsed = urlparse(self.path)
        path = parsed.path
        qs = parse_qs(parsed.query)
        cfg = self.server.workspace_svc.active_settings

        try:
            if path == "/api/health":
                ws_list = self.server.workspace_svc.discover_workspaces()
                self._send_json(
                    {
                        "status": "ok",
                        "app": "sync-tower-mvp",
                        "version": APP_VERSION,
                        "port": cfg.port,
                        "move_root": str(cfg.move_root),
                        "engine_root": str(cfg.engine_root),
                        "active_workspace_id": self.server.workspace_svc.active_workspace_id(ws_list),
                        "anchored_sha": get_anchored_sha(cfg.move_root),
                    }
                )
                return

            if path == "/api/workspaces":
                ws_list = self.server.workspace_svc.discover_workspaces()
                self._send_json(
                    {
                        "active_workspace_id": self.server.workspace_svc.active_workspace_id(ws_list),
                        "workspaces": ws_list,
                    }
                )
                return

            if path == "/api/overview":
                ws_list = self.server.workspace_svc.discover_workspaces()
                active_id = self.server.workspace_svc.active_workspace_id(ws_list)
                overview = SnapshotService(cfg).get_overview(active_id)
                self._send_json(overview)
                return

            if path == "/api/roadmap":
                self._send_json(RoadmapService(cfg).get_roadmap())
                return

            if path == "/api/sessions":
                limit = max(1, min(int(qs.get("limit", ["100"])[0]), 250))
                self._send_json(SessionService(cfg).list_sessions(limit=limit))
                return

            if path == "/api/sessions/live":
                limit = max(1, min(int(qs.get("limit", ["40"])[0]), 200))
                self._send_json(SessionService(cfg).list_live_sessions(limit_events=limit))
                return

            if path == "/api/quarantine":
                limit = max(1, min(int(qs.get("limit", ["40"])[0]), 200))
                seals = ArtifactService(cfg).list_quarantine_seals(limit=limit)
                self._send_json({"seals": seals})
                return

            if path == "/api/seed-overlay":
                self._send_json(read_seed_overlay())
                return

            if path.startswith("/api/items/") and path.endswith("/boot"):
                item_id = unquote(path[len("/api/items/") : -len("/boot")]).strip("/")
                if not item_id:
                    raise ValueError("item_id is required.")
                scripts_dir = cfg.engine_root / "scripts"
                if not (scripts_dir / "mc_boot.py").is_file():
                    scripts_dir = cfg.move_root / "scripts"
                if not (scripts_dir / "mc_boot.py").is_file():
                    scripts_dir = Path(__file__).resolve().parents[4] / "scripts"
                if str(scripts_dir) not in sys.path:
                    sys.path.insert(0, str(scripts_dir))
                import mc_boot  # type: ignore[import-not-found]

                packet = mc_boot.build_item_boot_packet(cfg.move_root, item_id)
                markdown = mc_boot.render_boot_markdown(packet)
                self._send_json({"packet": packet, "markdown": markdown})
                return

            if path == "/api/outbox":
                limit = max(1, min(int(qs.get("limit", ["50"])[0]), 200))
                self._send_json(OutboxService(cfg).get_outbox_state(limit=limit))
                return

            if path == "/api/ai-bus/inbox":
                limit = max(1, min(int(qs.get("limit", ["20"])[0]), 100))
                self._send_json(OutboxService(cfg).get_ai_bus_inbox_state(limit_receipts=limit))
                return

            if path == "/api/inbox":
                limit_receipts = max(1, min(int(qs.get("limit_receipts", ["20"])[0]), 100))
                limit_staging = max(1, min(int(qs.get("limit_staging", ["50"])[0]), 200))
                force_refresh = qs.get("force", ["0"])[0].lower() in {"1", "true", "yes"}
                self._send_json(
                    InboxService(cfg).get_inbox_state(
                        limit_receipts=limit_receipts,
                        limit_staging=limit_staging,
                        force_refresh=force_refresh,
                    )
                )
                return

            if path == "/api/inbox/staging/active":
                limit = max(1, min(int(qs.get("limit", ["50"])[0]), 200))
                self._send_json(InboxService(cfg).list_staging_active(limit=limit))
                return

            if path == "/api/resources-hub":
                ws_list = self.server.workspace_svc.discover_workspaces()
                active_id = self.server.workspace_svc.active_workspace_id(ws_list)
                active_ws = next((w for w in ws_list if w.get("workspace_id") == active_id), None)
                privacy_tier = str((active_ws or {}).get("privacy_tier") or "tier-0-public")
                include_probes = qs.get("include_probes", ["0"])[0].lower() in {"1", "true", "yes"}
                self._send_json(
                    ResourcesHubService(cfg).get_resources_hub(
                        workspace_id=active_id,
                        privacy_tier=privacy_tier,
                        include_probes=include_probes,
                    )
                )
                return

            if path == "/api/resources-hub/probes":
                self._send_json(
                    {
                        "checked_at": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
                        "bridges": ResourcesHubService(cfg).get_bridge_probes(include_network=True),
                    }
                )
                return

            if path == "/api/night-crew":
                self._send_json(NightCrewService(cfg).get_state())
                return

            if path.startswith("/api/night-crew/history/"):
                run_id = unquote(path[len("/api/night-crew/history/") :]).strip("/")
                if not run_id:
                    raise ValueError("run_id is required.")
                self._send_json(NightCrewService(cfg).get_history_run(run_id))
                return

            if path == "/api/events":
                item_id = qs.get("item_id", [None])[0]
                limit = max(1, min(int(qs.get("limit", ["80"])[0]), 300))
                events = ArtifactService(cfg).list_events(item_id=item_id, limit=limit)
                self._send_json({"events": events})
                return

            if path == "/api/artifacts/list":
                root_filter = qs.get("root", [None])[0]
                limit = max(1, min(int(qs.get("limit", ["200"])[0]), 400))
                artifacts, total_available = ArtifactService(cfg).list_artifacts_with_total(
                    root_filter=root_filter, limit=limit
                )
                self._send_json({"artifacts": artifacts, "total_available": total_available})
                return

            if path == "/api/artifacts/read":
                rel_path = qs.get("path", [""])[0]
                doc = ArtifactService(cfg).read_artifact(rel_path)
                self._send_json(doc)
                return

            if path == "/api/stream":
                self._handle_sse()
                return

            if path.startswith("/api/"):
                self._send_json({"error": f"Unknown API endpoint: {path}"}, HTTPStatus.NOT_FOUND)
                return

            self._serve_static(path, cfg.frontend_dist)
        except ArtifactAccessError as exc:
            self._send_json({"error": str(exc)}, HTTPStatus.FORBIDDEN)
        except FileNotFoundError as exc:
            self._send_json({"error": str(exc)}, HTTPStatus.NOT_FOUND)
        except ValueError as exc:
            self._send_json({"error": str(exc)}, HTTPStatus.BAD_REQUEST)
        except Exception as exc:
            self._send_json({"error": str(exc)}, HTTPStatus.INTERNAL_SERVER_ERROR)

    def do_POST(self) -> None:  # noqa: N802
        parsed = urlparse(self.path)
        path = parsed.path
        cfg = self.server.workspace_svc.active_settings

        try:
            body = self._read_json_body()

            if path == "/api/workspaces/select":
                ws_id = str(body.get("workspace_id") or "").strip()
                if not ws_id:
                    raise ValueError("workspace_id is required.")
                selected = self.server.workspace_svc.select_workspace(ws_id)
                new_cfg = self.server.workspace_svc.active_settings
                overview = SnapshotService(new_cfg).get_overview(selected["workspace_id"])
                self._send_json({"workspace": selected, "overview": overview})
                return

            if path == "/api/snapshot/refresh":
                snap_svc = SnapshotService(cfg)
                snap_svc.compile_snapshot()
                active_id = self.server.workspace_svc.active_workspace_id()
                self._send_json(snap_svc.get_overview(active_id))
                return

            if path == "/api/night-crew/config":
                self._send_json(NightCrewService(cfg).update_config(body))
                return

            if path == "/api/night-crew/run":
                self._send_json(NightCrewService(cfg).run_now(body))
                return

            if path == "/api/night-crew/auto-schedule/preview":
                self._send_json(NightCrewService(cfg).preview_auto_schedule(body))
                return

            if path == "/api/night-crew/auto-schedule/apply":
                self._send_json(NightCrewService(cfg).apply_auto_schedule(body))
                return

            if path == "/api/outbox/dispatch":
                msg = OutboxService(cfg).dispatch(body)
                state = OutboxService(cfg).get_outbox_state(limit=50)
                self._send_json({"message": msg, **state}, HTTPStatus.CREATED)
                return

            if path.startswith("/api/outbox/") and path.endswith("/status"):
                msg_id = unquote(path[len("/api/outbox/") : -len("/status")]).strip("/")
                if not msg_id:
                    raise ValueError("message_id is required.")
                msg = OutboxService(cfg).update_status(msg_id, body)
                state = OutboxService(cfg).get_outbox_state(limit=50)
                self._send_json({"message": msg, **state})
                return

            if path.startswith("/api/items/") and path.endswith("/transition"):
                item_id = unquote(path[len("/api/items/") : -len("/transition")]).strip("/")
                if not item_id:
                    raise ValueError("item_id is required.")
                result = TransitionService(cfg).transition_item(item_id, body)
                snap_svc = SnapshotService(cfg)
                snap_svc.compile_snapshot()
                active_id = self.server.workspace_svc.active_workspace_id()
                self._send_json({"transition": result, "overview": snap_svc.get_overview(active_id)})
                return

            if path == "/api/inbox/staging/move":
                result = InboxService(cfg).move_staging_item(
                    str(body.get("path") or ""),
                    str(body.get("destination") or ""),
                    on_conflict=str(body.get("on_conflict") or "error"),
                )
                self._send_json(result)
                return

            if path == "/api/inbox/staging/promote":
                result = InboxService(cfg).promote_staging_item(
                    str(body.get("path") or ""),
                    str(body.get("item_id") or ""),
                    str(body.get("title") or ""),
                    track=str(body.get("track") or "sprint"),
                    summary=str(body.get("summary") or "") or None,
                    next_action=str(body.get("next_action") or "") or None,
                )
                try:
                    SnapshotService(cfg).compile_snapshot()
                except Exception as exc:
                    import logging

                    logging.getLogger(__name__).warning("Snapshot recompile failed after promote: %s", exc)
                    result["snapshot_warning"] = str(exc)
                self._send_json(result)
                return

            if path.startswith("/api/inbox/pickup/") and path.endswith("/transition"):
                pickup_id = unquote(path[len("/api/inbox/pickup/") : -len("/transition")]).strip("/")
                if not pickup_id:
                    raise ValueError("pickup_id is required.")
                self._send_json(InboxService(cfg).transition_pickup_item(pickup_id, body))
                return

            self._send_json({"error": f"Unknown POST endpoint: {path}"}, HTTPStatus.NOT_FOUND)
        except OracleBridgeError as exc:
            self._send_json({"error": str(exc)}, exc.status_code)
        except StagingMoveError as exc:
            self._send_json({"error": str(exc)}, exc.status_code)
        except KeyError as exc:
            self._send_json({"error": str(exc)}, HTTPStatus.NOT_FOUND)
        except ValueError as exc:
            self._send_json({"error": str(exc)}, HTTPStatus.BAD_REQUEST)
        except Exception as exc:
            self._send_json({"error": str(exc)}, HTTPStatus.INTERNAL_SERVER_ERROR)

    @staticmethod
    def _items_signature(move_root: Path) -> tuple[tuple[str, int, int], ...] | None:
        items_dir = move_root / "continuity" / "items"
        if not items_dir.is_dir():
            return ()
        entries: list[tuple[str, int, int]] = []
        try:
            for p in sorted(items_dir.glob("*.yaml")):
                st = p.stat()
                entries.append((p.name, st.st_mtime_ns, st.st_size))
        except OSError:
            return None
        return tuple(entries)

    def _handle_sse(self) -> None:
        self.send_response(HTTPStatus.OK)
        self._set_cors()
        self.send_header("Content-Type", "text/event-stream; charset=utf-8")
        self.send_header("Cache-Control", "no-cache")
        self.send_header("Connection", "keep-alive")
        self.end_headers()

        last_hash = ""
        last_live_sig: str | None = None
        try:
            for _ in range(120):
                cfg = self.server.workspace_svc.active_settings
                emitted = False
                snap_svc = SnapshotService(cfg)

                current_items_sig = self._items_signature(cfg.move_root)
                if current_items_sig is not None:
                    self.server.maybe_compile_for_items(cfg, current_items_sig)

                snap_path = snap_svc.snapshot_path
                if snap_path.exists():
                    try:
                        parsed_snap = json.loads(snap_path.read_text(encoding="utf-8"))
                        current_hash = str(parsed_snap.get("projection_hash", ""))
                    except (OSError, json.JSONDecodeError, ValueError, TypeError, AttributeError):
                        # Skip transient Windows read/parse error instead of coercing to ""
                        current_hash = None
                    if current_hash is not None and current_hash != last_hash:
                        last_hash = current_hash
                        payload = json.dumps({"event": "snapshot_changed", "projection_hash": current_hash})
                        self.wfile.write(f"data: {payload}\n\n".encode("utf-8"))
                        emitted = True

                try:
                    session_svc = SessionService(cfg)
                    current_live_sig = session_svc.live_state_signature()
                except OSError:
                    current_live_sig = None
                if current_live_sig is not None:
                    if last_live_sig is None:
                        last_live_sig = current_live_sig
                    elif current_live_sig != last_live_sig:
                        try:
                            live_data = session_svc.list_live_sessions(limit_events=1)
                        except OSError:
                            # Skip transient Windows read error without closing the SSE stream
                            live_data = None
                        if live_data is not None:
                            last_live_sig = current_live_sig
                            live_payload = json.dumps(
                                {
                                    "event": "live_sessions_changed",
                                    "active_count": live_data["active_count"],
                                    "stale_count": live_data["stale_count"],
                                }
                            )
                            self.wfile.write(f"data: {live_payload}\n\n".encode("utf-8"))
                            emitted = True

                if not emitted:
                    self.wfile.write(b": heartbeat\n\n")
                self.wfile.flush()
                time.sleep(3)
        except (BrokenPipeError, ConnectionResetError, OSError):
            return

    def _serve_static(self, req_path: str, dist_dir: Path) -> None:
        if not dist_dir.exists():
            self._send_json(
                {"error": "Frontend build not found. Run: npm --prefix apps/sync-tower-mvp/frontend run build"},
                HTTPStatus.SERVICE_UNAVAILABLE,
            )
            return

        rel = req_path.lstrip("/")
        if not rel or rel.endswith("/"):
            target = dist_dir / "index.html"
        else:
            candidate = (dist_dir / rel).resolve()
            try:
                candidate.relative_to(dist_dir.resolve())
            except ValueError:
                self._send_json({"error": "Forbidden static path."}, HTTPStatus.FORBIDDEN)
                return
            target = candidate if candidate.exists() and candidate.is_file() else (dist_dir / "index.html")

        if not target.exists():
            self._send_json({"error": "index.html missing in frontend/dist."}, HTTPStatus.NOT_FOUND)
            return

        content_type, _ = mimetypes.guess_type(str(target))
        data = target.read_bytes()
        self.send_response(HTTPStatus.OK)
        self.send_header("Content-Type", content_type or "application/octet-stream")
        self.send_header("Content-Length", str(len(data)))
        if target.name == "index.html" or (content_type or "").startswith("text/html"):
            self.send_header("Cache-Control", "no-cache, no-store, must-revalidate")
        elif target.parent.name == "assets":
            self.send_header("Cache-Control", "public, max-age=31536000, immutable")
        self.end_headers()
        self.wfile.write(data)


def main() -> None:
    parser = argparse.ArgumentParser(description="Run Sync-Tower MVP loopback server.")
    parser.add_argument("--move-root", type=Path, default=None, help="Path to active MOVE workspace root")
    parser.add_argument("--engine-root", type=Path, default=None, help="Path to MOVE engine root")
    parser.add_argument("--port", type=int, default=None, help="Loopback port (default 8788)")
    args = parser.parse_args()

    settings = MvpSettings.from_env(move_root=args.move_root, engine_root=args.engine_root, port=args.port)
    srv = SyncTowerMvpServer(settings)
    print(f"Sync-Tower MVP listening on http://{settings.host}:{settings.port} (move_root={settings.move_root})", flush=True)
    try:
        srv.serve_forever()
    except KeyboardInterrupt:
        pass
    finally:
        srv.server_close()


if __name__ == "__main__":
    main()
