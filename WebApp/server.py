import asyncio
import html
import json
import logging
import os
import shutil
import tempfile
from datetime import date, timedelta
from pathlib import Path
from typing import Any, Awaitable, Callable

from aiohttp import web
from top_academy_api.exceptions import TopAcademyAuthError, TopAcademyError

from Controllers.helpers import to_serializable
from Controllers.sections_controller import SectionsController
from Services import (
    CountService,
    HomeworkService,
    MetricsService,
    NotAuthorizedError,
    ProfileService,
    PublicFilesService,
    RatingService,
    ScheduleMonitorService,
    ScheduleService,
    SessionService,
)

from .auth import verify_telegram_init_data

_STATIC_DIR = Path(__file__).resolve().parent / "static"
_ASSETS_DIR = Path(__file__).resolve().parent / "assets"
logger = logging.getLogger(__name__)


def _json_ok(data: Any = None, status: int = 200) -> web.Response:
    text = json.dumps({"ok": True, "data": to_serializable(data)}, ensure_ascii=False, default=str)
    return web.Response(text=text, status=status, content_type="application/json")


def _json_err(error: str, status: int = 400, *, code: str | None = None) -> web.Response:
    body: dict[str, Any] = {"ok": False, "error": error}
    if code:
        body["code"] = code
    return web.json_response(body, status=status)


async def _safe_optional(coro: Awaitable[Any]) -> Any:
    try:
        return await coro
    except Exception:
        return None


class MiniAppServer:


    def __init__(
        self,
        *,
        bot_token: str,
        sessions: SessionService,
        profiles: ProfileService,
        schedule: ScheduleService,
        homeworks: HomeworkService,
        metrics: MetricsService,
        rating: RatingService,
        counts: CountService,
        monitor: ScheduleMonitorService,
        sections: SectionsController,
        public_files: PublicFilesService | None = None,
        dev_user_id: int | None = None,
        channel_url: str = "",
    ) -> None:
        self._bot_token = bot_token
        self._sessions = sessions
        self._profiles = profiles
        self._schedule = schedule
        self._homeworks = homeworks
        self._metrics = metrics
        self._rating = rating
        self._counts = counts
        self._monitor = monitor
        self._sections = sections
        self._public_files = public_files
        self._dev_user_id = dev_user_id
        self._channel_url = channel_url

    def _get_user_id(self, request: web.Request) -> int | None:
        init_data = request.headers.get("X-Telegram-Init-Data", "").strip()
        if init_data:
            return verify_telegram_init_data(init_data, self._bot_token)
        if self._dev_user_id is not None:
            return self._dev_user_id
        return None

    async def _run_authed(
        self,
        request: web.Request,
        handler: Callable[[int], Awaitable[Any]],
    ) -> web.Response:
        user_id = self._get_user_id(request)
        if user_id is None:
            return _json_err("Откройте Mini App через Telegram", status=401, code="BAD_INIT_DATA")

        try:
            result = await handler(user_id)
            return _json_ok(result)
        except NotAuthorizedError:
            return _json_err("Требуется вход в Журнал", status=401, code="NOT_AUTHORIZED")
        except TopAcademyAuthError:
            return _json_err("Сессия Журнала истекла. Войдите снова.", status=401, code="NOT_AUTHORIZED")
        except TopAcademyError as exc:
            return _json_err(f"Ошибка API Журнала: {exc}", status=400)
        except (KeyError, ValueError, TypeError) as exc:
            return _json_err(f"Некорректные параметры: {exc}", status=400)
        except Exception as exc:
            logger.exception("Unhandled error in Mini App API")
            return _json_err(f"Внутренняя ошибка сервера: {exc}", status=500)

    async def _read_json(self, request: web.Request) -> dict[str, Any]:
        try:
            payload = await request.json()
        except json.JSONDecodeError as exc:
            raise ValueError("Ожидался корректный JSON") from exc
        if not isinstance(payload, dict):
            raise ValueError("Тело запроса должно быть JSON-объектом")
        return payload



    async def index(self, _request: web.Request) -> web.Response:
        content = (_STATIC_DIR / "index.html").read_text(encoding="utf-8")
        content = content.replace("{{CHANNEL_URL}}", html.escape(self._channel_url, quote=True))
        return web.Response(text=content, content_type="text/html", charset="utf-8")

    async def health(self, _request: web.Request) -> web.Response:
        return web.json_response({"ok": True, "status": "up"})

    async def auth_status(self, request: web.Request) -> web.Response:
        user_id = self._get_user_id(request)
        if user_id is None:
            return _json_err("Откройте Mini App через Telegram", status=401, code="BAD_INIT_DATA")

        authorized = self._sessions.is_authorized(user_id)
        user_info = None
        if authorized:
            user_info = await _safe_optional(self._profiles.get_user_info(user_id))

        return _json_ok(
            {
                "user_id": user_id,
                "authorized": authorized,
                "notifications": self._monitor.is_enabled(user_id),
                "user": user_info,
            }
        )

    async def auth_login(self, request: web.Request) -> web.Response:
        user_id = self._get_user_id(request)
        if user_id is None:
            return _json_err("Откройте Mini App через Telegram", status=401, code="BAD_INIT_DATA")

        try:
            body = await self._read_json(request)
        except ValueError as exc:
            return _json_err(str(exc), status=400)

        username = str(body.get("username") or "").strip()
        password = str(body.get("password") or "").strip()
        if not username or not password:
            return _json_err("Введите логин и пароль", status=400)

        try:
            await self._sessions.login(user_id, username, password)
            user_info = await self._profiles.get_user_info(user_id)
        except TopAcademyAuthError:
            return _json_err("Неверный логин или пароль", status=401)
        except TopAcademyError as exc:
            return _json_err(f"Ошибка входа: {exc}", status=400)

        await self._monitor.enable_async(user_id, user_id)
        asyncio.create_task(_safe_optional(self._monitor.check_user_changes(user_id)))

        return _json_ok(
            {
                "authorized": True,
                "notifications": self._monitor.is_enabled(user_id),
                "user": user_info,
            }
        )

    async def auth_logout(self, request: web.Request) -> web.Response:
        user_id = self._get_user_id(request)
        if user_id is None:
            return _json_err("Откройте Mini App через Telegram", status=401, code="BAD_INIT_DATA")
        await self._monitor.clear_user_async(user_id)
        await self._sessions.logout(user_id)
        return _json_ok({"authorized": False, "notifications": False})

    async def notify_toggle(self, request: web.Request) -> web.Response:
        async def _op(user_id: int) -> dict[str, Any]:
            if not self._monitor.is_authorized(user_id):
                raise NotAuthorizedError()
            if self._monitor.is_enabled(user_id):
                await self._monitor.disable_async(user_id)
            else:
                await self._monitor.enable_async(user_id, user_id)
                await _safe_optional(self._monitor.check_user_changes(user_id))
            return {"notifications": self._monitor.is_enabled(user_id)}

        return await self._run_authed(request, _op)

    async def get_profile(self, request: web.Request) -> web.Response:
        async def _op(user_id: int) -> dict[str, Any]:
            info = await self._profiles.get_user_info(user_id)
            translations_coro = (
                _safe_optional(self._public_files.get_translations(user_id))
                if self._public_files is not None
                else asyncio.sleep(0, result=None)
            )
            (
                group_pos,
                stream_pos,
                achievements,
                settings,
                history_specs,
                group_specs,
                translations,
            ) = await asyncio.gather(
                _safe_optional(self._rating.get_group_points(user_id)),
                _safe_optional(self._rating.get_stream_points(user_id)),
                _safe_optional(self._profiles.get_student_achievements(user_id)),
                _safe_optional(self._profiles.get_settings(user_id)),
                _safe_optional(self._profiles.get_history_specs(user_id)),
                _safe_optional(self._profiles.get_group_specs(user_id)),
                translations_coro,
            )
            return {
                "info": info,
                "group_points": group_pos,
                "stream_points": stream_pos,
                "achievements": achievements,
                "settings": settings,
                "history_specs": history_specs,
                "group_specs": group_specs,
                "translations": translations,
                "notifications": self._monitor.is_enabled(user_id),
            }

        return await self._run_authed(request, _op)

    async def change_group(self, request: web.Request) -> web.Response:
        async def _op(user_id: int) -> Any:
            body = await self._read_json(request)
            group_id = int(body["group_id"])
            return await self._profiles.change_current_group(user_id, {"id_tgroups": group_id})

        return await self._run_authed(request, _op)

    async def get_schedule(self, request: web.Request) -> web.Response:
        async def _op(user_id: int) -> dict[str, Any]:
            mode = request.query.get("mode", "day")
            today = date.today()
            if mode == "tomorrow":
                target = today + timedelta(days=1)
                items = await self._schedule.get_day(user_id, target)
                return {"mode": mode, "date": target.isoformat(), "items": items}
            if mode == "week":
                monday = today - timedelta(days=today.weekday())
                sunday = monday + timedelta(days=6)
                days = await asyncio.gather(
                    *(
                        _safe_optional(self._schedule.get_day(user_id, monday + timedelta(days=i)))
                        for i in range(7)
                    )
                )
                merged = []
                for idx, day_items in enumerate(days):
                    if not day_items:
                        continue
                    day_iso = (monday + timedelta(days=idx)).isoformat()
                    for item in day_items:
                        entry = to_serializable(item)
                        if isinstance(entry, dict) and not entry.get("date"):
                            entry["date"] = day_iso
                        merged.append(entry)
                return {
                    "mode": mode,
                    "date_start": monday.isoformat(),
                    "date_end": sunday.isoformat(),
                    "items": merged,
                }
            if mode == "month":
                target_str = request.query.get("date") or today.isoformat()
                items = await self._schedule.get_month(user_id, target_str)
                return {"mode": mode, "date": target_str, "items": items}
            if mode == "events":
                target_str = request.query.get("date") or today.isoformat()
                items = await self._schedule.get_month_events(user_id, target_str)
                return {"mode": mode, "date": target_str, "items": items}
            if mode == "range":
                start = request.query.get("date_start") or today.isoformat()
                end = request.query.get("date_end") or (today + timedelta(days=7)).isoformat()
                items = await self._schedule.get_by_date_range(user_id, start, end)
                return {"mode": mode, "date_start": start, "date_end": end, "items": items}

            target_str = request.query.get("date") or today.isoformat()
            items = await self._schedule.get_day(user_id, target_str)
            return {"mode": "day", "date": target_str, "items": items}

        return await self._run_authed(request, _op)

    async def get_homeworks(self, request: web.Request) -> web.Response:
        async def _op(user_id: int) -> dict[str, Any]:
            status = int(request.query.get("status", "3"))
            raw_page = request.query.get("page")
            if raw_page is not None:
                page = max(1, int(raw_page))
                items, has_next = await self._homeworks.list_homeworks_page(
                    user_id,
                    page=page,
                    status=status,
                )
                return {
                    "items": items,
                    "status": status,
                    "page": page,
                    "has_next": has_next,
                }
            items = await self._homeworks.list_homeworks(user_id, status=status)
            return {"items": items, "status": status}

        return await self._run_authed(request, _op)

    async def get_homework_detail(self, request: web.Request) -> web.Response:
        async def _op(user_id: int) -> dict[str, Any]:
            hw_id = int(request.match_info["id"])
            pref_status = request.query.get("status")
            raw_page = request.query.get("page")
            info = await _safe_optional(self._homeworks.get_info(user_id, hw_id))
            if (
                info is None
                and pref_status is not None
                and pref_status.lstrip("-").isdigit()
                and raw_page is not None
                and raw_page.isdigit()
            ):
                page_res = await _safe_optional(
                    self._homeworks.list_homeworks_page(
                        user_id,
                        page=max(1, int(raw_page)),
                        status=int(pref_status),
                    )
                )
                if page_res is not None:
                    page_items, _ = page_res
                    info = next((item for item in page_items if item.id == hw_id), None)
            if info is None:
                statuses = [3, 0, 2, 5, 1]
                if pref_status is not None and pref_status.lstrip("-").isdigit():
                    st = int(pref_status)
                    statuses = [st] + [s for s in statuses if s != st]
                for st in statuses:
                    items = await _safe_optional(self._homeworks.list_homeworks(user_id, status=st))
                    if items:
                        info = next((item for item in items if item.id == hw_id), None)
                        if info is not None:
                            break
            if info is None:
                raise ValueError(f"Задание #{hw_id} не найдено")
            has_mat, tags = await asyncio.gather(
                _safe_optional(self._homeworks.has_material(user_id, hw_id)),
                _safe_optional(self._homeworks.get_evaluation_tags(user_id)),
            )
            return {"info": info, "has_material": bool(has_mat), "tags": tags or []}

        return await self._run_authed(request, _op)

    async def submit_homework(self, request: web.Request) -> web.Response:
        async def _op(user_id: int) -> Any:
            content_type = request.content_type or ""
            tmp_dir: str | None = None
            tmp_file_path: str | None = None

            try:
                if content_type.startswith("multipart/"):
                    reader = await request.multipart()
                    fields: dict[str, str] = {}
                    while True:
                        part = await reader.next()
                        if part is None:
                            break
                        if part.name == "file" and part.filename:
                            filename = Path(part.filename).name
                            ext = Path(filename).suffix.lower()
                            if ext in {".txt", ".csv"}:
                                raise ValueError("Файлы в формате .txt и .csv не допускаются")
                            data_bytes = await part.read(decode=False)
                            if data_bytes:
                                tmp_dir = tempfile.mkdtemp()
                                tmp_file_path = str(Path(tmp_dir) / filename)
                                Path(tmp_file_path).write_bytes(data_bytes)
                        elif part.name:
                            fields[part.name] = (await part.text()).strip()

                    hw_id = int(fields["id"])
                    answer_text = fields.get("answer_text", "")
                    spent_hours = fields.get("spent_hours", "00").zfill(2)[:2]
                    spent_minutes = fields.get("spent_minutes", "00").zfill(2)[:2]
                else:
                    body = await self._read_json(request)
                    hw_id = int(body["id"])
                    answer_text = str(body.get("answer_text") or "")
                    spent_hours = str(body.get("spent_hours") or "00").zfill(2)[:2]
                    spent_minutes = str(body.get("spent_minutes") or "00").zfill(2)[:2]

                return await self._homeworks.create_homework(
                    user_id,
                    homework_id=hw_id,
                    file_path=tmp_file_path,
                    answer_text=answer_text,
                    spent_hours=spent_hours,
                    spent_minutes=spent_minutes,
                )
            finally:
                if tmp_dir and os.path.exists(tmp_dir):
                    shutil.rmtree(tmp_dir, ignore_errors=True)

        return await self._run_authed(request, _op)

    async def rate_homework(self, request: web.Request) -> web.Response:
        async def _op(user_id: int) -> Any:
            body = await self._read_json(request)
            hw_id = int(body["id_dom_zad"])
            mark = int(body["mark"])
            comment = str(body.get("comment") or "")
            tags = body.get("tags")
            return await self._homeworks.rate_homework(
                user_id,
                id_dom_zad=hw_id,
                mark=mark,
                comment=comment,
                tags=tags if isinstance(tags, list) else None,
            )

        return await self._run_authed(request, _op)

    async def delete_homework(self, request: web.Request) -> web.Response:
        async def _op(user_id: int) -> Any:
            body = await self._read_json(request)
            hw_id = int(body["id"])
            return await self._homeworks.delete_homework(user_id, hw_id)

        return await self._run_authed(request, _op)

    async def get_academic(self, request: web.Request) -> web.Response:
        async def _op(user_id: int) -> dict[str, Any]:
            keys = [
                "group_leaders",
                "stream_leaders",
                "future_exams",
                "student_exams",
                "academic_performance",
                "attendance_statistic",
                "student_visits",
                "activity",
                "progress_chart",
                "attendance",
                "average_grade",
                "plan_url",
                "quarterly_grades",
                "page_counters",
                "library_count",
                "homework_count",
            ]
            results = await asyncio.gather(
                _safe_optional(self._rating.get_group_leaders(user_id)),
                _safe_optional(self._rating.get_leader_stream(user_id)),
                _safe_optional(self._metrics.get_future_exams(user_id)),
                _safe_optional(self._metrics.get_student_exams(user_id)),
                _safe_optional(self._metrics.get_academic_performance(user_id)),
                _safe_optional(self._metrics.get_attendance_statistic(user_id)),
                _safe_optional(self._metrics.get_student_visits(user_id)),
                _safe_optional(self._metrics.get_activity(user_id)),
                _safe_optional(self._metrics.get_progress_chart(user_id)),
                _safe_optional(self._metrics.get_attendance(user_id)),
                _safe_optional(self._metrics.get_average_grade(user_id)),
                _safe_optional(self._metrics.get_plan_url(user_id)),
                _safe_optional(self._metrics.get_school_quarterly_grades(user_id)),
                _safe_optional(self._counts.get_page_counters(user_id)),
                _safe_optional(self._counts.get_library_count(user_id)),
                _safe_optional(self._counts.get_homework_count(user_id)),
            )
            return dict(zip(keys, results))

        return await self._run_authed(request, _op)

    async def list_methods(self, _request: web.Request) -> web.Response:
        return _json_ok({"methods": self._sections.available_raw_methods()})

    async def call_method(self, request: web.Request) -> web.Response:
        async def _op(user_id: int) -> Any:
            body = await self._read_json(request)
            method_key = str(body.get("method") or "").strip()
            if not method_key:
                raise ValueError("Укажите поле 'method'")
            params = body.get("params") or {}
            if not isinstance(params, dict):
                raise ValueError("Поле 'params' должно быть объектом")
            return await self._sections.call_raw_data(user_id, method_key, params)

        return await self._run_authed(request, _op)

    def build_app(self) -> web.Application:
        @web.middleware
        async def no_cache_static_middleware(
            request: web.Request,
            handler: Callable[[web.Request], Awaitable[web.StreamResponse]],
        ) -> web.StreamResponse:
            response = await handler(request)
            if request.path == "/" or request.path.startswith("/static/"):
                response.headers["Cache-Control"] = "no-store, no-cache, must-revalidate, max-age=0"
                response.headers["Pragma"] = "no-cache"
            return response

        app = web.Application(middlewares=[no_cache_static_middleware])
        app.router.add_get("/", self.index)
        app.router.add_get("/static/index.html", self.index)
        app.router.add_get("/health", self.health)
        app.router.add_static("/static", _STATIC_DIR)
        app.router.add_static("/assets", _ASSETS_DIR)
        app.router.add_get("/api/auth/status", self.auth_status)
        app.router.add_post("/api/auth/login", self.auth_login)
        app.router.add_post("/api/auth/logout", self.auth_logout)
        app.router.add_post("/api/notify/toggle", self.notify_toggle)
        app.router.add_get("/api/profile", self.get_profile)
        app.router.add_post("/api/profile/group", self.change_group)
        app.router.add_get("/api/schedule", self.get_schedule)
        app.router.add_get("/api/homework", self.get_homeworks)
        app.router.add_get("/api/homework/{id}", self.get_homework_detail)
        app.router.add_post("/api/homework/submit", self.submit_homework)
        app.router.add_post("/api/homework/rate", self.rate_homework)
        app.router.add_post("/api/homework/delete", self.delete_homework)
        app.router.add_get("/api/academic", self.get_academic)
        app.router.add_get("/api/methods", self.list_methods)
        app.router.add_post("/api/call", self.call_method)
        return app


async def start_webapp_server(
    server: MiniAppServer,
    host: str,
    port: int,
) -> web.AppRunner:
    runner = web.AppRunner(server.build_app())
    await runner.setup()
    site = web.TCPSite(runner, host, port)
    await site.start()
    return runner
