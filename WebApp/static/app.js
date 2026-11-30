(() => {
  const tg = window.Telegram && window.Telegram.WebApp ? window.Telegram.WebApp : null;
  if (tg) {
    tg.ready();
    tg.expand();
  }

  const LABELS = {
    id: "ID",
    date: "Дата",
    name: "Название",
    title: "Заголовок",
    theme: "Тема",
    subject: "Предмет",
    subject_name: "Предмет",
    name_spec: "Предмет",
    spec_name: "Специальность",
    teacher_name: "Преподаватель",
    fio_teach: "Преподаватель",
    room_name: "Кабинет",
    lesson: "Пара",
    started_at: "Начало",
    finished_at: "Конец",
    points: "Баллы",
    previous_points: "Пред. баллы",
    current_point: "Баллы",
    mark: "Оценка",
    amount: "Сумма / баллы",
    status: "Статус",
    comment: "Комментарий",
    description: "Описание",
    completion_time: "Сдать до",
    creation_time: "Создано",
    overdue_time: "Просрочено",
    full_name: "ФИО",
    position: "Позиция",
    count: "Количество",
    counter: "Количество",
    counter_type: "Тип счётчика",
    email: "Email",
    phone: "Телефон",
    address: "Адрес",
    url: "Ссылка",
    link: "Ссылка",
    file_path: "Файл",
    filename: "Имя файла",
    stud_answer: "Ответ",
    group_name: "Группа",
    stream_name: "Поток",
    age: "Возраст",
    birthday: "Дата рождения",
    date_birth: "Дата рождения",
    ful_name: "ФИО",
    photo_path: "Фото",
    phones: "Телефоны",
    links: "Ссылки",
    has_not_approved_data: "Есть неподтверждённые данные",
    action: "Действие",
    achievements_name: "Достижение",
    translate_key: "Достижение",
    is_active: "Получено",
    achieve_points: "Награда",
    points_count: "Баллы",
    short_name_spec: "Краткое название",
    id_spec: "ID предмета",
  };

  const ACHIEVEMENT_RU = {
    achievement_first_homework: "Первое домашнее задание",
    achievement_homework_5: "5 домашних заданий",
    achievement_homework_10: "10 домашних заданий",
    achievement_homework_25: "25 домашних заданий",
    achievement_homework_50: "50 домашних заданий",
    achievement_homework_100: "100 домашних заданий",
    achievement_first_visit: "Первое занятие",
    achievement_perfect_attendance: "100% посещаемость",
    achievement_best_mark: "Отличная оценка",
    achievement_top_group: "Лидер группы",
    achievement_top_stream: "Лидер потока",
    achievement_profile_filled: "Заполненный профиль",
    achievement_first_review: "Первый отзыв",
  };

  const QUICK_SECTIONS = [
    ["library.list_", "Библиотека"],
    ["library.list_all", "Вся библиотека"],
    ["library.get_opened_interview", "Интервью"],
    ["library.quizzes_academic_debt", "Академ. долги"],
    ["payment.get_schedule", "График оплат"],
    ["payment.get_history", "История оплат"],
    ["payment.get_index", "Платежи (сводка)"],
    ["payment.download_requisites", "Реквизиты"],
    ["portfolio.list_", "Портфолио"],
    ["portfolio.get_history", "История портфолио"],
    ["news.get_latest", "Новости"],
    ["news.count_unread", "Непрочит. новости"],
    ["story.get_stories", "Истории"],
    ["reviews.list_", "Отзывы"],
    ["feedback.get_evaluate_lesson_list", "Оценить уроки"],
    ["signal.list_", "Сигналы"],
    ["signal.problems_list", "Список проблем"],
    ["contacts.get_contacts", "Контакты"],
    ["public.get_languages", "Языки"],
    ["public.get_cities", "Города"],
  ];

  const state = {
    authorized: false,
    notifications: false,
    academicCache: null,
    hwTab: "list",
    schTab: "day",
    acTab: "leaders",
  };

  const $ = (id) => document.getElementById(id);

  function stripTags(val) {
    const tmp = document.createElement("div");
    tmp.innerHTML = String(val ?? "");
    return (tmp.textContent || tmp.innerText || "").replace(/\s+/g, " ").trim();
  }

  function escHtml(val) {
    return String(val ?? "")
      .replace(/&/g, "&amp;")
      .replace(/</g, "&lt;")
      .replace(/>/g, "&gt;");
  }

  function labelFor(key) {
    if (LABELS[key]) return LABELS[key];
    return key.replace(/_/g, " ").replace(/^\w/, (c) => c.toUpperCase());
  }

  function formatScalar(val) {
    if (typeof val === "boolean") return val ? "Да" : "Нет";
    if (val === null || val === undefined || val === "") return "—";
    const text = stripTags(val);
    return text.length > 220 ? text.slice(0, 217) + "…" : text;
  }

  function renderKvRows(obj) {
    const rows = [];
    for (const [k, v] of Object.entries(obj || {})) {
      if (v === null || v === undefined || v === "" || (Array.isArray(v) && v.length === 0)) continue;
      if (typeof v === "object") {
        const sub = Array.isArray(v)
          ? `${v.length} эл.`
          : Object.entries(v)
              .slice(0, 4)
              .map(([sk, sv]) => `${labelFor(sk)}: ${formatScalar(sv)}`)
              .join(" · ");
        rows.push(`<div class="kv-row"><span class="kv-key">${escHtml(labelFor(k))}</span><span class="kv-val">${escHtml(sub || "—")}</span></div>`);
      } else {
        rows.push(`<div class="kv-row"><span class="kv-key">${escHtml(labelFor(k))}</span><span class="kv-val">${escHtml(formatScalar(v))}</span></div>`);
      }
    }
    return rows.join("");
  }

  function renderDataCards(title, data) {
    if (data === null || data === undefined || (Array.isArray(data) && data.length === 0)) {
      return `<div class="card"><h3>${escHtml(title)}</h3><p class="muted">Нет данных.</p></div>`;
    }
    if (Array.isArray(data)) {
      const slice = data.slice(0, 30);
      const cards = slice
        .map((item, idx) => {
          if (item && typeof item === "object") {
            return `<div class="card"><div class="badge">#${idx + 1}</div>${renderKvRows(item)}</div>`;
          }
          return `<div class="card">${idx + 1}. ${escHtml(formatScalar(item))}</div>`;
        })
        .join("");
      const more = data.length > 30 ? `<p class="muted">Показаны первые 30 из ${data.length}</p>` : "";
      return `<div class="card"><h3>${escHtml(title)} (${data.length})</h3></div>${cards}${more}`;
    }
    if (typeof data === "object") {
      return `<div class="card"><h3>${escHtml(title)}</h3>${renderKvRows(data) || '<p class="muted">Пусто</p>'}</div>`;
    }
    return `<div class="card"><h3>${escHtml(title)}</h3><p>${escHtml(formatScalar(data))}</p></div>`;
  }

  async function api(path, options = {}) {
    const headers = { ...(options.headers || {}) };
    if (tg && tg.initData) {
      headers["X-Telegram-Init-Data"] = tg.initData;
    }
    if (options.body && !headers["Content-Type"]) {
      headers["Content-Type"] = "application/json";
    }
    const resp = await fetch(path, { ...options, headers });
    const rawText = await resp.text();
    let json = null;
    try {
      json = JSON.parse(rawText);
    } catch {
      throw new Error(`Ошибка сервера (${resp.status}): ${rawText.slice(0, 160) || "пустой ответ"}`);
    }
    if (!resp.ok || !json.ok) {
      if (json && json.code === "NOT_AUTHORIZED") {
        showLogin();
      }
      throw new Error((json && json.error) || `Ошибка HTTP ${resp.status}`);
    }
    return json.data;
  }

  function showLogin(errMsg = "") {
    state.authorized = false;
    $("login-view").classList.remove("hidden");
    $("main-view").classList.add("hidden");
    $("bottom-nav").classList.add("hidden");
    $("topbar-actions").classList.add("hidden");
    $("topbar-sub").textContent = "Требуется вход";
    if (errMsg) {
      $("login-error").textContent = errMsg;
      $("login-error").classList.remove("hidden");
    } else {
      $("login-error").classList.add("hidden");
    }
  }

  function showMain(user) {
    state.authorized = true;
    $("login-view").classList.add("hidden");
    $("main-view").classList.remove("hidden");
    $("bottom-nav").classList.remove("hidden");
    $("topbar-actions").classList.remove("hidden");
    $("topbar-sub").textContent = user ? `${user.full_name} · ${user.group_name}` : "Авторизован";
    updateNotifyButton();
  }

  function updateNotifyButton() {
    $("btn-notify").textContent = state.notifications ? "🔔 Вкл" : "🔕 Выкл";
  }

  function openModal(title, htmlContent) {
    $("modal-title").textContent = title;
    $("modal-body").innerHTML = htmlContent;
    $("modal").classList.remove("hidden");
  }

  function closeModal() {
    $("modal").classList.add("hidden");
    $("modal-body").innerHTML = "";
  }

  // --- Расписание ---
  async function loadSchedule(mode = state.schTab) {
    state.schTab = mode;
    const box = $("schedule-content");
    box.innerHTML = `<div class="card"><p class="muted">Загрузка расписания...</p></div>`;
    let url = `/api/schedule?mode=${encodeURIComponent(mode)}`;
    if (mode === "range") {
      const start = $("sch-start").value;
      const end = $("sch-end").value;
      if (!start || !end) {
        box.innerHTML = `<div class="card"><p class="muted">Выберите даты начала и конца.</p></div>`;
        return;
      }
      url += `&date_start=${encodeURIComponent(start)}&date_end=${encodeURIComponent(end)}`;
    }
    try {
      const res = await api(url);
      const items = res.items || [];
      if (mode === "events" || mode === "range") {
        box.innerHTML = renderDataCards("Расписание", items);
        return;
      }
      if (!Array.isArray(items) || items.length === 0) {
        box.innerHTML = `<div class="card"><h3>Занятий нет</h3><p class="muted">На выбранный период пар не найдено.</p></div>`;
        return;
      }
      const sorted = [...items].sort((a, b) => (a.lesson || 0) - (b.lesson || 0));
      box.innerHTML = sorted
        .map(
          (item) => `
          <div class="card">
            <div class="lesson-head">
              <span class="badge">${escHtml(item.lesson)} пара</span>
              <span>${escHtml(item.started_at)}–${escHtml(item.finished_at)}</span>
            </div>
            <h3>${escHtml(item.subject_name)}</h3>
            <div class="kv-row"><span class="kv-key">Кабинет</span><span class="kv-val">${escHtml(item.room_name)}</span></div>
            <div class="kv-row"><span class="kv-key">Преподаватель</span><span class="kv-val">${escHtml(item.teacher_name)}</span></div>
            ${item.date ? `<div class="kv-row"><span class="kv-key">Дата</span><span class="kv-val">${escHtml(item.date)}</span></div>` : ""}
          </div>`
        )
        .join("");
    } catch (err) {
      box.innerHTML = `<div class="error-box">${escHtml(err.message)}</div>`;
    }
  }

  // --- Домашки ---
  async function loadHomework(sub = state.hwTab) {
    state.hwTab = sub;
    const box = $("homework-content");
    box.innerHTML = `<div class="card"><p class="muted">Загрузка...</p></div>`;
    try {
      const data = await api("/api/homework");
      if (sub === "counters") {
        box.innerHTML = renderDataCards("Счётчики ДЗ", data.counters);
        return;
      }
      if (sub === "tags") {
        box.innerHTML = renderDataCards("Теги оценки ДЗ", data.tags);
        return;
      }
      if (sub === "history") {
        box.innerHTML = renderDataCards("История групп ДЗ", data.group_history);
        return;
      }

      const items = data.items || [];
      if (!items.length) {
        box.innerHTML = `<div class="card"><h3>Заданий нет</h3><p class="muted">Активных домашних заданий не найдено.</p></div>`;
        return;
      }
      box.innerHTML = items
        .slice(0, 25)
        .map(
          (hw) => `
          <div class="card">
            <div class="lesson-head">
              <span class="badge">${escHtml(hw.name_spec)}</span>
              <span class="muted">до ${escHtml(hw.completion_time)}</span>
            </div>
            <h3>${escHtml(hw.theme)}</h3>
            <div class="kv-row"><span class="kv-key">Преподаватель</span><span class="kv-val">${escHtml(hw.fio_teach)}</span></div>
            ${hw.homework_stud && hw.homework_stud.mark !== null ? `<div class="kv-row"><span class="kv-key">Оценка</span><span class="kv-val">${escHtml(hw.homework_stud.mark)}</span></div>` : ""}
            <div class="row-gap" style="margin-top:10px">
              <button class="btn small primary" data-hw-open="${hw.id}" type="button">Подробнее / Сдать</button>
            </div>
          </div>`
        )
        .join("");

      box.querySelectorAll("[data-hw-open]").forEach((btn) => {
        btn.addEventListener("click", () => openHomeworkModal(btn.dataset.hwOpen));
      });
    } catch (err) {
      box.innerHTML = `<div class="error-box">${escHtml(err.message)}</div>`;
    }
  }

  async function openHomeworkModal(hwId) {
    openModal(`ДЗ #${hwId}`, `<p class="muted">Загрузка...</p>`);
    try {
      const res = await api(`/api/homework/${hwId}`);
      const hw = res.info || {};
      $("modal-body").innerHTML = `
        ${renderKvRows({
          name_spec: hw.name_spec,
          theme: hw.theme,
          fio_teach: hw.fio_teach,
          completion_time: hw.completion_time,
          comment: hw.comment,
          has_material: res.has_material,
          file_path: hw.file_path,
        })}
        <hr style="border:none;border-top:1px solid var(--border);margin:12px 0" />
        <form id="hw-submit-form" class="form">
          <label class="field">
            <span>Текст ответа</span>
            <textarea id="hw-answer" placeholder="Введите ваш ответ на задание..."></textarea>
          </label>
          <button class="btn primary small" type="submit">Отправить ответ</button>
        </form>
        <form id="hw-rate-form" class="form" style="margin-top:12px">
          <div class="row-gap">
            <input id="hw-mark" type="number" min="1" max="5" placeholder="Оценка (1-5)" style="max-width:120px" required />
            <input id="hw-rate-comment" type="text" placeholder="Комментарий к оценке" />
            <button class="btn small" type="submit">Оценить</button>
          </div>
        </form>
        <div style="margin-top:12px">
          <button id="hw-delete-btn" class="btn danger small" type="button">Удалить ответ/черновик</button>
        </div>
        <div id="hw-modal-msg" class="muted" style="margin-top:8px"></div>
      `;

      $("hw-submit-form").addEventListener("submit", async (e) => {
        e.preventDefault();
        try {
          await api("/api/homework/submit", {
            method: "POST",
            body: JSON.stringify({ id: Number(hwId), answer_text: $("hw-answer").value }),
          });
          $("hw-modal-msg").textContent = "✅ Ответ отправлен!";
        } catch (err) {
          $("hw-modal-msg").textContent = "❌ " + err.message;
        }
      });

      $("hw-rate-form").addEventListener("submit", async (e) => {
        e.preventDefault();
        try {
          await api("/api/homework/rate", {
            method: "POST",
            body: JSON.stringify({
              id_dom_zad: Number(hwId),
              mark: Number($("hw-mark").value),
              comment: $("hw-rate-comment").value,
            }),
          });
          $("hw-modal-msg").textContent = "⭐ Оценка сохранена!";
        } catch (err) {
          $("hw-modal-msg").textContent = "❌ " + err.message;
        }
      });

      $("hw-delete-btn").addEventListener("click", async () => {
        try {
          await api("/api/homework/delete", {
            method: "POST",
            body: JSON.stringify({ id: Number(hwId) }),
          });
          $("hw-modal-msg").textContent = "🗑 Удалено.";
        } catch (err) {
          $("hw-modal-msg").textContent = "❌ " + err.message;
        }
      });
    } catch (err) {
      $("modal-body").innerHTML = `<div class="error-box">${escHtml(err.message)}</div>`;
    }
  }

  // --- Учёба / Рейтинг / Метрики ---
  async function loadAcademic(sub = state.acTab, force = false) {
    state.acTab = sub;
    const box = $("academic-content");
    if (!state.academicCache || force) {
      box.innerHTML = `<div class="card"><p class="muted">Загрузка аналитики...</p></div>`;
      try {
        state.academicCache = await api("/api/academic");
      } catch (err) {
        box.innerHTML = `<div class="error-box">${escHtml(err.message)}</div>`;
        return;
      }
    }
    const d = state.academicCache;
    if (sub === "leaders") {
      box.innerHTML =
        renderDataCards("Лидеры группы", d.group_leaders) +
        renderDataCards("Лидеры потока", d.stream_leaders);
    } else if (sub === "exams") {
      box.innerHTML =
        renderDataCards("Предстоящие экзамены", d.future_exams) +
        renderDataCards("Экзамены студента", d.student_exams);
    } else if (sub === "visits") {
      box.innerHTML =
        renderDataCards("Посещения и оценки", d.student_visits) +
        renderDataCards("Статистика посещаемости", d.attendance_statistic);
    } else if (sub === "metrics") {
      box.innerHTML =
        renderDataCards("Средний балл", d.average_grade) +
        renderDataCards("Посещаемость (график)", d.attendance) +
        renderDataCards("График прогресса", d.progress_chart) +
        renderDataCards("Активность", d.activity);
    } else {
      box.innerHTML =
        renderDataCards("Академическая успеваемость", d.academic_performance) +
        renderDataCards("Четвертные оценки", d.quarterly_grades) +
        renderDataCards("Учебный план", d.plan_url) +
        renderDataCards("Счётчики", {
          page_counters: d.page_counters,
          library_count: d.library_count,
          homework_count: d.homework_count,
        });
    }
  }

  function findTranslation(key, translations) {
    if (!key) return "Достижение";
    if (translations && typeof translations === "object") {
      if (typeof translations[key] === "string" && translations[key].trim()) {
        return stripTags(translations[key]);
      }
      if (translations.ru && typeof translations.ru[key] === "string") {
        return stripTags(translations.ru[key]);
      }
    }
    if (ACHIEVEMENT_RU[key]) return ACHIEVEMENT_RU[key];
    return key
      .replace(/^achievement_/, "")
      .replace(/_/g, " ")
      .replace(/^\w/, (c) => c.toUpperCase());
  }

  function renderAchievements(items, translations) {
    if (!Array.isArray(items) || items.length === 0) {
      return `<div class="card"><h3>🏆 Достижения</h3><p class="muted">Нет данных о достижениях.</p></div>`;
    }
    const unlockedCount = items.filter((a) => Boolean(a && a.is_active)).length;
    const sorted = [...items].sort((a, b) => Number(Boolean(b && b.is_active)) - Number(Boolean(a && a.is_active)));

    const cards = sorted
      .slice(0, 30)
      .map((a) => {
        const key = a.translate_key || a.name || "";
        const title = findTranslation(key, translations);
        const active = Boolean(a.is_active);
        const pts = a.achieve_points && a.achieve_points.points_count != null
          ? a.achieve_points.points_count
          : a.points_count;
        return `
          <div class="card">
            <div class="lesson-head">
              <span class="badge">${active ? "✅ Получено" : "🔒 Не получено"}</span>
              ${pts != null ? `<span>🪙 +${escHtml(pts)}</span>` : ""}
            </div>
            <h3>${escHtml(title)}</h3>
          </div>`;
      })
      .join("");

    return `<div class="card"><h3>🏆 Достижения (получено ${unlockedCount} из ${items.length})</h3></div>${cards}`;
  }

  // --- Профиль ---
  async function loadProfile() {
    const box = $("profile-content");
    box.innerHTML = `<div class="card"><p class="muted">Загрузка профиля...</p></div>`;
    try {
      const p = await api("/api/profile");
      const info = p.info || {};
      const coins = (info.gaming_points || []).reduce((acc, x) => acc + (x.points || 0), 0);
      const groups = info.groups || [];
      const groupOptions = groups
        .map((g) => `<option value="${g.id}" ${g.id === info.current_group_id ? "selected" : ""}>${escHtml(g.name)} (ID ${g.id})</option>`)
        .join("");

      box.innerHTML = `
        <div class="card">
          <h3>${escHtml(info.full_name || "Студент")}</h3>
          <div class="kv-row"><span class="kv-key">Группа</span><span class="kv-val">${escHtml(info.group_name)}</span></div>
          <div class="kv-row"><span class="kv-key">Поток</span><span class="kv-val">${escHtml(info.stream_name)}</span></div>
          <div class="kv-row"><span class="kv-key">Возраст</span><span class="kv-val">${escHtml(info.age)} (${escHtml(info.birthday)})</span></div>
          <div class="kv-row"><span class="kv-key">Топкоины / баллы</span><span class="kv-val">${coins}</span></div>
          ${p.group_points ? `<div class="kv-row"><span class="kv-key">Место в группе</span><span class="kv-val">#${escHtml(p.group_points.studentPosition)}</span></div>` : ""}
          ${p.stream_points ? `<div class="kv-row"><span class="kv-key">Место в потоке</span><span class="kv-val">#${escHtml(p.stream_points.studentPosition)}</span></div>` : ""}
        </div>
        ${
          groups.length
            ? `<div class="card">
                <h3>Смена текущей группы</h3>
                <div class="row-gap">
                  <select id="group-select">${groupOptions}</select>
                  <button id="btn-change-group" class="btn primary small" type="button">Применить</button>
                </div>
                <div id="group-msg" class="muted" style="margin-top:6px"></div>
              </div>`
            : ""
        }
        ${renderAchievements(p.achievements, p.translations)}
        ${renderDataCards("Настройки профиля", p.settings)}
        ${renderDataCards("Специальности группы", p.group_specs)}
      `;

      const changeBtn = $("btn-change-group");
      if (changeBtn) {
        changeBtn.addEventListener("click", async () => {
          try {
            await api("/api/profile/group", {
              method: "POST",
              body: JSON.stringify({ group_id: Number($("group-select").value) }),
            });
            state.academicCache = null;
            await loadProfile();
            $("group-msg").textContent = "✅ Группа изменена.";
          } catch (err) {
            $("group-msg").textContent = "❌ " + err.message;
          }
        });
      }
    } catch (err) {
      box.innerHTML = `<div class="error-box">${escHtml(err.message)}</div>`;
    }
  }

  // --- Все разделы и консоль методов ---
  async function initSections() {
    const chips = $("sections-buttons");
    chips.innerHTML = QUICK_SECTIONS.map(
      ([method, label]) => `<button class="chip-btn" data-api-quick="${method}" type="button">${escHtml(label)}</button>`
    ).join("");

    chips.querySelectorAll("[data-api-quick]").forEach((btn) => {
      btn.addEventListener("click", async () => {
        chips.querySelectorAll(".chip-btn").forEach((b) => b.classList.remove("active"));
        btn.classList.add("active");
        await runApiCall(btn.dataset.apiQuick, {});
      });
    });

    try {
      const data = await api("/api/methods");
      const methods = data.methods || [];
      $("api-method-select").innerHTML = methods
        .map((m) => `<option value="${escHtml(m)}">${escHtml(m)}</option>`)
        .join("");
    } catch (_) {}
  }

  async function runApiCall(method, params) {
    const out = $("sections-content");
    out.innerHTML = `<div class="card"><p class="muted">Выполнение ${escHtml(method)}...</p></div>`;
    try {
      const data = await api("/api/call", {
        method: "POST",
        body: JSON.stringify({ method, params }),
      });
      out.innerHTML = renderDataCards(method, data);
    } catch (err) {
      out.innerHTML = `<div class="error-box">${escHtml(err.message)}</div>`;
    }
  }

  // --- Обработчики событий ---
  $("login-form").addEventListener("submit", async (e) => {
    e.preventDefault();
    $("login-error").classList.add("hidden");
    $("login-submit").disabled = true;
    try {
      const data = await api("/api/auth/login", {
        method: "POST",
        body: JSON.stringify({
          username: $("login-username").value.trim(),
          password: $("login-password").value.trim(),
        }),
      });
      $("login-password").value = "";
      state.notifications = Boolean(data.notifications);
      showMain(data.user);
      await loadSchedule("day");
    } catch (err) {
      $("login-error").textContent = err.message;
      $("login-error").classList.remove("hidden");
    } finally {
      $("login-submit").disabled = false;
    }
  });

  $("btn-logout").addEventListener("click", async () => {
    await api("/api/auth/logout", { method: "POST" }).catch(() => {});
    state.academicCache = null;
    showLogin();
  });

  $("btn-notify").addEventListener("click", async () => {
    try {
      const data = await api("/api/notify/toggle", { method: "POST" });
      state.notifications = Boolean(data.notifications);
      updateNotifyButton();
    } catch (_) {}
  });

  $("modal-close").addEventListener("click", closeModal);
  $("modal").addEventListener("click", (e) => {
    if (e.target === $("modal")) closeModal();
  });

  document.querySelectorAll(".nav-btn").forEach((btn) => {
    btn.addEventListener("click", () => {
      document.querySelectorAll(".nav-btn").forEach((b) => b.classList.remove("active"));
      btn.classList.add("active");
      const tab = btn.dataset.tab;
      document.querySelectorAll(".tab-panel").forEach((p) => p.classList.remove("active"));
      $(`tab-${tab}`).classList.add("active");

      if (tab === "schedule") loadSchedule(state.schTab);
      if (tab === "homework") loadHomework(state.hwTab);
      if (tab === "academic") loadAcademic(state.acTab);
      if (tab === "profile") loadProfile();
    });
  });

  document.querySelectorAll("[data-sch]").forEach((btn) => {
    btn.addEventListener("click", () => {
      document.querySelectorAll("[data-sch]").forEach((b) => b.classList.remove("active"));
      btn.classList.add("active");
      const mode = btn.dataset.sch;
      $("schedule-range-box").classList.toggle("hidden", mode !== "range");
      if (mode !== "range") loadSchedule(mode);
    });
  });
  $("btn-sch-range").addEventListener("click", () => loadSchedule("range"));

  document.querySelectorAll("[data-hw]").forEach((btn) => {
    btn.addEventListener("click", () => {
      document.querySelectorAll("[data-hw]").forEach((b) => b.classList.remove("active"));
      btn.classList.add("active");
      loadHomework(btn.dataset.hw);
    });
  });

  document.querySelectorAll("[data-ac]").forEach((btn) => {
    btn.addEventListener("click", () => {
      document.querySelectorAll("[data-ac]").forEach((b) => b.classList.remove("active"));
      btn.classList.add("active");
      loadAcademic(btn.dataset.ac);
    });
  });

  $("btn-api-run").addEventListener("click", async () => {
    const method = $("api-method-select").value;
    const raw = $("api-params-input").value.trim();
    let params = {};
    if (raw) {
      try {
        params = JSON.parse(raw);
      } catch {
        $("sections-content").innerHTML = `<div class="error-box">Некорректный JSON в параметрах.</div>`;
        return;
      }
    }
    await runApiCall(method, params);
  });

  async function bootstrap() {
    await initSections();
    try {
      const status = await api("/api/auth/status");
      state.notifications = Boolean(status.notifications);
      if (status.authorized) {
        showMain(status.user);
        await loadSchedule("day");
      } else {
        showLogin();
      }
    } catch (err) {
      showLogin(err.message);
    }
  }

  bootstrap();
})();
