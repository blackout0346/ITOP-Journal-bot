import html
import re
from datetime import date
from typing import Any, Awaitable, Callable, TypeVar

from pydantic import BaseModel
from top_academy_api.exceptions import TopAcademyAuthError, TopAcademyError

from Services.session_service import NotAuthorizedError

T = TypeVar("T")

_WEEKDAYS_RU = (
    "Понедельник",
    "Вторник",
    "Среда",
    "Четверг",
    "Пятница",
    "Суббота",
    "Воскресенье",
)

_HTML_TAG_RE = re.compile(r"<[^>]+>")

_FIELD_LABELS: dict[str, str] = {
    "id": "ID",
    "date": "Дата",
    "name": "Название",
    "title": "Заголовок",
    "theme": "Тема",
    "subject": "Предмет",
    "subject_name": "Предмет",
    "name_spec": "Предмет",
    "spec_name": "Специальность",
    "teacher_name": "Преподаватель",
    "fio_teach": "Преподаватель",
    "room_name": "Кабинет",
    "lesson": "Пара",
    "started_at": "Начало",
    "finished_at": "Конец",
    "date_start": "Начало",
    "date_end": "Конец",
    "points": "Баллы",
    "previous_points": "Предыдущие баллы",
    "current_point": "Баллы",
    "mark": "Оценка",
    "amount": "Сумма / баллы",
    "sum": "Сумма",
    "price": "Стоимость",
    "status": "Статус",
    "comment": "Комментарий",
    "description": "Описание",
    "text": "Текст",
    "message": "Сообщение",
    "completion_time": "Сдать до",
    "creation_time": "Создано",
    "overdue_time": "Просрочено до",
    "full_name": "ФИО",
    "ful_name": "ФИО",
    "position": "Позиция",
    "count": "Количество",
    "counter": "Количество",
    "counter_type": "Тип счётчика",
    "email": "Email",
    "phone": "Телефон",
    "address": "Адрес",
    "url": "Ссылка",
    "link": "Ссылка",
    "file_path": "Файл",
    "filename": "Имя файла",
    "stud_answer": "Ответ студента",
    "auto_mark": "Автооценка",
    "has_rasp": "Есть расписание",
    "action": "Действие",
    "achievements_name": "Достижение",
    "translate_key": "Ключ",
    "is_active": "Активно",
    "group_name": "Группа",
    "stream_name": "Поток",
    "age": "Возраст",
    "birthday": "Дата рождения",
    "date_birth": "Дата рождения",
    "city": "Город",
    "ok": "Успешно",
}


def esc(value: Any) -> str:
    """Экранирует текст для безопасной вставки в Telegram HTML."""
    return html.escape(str(value or ""), quote=False)


def clean_plain_text(value: Any) -> str:
    """Убирает HTML-теги из строк API и нормализует пробелы."""
    raw = html.unescape(str(value or ""))
    no_tags = _HTML_TAG_RE.sub(" ", raw)
    return " ".join(no_tags.split())


def format_date_ru(target_date: date) -> str:
    """Возвращает дату с днём недели на русском (напр. 'Понедельник, 30.11.2026')."""
    weekday = _WEEKDAYS_RU[target_date.weekday()]
    return f"{weekday}, {target_date.strftime('%d.%m.%Y')}"


def format_diff(diff: int) -> str:
    """Форматирует изменение позиции в рейтинге."""
    if diff > 0:
        return f" ▲ +{diff}"
    if diff < 0:
        return f" ▼ {diff}"
    return ""


def to_serializable(data: Any) -> Any:
    """Преобразует Pydantic-модели и вложенные структуры к базовым типам Python."""
    if isinstance(data, BaseModel):
        return data.model_dump()
    if isinstance(data, list):
        return [to_serializable(item) for item in data]
    if isinstance(data, dict):
        return {k: to_serializable(v) for k, v in data.items()}
    return data


def _label_for(key: str) -> str:
    if key in _FIELD_LABELS:
        return _FIELD_LABELS[key]
    return key.replace("_", " ").strip().capitalize()


def _format_scalar(value: Any) -> str:
    if isinstance(value, bool):
        return "Да" if value else "Нет"
    if value is None:
        return "—"
    cleaned = clean_plain_text(value)
    if len(cleaned) > 220:
        cleaned = cleaned[:217].rstrip() + "…"
    return esc(cleaned) if cleaned else "—"


def _format_dict_lines(item: dict[str, Any], indent: str = "") -> list[str]:
    lines: list[str] = []
    for key, val in item.items():
        if val is None or val == "" or val == []:
            continue
        label = _label_for(str(key))
        if isinstance(val, dict):
            sub = _format_dict_lines(val, indent=indent + "   ")
            if sub:
                lines.append(f"{indent}• <b>{esc(label)}:</b>")
                lines.extend(sub)
        elif isinstance(val, list):
            if not val:
                continue
            if all(not isinstance(x, (dict, list)) for x in val):
                joined = ", ".join(_format_scalar(x) for x in val[:10])
                suffix = f" (+{len(val) - 10})" if len(val) > 10 else ""
                lines.append(f"{indent}• <b>{esc(label)}:</b> {joined}{suffix}")
            else:
                lines.append(f"{indent}• <b>{esc(label)}:</b> ({len(val)})")
                for sub_item in val[:5]:
                    if isinstance(sub_item, dict):
                        lines.extend(_format_dict_lines(sub_item, indent=indent + "   "))
                    else:
                        lines.append(f"{indent}   – {_format_scalar(sub_item)}")
                if len(val) > 5:
                    lines.append(f"{indent}   <i>… ещё {len(val) - 5}</i>")
        else:
            lines.append(f"{indent}• <b>{esc(label)}:</b> {_format_scalar(val)}")
    return lines


def format_data_response(title: str, data: Any, max_len: int = 3800) -> str:
    """Форматирует любой ответ API в читаемый человеко-понятный текст (без JSON)."""
    header = f"📄 <b>{esc(title)}</b>\n━━━━━━━━━━━━━━━━━━"
    normalized = to_serializable(data)
    if normalized in (None, [], {}):
        return f"{header}\n\n<i>Нет данных.</i>"

    if isinstance(normalized, dict):
        body_lines = _format_dict_lines(normalized)
        if not body_lines:
            return f"{header}\n\n<i>Нет данных.</i>"
        text = header + "\n\n" + "\n".join(body_lines)
        if len(text) > max_len:
            text = text[: max_len - 20].rstrip() + "\n\n<i>… текст сокращён.</i>"
        return text

    if isinstance(normalized, list):
        blocks: list[str] = [header]
        shown = 0
        for idx, item in enumerate(normalized, start=1):
            if isinstance(item, dict):
                item_lines = _format_dict_lines(item, indent="   ")
                if not item_lines:
                    continue
                block = f"\n<b>{idx}.</b>\n" + "\n".join(item_lines)
            else:
                block = f"\n{idx}. {_format_scalar(item)}"

            candidate = "\n".join(blocks + [block])
            if len(candidate) > max_len - 60:
                break
            blocks.append(block)
            shown += 1

        if shown == 0:
            return f"{header}\n\n<i>Нет данных.</i>"
        if shown < len(normalized):
            blocks.append(f"\n<i>… показаны первые {shown} из {len(normalized)}.</i>")
        return "\n".join(blocks)

    return f"{header}\n\n{_format_scalar(normalized)}"


async def run_api_action(
    action: Callable[[], Awaitable[T]],
    formatter: Callable[[T], str],
) -> str:
    """Единая обработка ошибок авторизации и API для контроллеров."""
    try:
        result = await action()
    except NotAuthorizedError as exc:
        return f"🔒 {esc(exc)}"
    except TopAcademyAuthError:
        return "⚠️ Сессия истекла или доступ запрещён. Выполните вход заново: /login"
    except TopAcademyError as exc:
        return f"⚠️ Ошибка API Журнала: <code>{esc(exc)}</code>"
    return formatter(result)
