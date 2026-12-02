(() => {
  const tg = window.Telegram && window.Telegram.WebApp ? window.Telegram.WebApp : null;
  if (tg) {
    tg.ready();
    tg.expand();
  }

  const LABELS = {
    id: "Номер",
    date: "Дата",
    date_visit: "Дата занятия",
    date_lesson: "Дата урока",
    date_start: "Начало периода",
    date_end: "Конец периода",
    start_date: "Дата начала",
    end_date: "Дата окончания",
    date_exam: "Дата экзамена",
    exam_date: "Дата экзамена",
    pass_date: "Дата сдачи",
    date_achieve: "Дата получения",
    achieved_at: "Получено",
    created_at: "Создано",
    updated_at: "Обновлено",
    deleted_at: "Удалено",
    published_at: "Опубликовано",
    name: "Название",
    title: "Заголовок",
    theme: "Тема",
    topic: "Тема",
    lesson_theme: "Тема урока",
    lesson_topic: "Тема урока",
    subject: "Предмет",
    subject_name: "Предмет",
    name_spec: "Предмет",
    spec_name: "Специальность",
    spec: "Предмет",
    short_name_spec: "Краткое название",
    id_spec: "Код предмета",
    id_teach: "Код преподавателя",
    id_group: "Код группы",
    id_tgroups: "Код группы",
    id_stud: "Код студента",
    id_dom_zad: "Код задания",
    teacher_name: "Преподаватель",
    teach_name: "Преподаватель",
    teach_fio: "Преподаватель",
    teacher_fio: "Преподаватель",
    fio_teach: "Преподаватель",
    room_name: "Кабинет",
    room: "Кабинет",
    auditory: "Аудитория",
    lesson: "Пара",
    lesson_number: "Номер пары",
    event: "Событие",
    event_name: "Событие",
    place: "Место",
    location: "Место проведения",
    format: "Формат",
    online: "Онлайн",
    is_online: "Онлайн-занятие",
    started_at: "Начало",
    finished_at: "Конец",
    start_time: "Время начала",
    end_time: "Время окончания",
    time: "Время",
    l_start: "Начало",
    l_end: "Конец",
    points: "Баллы",
    previous_points: "Прошлый период",
    current_point: "Текущие баллы",
    current_points: "Текущие баллы",
    point_types_id: "Тип баллов",
    type_id: "Тип",
    new_gaming_point_types__id: "Тип баллов",
    point_type: "Тип баллов",
    point_name: "Название баллов",
    gaming_points: "Игровые баллы",
    mark: "Оценка",
    marks: "Оценки",
    grade: "Оценка",
    grades: "Оценки",
    mark_work: "Оценка за работу",
    mark_homework: "Оценка за ДЗ",
    mark_control: "Контрольная",
    mark_exam: "Экзамен",
    mark_lab: "Лабораторная",
    mark_test: "Тест",
    mark_practice: "Практика",
    class_work: "Работа в классе",
    home_work: "Домашняя работа",
    control_work: "Контрольная работа",
    exam: "Экзамен",
    final_mark: "Итоговая оценка",
    avg_mark: "Средний балл",
    average_mark: "Средний балл",
    average_grade: "Средний балл",
    gpa: "Средний балл",
    auto_mark: "Автооценка",
    score: "Балл",
    max_score: "Макс. балл",
    min_score: "Мин. балл",
    pass_score: "Проходной балл",
    was_present: "Присутствие",
    status_was: "Посещаемость",
    amount: "Сумма / баллы",
    sum: "Сумма",
    price: "Стоимость",
    rating: "Рейтинг",
    rank: "Место",
    status: "Статус",
    common_status: "Общий статус",
    comment: "Комментарий",
    text_comment: "Комментарий",
    homework_comment: "Комментарий к ДЗ",
    teacher_comment: "Комментарий преподавателя",
    comment_teach: "Комментарий преподавателя",
    description: "Описание",
    text: "Текст",
    message: "Сообщение",
    type: "Тип",
    value: "Значение",
    result: "Результат",
    key: "Ключ",
    code: "Код",
    ok: "Успешно",
    error: "Ошибка",
    completion_time: "Сдать до",
    creation_time: "Создано",
    overdue_time: "Просрочено",
    spent_time: "Затрачено времени",
    spent_hours: "Часы",
    spent_minutes: "Минуты",
    duration: "Длительность",
    full_name: "ФИО",
    ful_name: "ФИО",
    first_name: "Имя",
    last_name: "Фамилия",
    middle_name: "Отчество",
    username: "Логин",
    login: "Логин",
    position: "Позиция",
    studentPosition: "Позиция студента",
    student_position: "Позиция студента",
    totalCount: "Всего участников",
    total_count: "Всего",
    weekDiff: "Изменение за неделю",
    week_diff: "Изменение за неделю",
    monthDiff: "Изменение за месяц",
    month_diff: "Изменение за месяц",
    diff: "Изменение",
    count: "Количество",
    counter: "Количество",
    counter_type: "Раздел",
    total: "Всего",
    total_lessons: "Всего занятий",
    lessons_count: "Количество занятий",
    all_lessons: "Всего занятий",
    visited: "Посещено",
    visit: "Посещение",
    visits: "Посещения",
    visited_count: "Посещено занятий",
    absent: "Пропущено",
    absents: "Пропуски",
    absent_count: "Пропущено занятий",
    missed: "Пропущено",
    late: "Опоздания",
    lates: "Опоздания",
    late_count: "Количество опозданий",
    excused: "По уважительной причине",
    unexcused: "Без уважительной причины",
    present: "Присутствовал",
    percent: "Процент",
    percentage: "Процент",
    attendance_percent: "Посещаемость (%)",
    visit_percent: "Процент посещений",
    absent_percent: "Процент пропусков",
    late_percent: "Процент опозданий",
    has_rasp: "Есть расписание",
    has_material: "Есть материалы",
    email: "Email",
    phone: "Телефон",
    phones: "Телефоны",
    links: "Ссылки",
    address: "Адрес",
    city: "Город",
    city_name: "Город",
    country: "Страна",
    url: "Ссылка",
    link: "Ссылка",
    plan_url: "Учебный план",
    download_url: "Ссылка для скачивания",
    file_url: "Ссылка на файл",
    file_path: "Файл",
    filename: "Имя файла",
    tmp_file: "Временный файл",
    cover_image: "Обложка",
    stud_answer: "Ответ",
    homework_stud: "Ответ студента",
    tags: "Теги",
    group_name: "Группа",
    group: "Группа",
    groups: "Группы",
    current_group_id: "Текущая группа",
    group_status: "Статус группы",
    is_primary: "Основная",
    stream_name: "Поток",
    stream: "Поток",
    form_name: "Форма обучения",
    study_form: "Форма обучения",
    course: "Курс",
    specialty: "Специальность",
    speciality: "Специальность",
    direction: "Направление",
    age: "Возраст",
    birthday: "Дата рождения",
    date_birth: "Дата рождения",
    birth_date: "Дата рождения",
    gender: "Пол",
    sex: "Пол",
    photo: "Фото",
    photo_path: "Фото",
    avatar: "Аватар",
    image: "Изображение",
    has_not_approved_data: "Неподтверждённые данные",
    action: "Действие",
    achievements_id: "Достижение",
    achievements_name: "Достижение",
    achievement_name: "Достижение",
    translate_key: "Достижение",
    is_active: "Получено",
    achieve_points: "Награда",
    points_count: "Баллы",
    exam_name: "Экзамен",
    exam_type: "Тип экзамена",
    type_exam: "Тип экзамена",
    is_exam: "Экзамен",
    is_passed: "Сдано",
    passed: "Сдано",
    failed: "Не сдано",
    quarter: "Четверть",
    quarter_1: "1 четверть",
    quarter_2: "2 четверть",
    quarter_3: "3 четверть",
    quarter_4: "4 четверть",
    q1: "1 четверть",
    q2: "2 четверть",
    q3: "3 четверть",
    q4: "4 четверть",
    year_mark: "Годовая оценка",
    semester: "Семестр",
    term: "Период",
    period: "Период",
    study_year: "Учебный год",
    page_counters: "Счётчики страниц",
    library_count: "Библиотека",
    homework_count: "Домашние задания",
    materials: "Материалы",
    books: "Книги",
    tests: "Тесты",
    quizzes: "Квизы",
    articles: "Статьи",
    videos: "Видео",
    presentations: "Презентации",
    language: "Язык",
    lang: "Язык",
    locale: "Язык",
    timezone: "Часовой пояс",
    notifications: "Уведомления",
    mailing: "Рассылка",
    email_confirm: "Email подтверждён",
    is_email_confirm: "Email подтверждён",
    phone_confirm: "Телефон подтверждён",
    is_phone_confirm: "Телефон подтверждён",
    is_verified: "Подтверждено",
    verified: "Подтверждено",
    confirmed: "Подтверждено",
    approved: "Одобрено",
    unread: "Непрочитано",
    is_read: "Прочитано",
    is_viewed: "Просмотрено",
    is_overdue: "Просрочено",
    is_done: "Выполнено",
    done: "Выполнено",
    completed: "Завершено",
  };

  const TOKEN_RU = {
    id: "номер",
    date: "дата",
    time: "время",
    start: "начало",
    started: "начато",
    end: "конец",
    finished: "завершено",
    count: "количество",
    counter: "счётчик",
    counters: "счётчики",
    total: "всего",
    avg: "средний",
    average: "средний",
    min: "мин.",
    max: "макс.",
    mark: "оценка",
    marks: "оценки",
    grade: "оценка",
    grades: "оценки",
    point: "балл",
    points: "баллы",
    status: "статус",
    type: "тип",
    types: "типы",
    name: "название",
    title: "заголовок",
    theme: "тема",
    topic: "тема",
    subject: "предмет",
    spec: "предмет",
    specs: "предметы",
    lesson: "урок",
    lessons: "уроки",
    teacher: "преподаватель",
    teach: "преподаватель",
    student: "студент",
    stud: "студент",
    group: "группа",
    groups: "группы",
    stream: "поток",
    exam: "экзамен",
    exams: "экзамены",
    visit: "посещение",
    visits: "посещения",
    visited: "посещено",
    attendance: "посещаемость",
    absent: "пропущено",
    late: "опоздания",
    percent: "процент",
    active: "активно",
    primary: "основная",
    online: "онлайн",
    unread: "непрочитано",
    read: "прочитано",
    viewed: "просмотрено",
    created: "создано",
    updated: "обновлено",
    deleted: "удалено",
    overdue: "просрочено",
    completion: "выполнение",
    creation: "создание",
    comment: "комментарий",
    text: "текст",
    description: "описание",
    file: "файл",
    url: "ссылка",
    link: "ссылка",
    photo: "фото",
    avatar: "аватар",
    image: "изображение",
    age: "возраст",
    birthday: "дата рождения",
    city: "город",
    country: "страна",
    address: "адрес",
    phone: "телефон",
    email: "email",
    language: "язык",
    lang: "язык",
    notifications: "уведомления",
    week: "неделя",
    month: "месяц",
    year: "год",
    day: "день",
    quarter: "четверть",
    semester: "семестр",
    library: "библиотека",
    homework: "ДЗ",
    control: "контрольная",
    practice: "практика",
    quiz: "квиз",
    test: "тест",
    plan: "план",
    material: "материал",
    materials: "материалы",
    rating: "рейтинг",
    position: "позиция",
    diff: "изменение",
    rank: "место",
    score: "балл",
    has: "есть",
    num: "номер",
    number: "номер",
    code: "код",
    value: "значение",
    result: "результат",
    ok: "успешно",
    error: "ошибка",
    warning: "предупреждение",
    info: "информация",
    form: "форма",
    course: "курс",
    room: "кабинет",
    amount: "сумма",
    sum: "сумма",
    price: "стоимость",
    balance: "баланс",
    debt: "задолженность",
    paid: "оплачено",
    achievement: "достижение",
    achievements: "достижения",
    action: "действие",
    current: "текущий",
    previous: "предыдущий",
    next: "следующий",
    last: "последний",
    first: "первый",
    new: "новый",
    old: "старый",
    full: "полное",
    short: "краткое",
    user: "пользователь",
    profile: "профиль",
    settings: "настройки",
    page: "страница",
    work: "работа",
    answer: "ответ",
    spent: "затрачено",
    hours: "часы",
    minutes: "минуты",
    seconds: "секунды",
    duration: "длительность",
    passed: "сдано",
    failed: "не сдано",
    approved: "одобрено",
    confirmed: "подтверждено",
    verified: "подтверждено",
    done: "выполнено",
    completed: "завершено",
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
    achievement_first_login: "Первый вход",
    achievement_first_exam: "Первый экзамен",
  };

  const HOMEWORK_STATUS_RU = {
    0: "Просрочено",
    1: "Проверено",
    2: "На проверке",
    3: "Текущее",
    5: "Удалено",
  };

  const HOMEWORK_COUNTER_RU = {
    0: "Просроченные",
    1: "Проверенные",
    2: "На проверке",
    3: "Текущие",
    5: "Удалённые",
  };

  const PRESENCE_RU = {
    0: "Отсутствовал",
    1: "Присутствовал",
    2: "Опоздал",
    true: "Присутствовал",
    false: "Отсутствовал",
    present: "Присутствовал",
    absent: "Отсутствовал",
    late: "Опоздал",
  };

  const BOOL_LIKE_KEYS = new Set([
    "is_active",
    "has_rasp",
    "auto_mark",
    "has_material",
    "has_not_approved_data",
    "is_primary",
    "online",
    "is_online",
    "email_confirm",
    "is_email_confirm",
    "phone_confirm",
    "is_phone_confirm",
    "is_verified",
    "verified",
    "confirmed",
    "approved",
    "is_read",
    "is_viewed",
    "is_passed",
    "is_overdue",
    "is_done",
    "is_exam",
    "notifications",
    "ok",
  ]);

  const VALUE_RU = {
    yes: "Да",
    no: "Нет",
    true: "Да",
    false: "Нет",
    ok: "Успешно",
    none: "Нет",
    null: "—",
    "n/a": "—",
    unknown: "Неизвестно",
    default: "По умолчанию",
    dark: "Тёмная",
    light: "Светлая",
    system: "Системная",
    auto: "Авто",
    ru: "Русский",
    "ru-ru": "Русский",
    russian: "Русский",
    en: "Английский",
    "en-us": "Английский",
    "en-gb": "Английский",
    english: "Английский",
    uk: "Украинский",
    "uk-ua": "Украинский",
    ukrainian: "Украинский",
    kz: "Казахский",
    kk: "Казахский",
    kazakh: "Казахский",
    uz: "Узбекский",
    uzbek: "Узбекский",
    az: "Азербайджанский",
    hy: "Армянский",
    ka: "Грузинский",
    ro: "Румынский",
    de: "Немецкий",
    fr: "Французский",
    es: "Испанский",
    pt: "Португальский",
    active: "Активно",
    inactive: "Неактивно",
    pending: "На проверке",
    in_progress: "В процессе",
    "in progress": "В процессе",
    completed: "Завершено",
    complete: "Завершено",
    done: "Выполнено",
    finished: "Завершено",
    checked: "Проверено",
    approved: "Одобрено",
    rejected: "Отклонено",
    declined: "Отклонено",
    confirmed: "Подтверждено",
    verified: "Подтверждено",
    unverified: "Не подтверждено",
    overdue: "Просрочено",
    expired: "Истекло",
    deleted: "Удалено",
    removed: "Удалено",
    archived: "В архиве",
    draft: "Черновик",
    new: "Новое",
    open: "Открыто",
    closed: "Закрыто",
    passed: "Сдано",
    failed: "Не сдано",
    success: "Успешно",
    error: "Ошибка",
    warning: "Предупреждение",
    info: "Информация",
    paid: "Оплачено",
    unpaid: "Не оплачено",
    cancelled: "Отменено",
    canceled: "Отменено",
    enabled: "Включено",
    disabled: "Выключено",
    locked: "Заблокировано",
    unlocked: "Получено",
    homework: "Домашнее задание",
    home_work: "Домашняя работа",
    classwork: "Работа в классе",
    class_work: "Работа в классе",
    control: "Контрольная",
    control_work: "Контрольная работа",
    exam: "Экзамен",
    test: "Тест",
    quiz: "Квиз",
    lecture: "Лекция",
    practice: "Практика",
    lab: "Лабораторная",
    laboratory: "Лабораторная работа",
    project: "Проект",
    lesson: "Занятие",
    visit: "Посещение",
    visits: "Посещения",
    attendance: "Посещаемость",
    present: "Присутствовал",
    absent: "Отсутствовал",
    late: "Опоздал",
    excused: "По уважительной причине",
    unexcused: "Без уважительной причины",
    mark: "Оценка",
    grade: "Оценка",
    points: "Баллы",
    achievement: "Достижение",
    achievements: "Достижения",
    review: "Отзыв",
    feedback: "Обратная связь",
    login: "Вход",
    logout: "Выход",
    signal: "Обращение",
    library: "Библиотека",
    material: "Материал",
    materials: "Материалы",
    book: "Книга",
    article: "Статья",
    video: "Видео",
    presentation: "Презентация",
    online: "Онлайн",
    offline: "Офлайн",
    primary: "Основная",
    secondary: "Дополнительная",
    student: "Студент",
    teacher: "Преподаватель",
    admin: "Администратор",
    parent: "Родитель",
    male: "Мужской",
    female: "Женский",
    up: "Работает",
    down: "Недоступен",
  };

  const DEFAULT_HW_TAGS = [
    "Всё круто!",
    "Всё понятно!",
    "Скучно!(",
    "Задание слишком сложное",
    "Мне нравится",
    "Не понятно, но нужно было сделать",
    "Задание слишком простое",
  ];

  const state = {
    authorized: false,
    notifications: false,
    academicCache: null,
    translations: null,
    hwTab: "3",
    schTab: "day",
    acTab: "leaders",
    monthDate: new Date().toISOString().slice(0, 7) + "-01",
    monthSelectedDates: new Set(),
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

  function escAttr(val) {
    return escHtml(val).replace(/"/g, "&quot;");
  }

  function isImageField(key, val) {
    if (typeof val !== "string") return false;
    const trimmed = val.trim();
    if (!/^https?:\/\//i.test(trimmed) && !trimmed.startsWith("/")) return false;
    return ["photo", "photo_path", "cover_image", "avatar", "image"].includes(key);
  }

  function isExternalUrl(val) {
    return typeof val === "string" && /^https?:\/\/\S+$/i.test(val.trim());
  }

  function openDownload(url) {
    if (!url) return;
    if (tg && typeof tg.openLink === "function") {
      tg.openLink(url);
    } else {
      window.open(url, "_blank", "noopener,noreferrer");
    }
  }

  function toSnakeCase(key) {
    return String(key ?? "")
      .replace(/([a-z0-9])([A-Z])/g, "$1_$2")
      .toLowerCase();
  }

  function translateTokenList(raw) {
    const parts = toSnakeCase(raw)
      .split(/[_\s-]+/)
      .filter(Boolean);
    if (!parts.length) return "";
    let translatedCount = 0;
    const mapped = parts.map((part) => {
      if (part === "is" && parts.length > 1) return "";
      if (TOKEN_RU[part]) {
        translatedCount += 1;
        return TOKEN_RU[part];
      }
      return part;
    }).filter(Boolean);
    if (!translatedCount) return "";
    const joined = mapped.join(" ");
    return joined.charAt(0).toUpperCase() + joined.slice(1);
  }

  function labelFor(key) {
    const raw = String(key ?? "");
    if (LABELS[raw]) return LABELS[raw];
    const snake = toSnakeCase(raw);
    if (LABELS[snake]) return LABELS[snake];
    const translated = translateTokenList(raw);
    if (translated) return translated;
    return raw.replace(/_/g, " ").replace(/^\w/, (c) => c.toUpperCase());
  }

  function fmtDateValue(val) {
    if (typeof val !== "string") return null;
    const trimmed = val.trim();
    const dateOnly = trimmed.match(/^(\d{4})-(\d{2})-(\d{2})$/);
    if (dateOnly) {
      return `${dateOnly[3]}.${dateOnly[2]}.${dateOnly[1]}`;
    }
    const dateTime = trimmed.match(/^(\d{4})-(\d{2})-(\d{2})[T ](\d{2}):(\d{2})(?::\d{2})?(?:\.\d+)?(?:Z|[+-]\d{2}:?\d{2})?$/);
    if (dateTime) {
      return `${dateTime[3]}.${dateTime[2]}.${dateTime[1]} ${dateTime[4]}:${dateTime[5]}`;
    }
    return null;
  }

  function pluralRu(n, one, few, many) {
    const abs = Math.abs(Number(n)) % 100;
    const last = abs % 10;
    if (abs >= 11 && abs <= 19) return many;
    if (last === 1) return one;
    if (last >= 2 && last <= 4) return few;
    return many;
  }

  function lookupApiTranslation(key, translations) {
    if (!key || !translations) return null;
    if (Array.isArray(translations)) {
      for (const item of translations) {
        if (!item || typeof item !== "object") continue;
        const itemKey = item.key || item.code || item.translate_key || item.name;
        const itemVal = item.value ?? item.ru ?? item.translate ?? item.translation ?? item.title;
        if (itemKey === key && typeof itemVal === "string" && itemVal.trim()) {
          return stripTags(itemVal);
        }
      }
      return null;
    }
    if (typeof translations === "object") {
      if (typeof translations[key] === "string" && translations[key].trim()) {
        return stripTags(translations[key]);
      }
      for (const bucket of ["ru", "translations", "data"]) {
        const sub = translations[bucket];
        if (sub && typeof sub === "object" && typeof sub[key] === "string" && sub[key].trim()) {
          return stripTags(sub[key]);
        }
      }
    }
    return null;
  }

  function formatScalar(val, key = "", options = {}) {
    const keySnake = toSnakeCase(key);
    if (options.valueMap && options.valueMap[keySnake] && val !== null && val !== undefined) {
      const mapped = options.valueMap[keySnake][val] ?? options.valueMap[keySnake][String(val)];
      if (mapped !== undefined) return mapped;
    }
    if (keySnake === "was_present" || keySnake === "status_was") {
      const pKey = typeof val === "string" ? val.trim().toLowerCase() : val;
      if (PRESENCE_RU[pKey] !== undefined) return PRESENCE_RU[pKey];
    }
    if (BOOL_LIKE_KEYS.has(keySnake)) {
      if (val === 1 || val === "1" || val === true || val === "true") return "Да";
      if (val === 0 || val === "0" || val === false || val === "false") return "Нет";
    }
    if (typeof val === "boolean") return val ? "Да" : "Нет";
    if (val === null || val === undefined || val === "") return "—";

    const rawText = stripTags(val);
    if (!rawText) return "—";

    const formattedDate = fmtDateValue(rawText);
    if (formattedDate) return formattedDate;

    if (keySnake === "gender" || keySnake === "sex") {
      const g = rawText.toLowerCase();
      if (g === "m" || g === "male") return "Мужской";
      if (g === "f" || g === "female") return "Женский";
    }

    if (["translate_key", "achievements_name", "achievement_name"].includes(keySnake)) {
      return findTranslation(rawText, state.translations);
    }

    const fromApiTrans = lookupApiTranslation(rawText, state.translations);
    if (fromApiTrans) return fromApiTrans;

    const lower = rawText.toLowerCase();
    if (ACHIEVEMENT_RU[rawText]) return ACHIEVEMENT_RU[rawText];
    if (ACHIEVEMENT_RU[lower]) return ACHIEVEMENT_RU[lower];
    if (VALUE_RU[lower]) return VALUE_RU[lower];

    if (/^[a-z][a-z0-9_]*_[a-z0-9_]+$/i.test(rawText)) {
      const cleaned = rawText.replace(/^achievement_|^point_type_/i, "");
      const tokenText = translateTokenList(cleaned);
      if (tokenText) return tokenText;
    }

    return rawText.length > 220 ? rawText.slice(0, 217) + "…" : rawText;
  }

  function renderKvRows(obj, skipKeys = [], options = {}) {
    const rows = [];
    for (const [k, v] of Object.entries(obj || {})) {
      if (skipKeys.includes(k)) continue;
      if (v === null || v === undefined || v === "" || (Array.isArray(v) && v.length === 0)) continue;
      if (isImageField(k, v)) {
        rows.push(
          `<div class="kv-row"><span class="kv-key">${escHtml(labelFor(k))}</span><span class="kv-val"><img class="inline-photo" src="${escAttr(v)}" alt="Фото" loading="lazy" /></span></div>`
        );
        continue;
      }
      if (isExternalUrl(v)) {
        const linkText = k === "plan_url" ? "Открыть учебный план" : "Открыть ссылку";
        rows.push(
          `<div class="kv-row"><span class="kv-key">${escHtml(labelFor(k))}</span><span class="kv-val"><a class="inline-link" href="${escAttr(v.trim())}" target="_blank" rel="noopener noreferrer">${linkText}</a></span></div>`
        );
        continue;
      }
      if (typeof v === "object") {
        let sub = "";
        if (Array.isArray(v)) {
          const allPrimitive = v.every((item) => item === null || typeof item !== "object");
          sub = allPrimitive
            ? v.slice(0, 10).map((item) => formatScalar(item, k, options)).join(", ") + (v.length > 10 ? ` (+${v.length - 10})` : "")
            : `Количество: ${v.length}`;
        } else {
          sub = Object.entries(v)
            .filter(([, sv]) => sv !== null && sv !== undefined && sv !== "")
            .slice(0, 4)
            .map(([sk, sv]) => `${labelFor(sk)}: ${formatScalar(sv, sk, options)}`)
            .join(" · ");
        }
        if (sub) {
          rows.push(`<div class="kv-row"><span class="kv-key">${escHtml(labelFor(k))}</span><span class="kv-val">${escHtml(sub)}</span></div>`);
        }
      } else {
        rows.push(`<div class="kv-row"><span class="kv-key">${escHtml(labelFor(k))}</span><span class="kv-val">${escHtml(formatScalar(v, k, options))}</span></div>`);
      }
    }
    return rows.join("");
  }

  function renderDataCards(title, data, skipKeys = [], options = {}) {
    if (data === null || data === undefined || (Array.isArray(data) && data.length === 0)) {
      return `<div class="card"><h3>${escHtml(title)}</h3><p class="muted">Нет данных.</p></div>`;
    }
    if (Array.isArray(data)) {
      const slice = data.slice(0, 30);
      const cards = slice
        .map((item, idx) => {
          if (item && typeof item === "object") {
            const inner = renderKvRows(item, skipKeys, options);
            return inner ? `<div class="card">${inner}</div>` : "";
          }
          return `<div class="card">${idx + 1}. ${escHtml(formatScalar(item, "", options))}</div>`;
        })
        .filter(Boolean)
        .join("");
      const more = data.length > 30 ? `<p class="muted">Показаны первые 30 из ${data.length}</p>` : "";
      return `<div class="card"><h3>${escHtml(title)} (${data.length})</h3></div>${cards}${more}`;
    }
    if (typeof data === "object") {
      return `<div class="card"><h3>${escHtml(title)}</h3>${renderKvRows(data, skipKeys, options) || '<p class="muted">Нет данных.</p>'}</div>`;
    }
    if (isExternalUrl(data)) {
      const linkText = title === "Учебный план" ? "Открыть учебный план" : "Открыть ссылку";
      return `<div class="card"><h3>${escHtml(title)}</h3><p><a class="inline-link" href="${escAttr(data.trim())}" target="_blank" rel="noopener noreferrer">${linkText}</a></p></div>`;
    }
    return `<div class="card"><h3>${escHtml(title)}</h3><p>${escHtml(formatScalar(data, "", options))}</p></div>`;
  }

  async function api(path, options = {}) {
    const headers = { ...(options.headers || {}) };
    if (tg && tg.initData) {
      headers["X-Telegram-Init-Data"] = tg.initData;
    }
    if (options.body && !(options.body instanceof FormData) && !headers["Content-Type"]) {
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
      $("login-error").textContent ="На сайте ведутся технические работы. Сервис временно недоступен - скоро всё вернём в строй. Попробуйте зайти позже. ";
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
  const WEEKDAYS_LOWER = [
    "понедельник",
    "вторник",
    "среда",
    "четверг",
    "пятница",
    "суббота",
    "воскресенье",
  ];
  const WEEKDAYS_SHORT = ["пн", "вт", "ср", "чт", "пт", "сб", "вс"];

  function fmtDateRu(isoStr) {
    const [y, m, d] = isoStr.split("-");
    return `${d}.${m}.${y}`;
  }

  function addDaysIso(isoStr, days) {
    const [y, m, d] = isoStr.split("-").map(Number);
    const dt = new Date(Date.UTC(y, m - 1, d + days));
    return dt.toISOString().slice(0, 10);
  }

  function renderWeekFaq(dateStart, items) {
    const dayIsos = Array.from({ length: 7 }, (_, i) => addDaysIso(dateStart, i));
    const byDate = new Map();
    for (const item of items || []) {
      const d = String(item.date || "").slice(0, 10);
      if (!d) continue;
      if (!byDate.has(d)) byDate.set(d, []);
      byDate.get(d).push(item);
    }
    for (const list of byDate.values()) {
      list.sort((a, b) => (a.lesson || 0) - (b.lesson || 0));
    }

    const todayIso = new Date().toISOString().slice(0, 10);

    const faqItems = dayIsos
      .map((iso, idx) => {
        const dayLessons = byDate.get(iso) || [];
        const isOpen = iso === todayIso;
        const countText = dayLessons.length
          ? `${dayLessons.length} ${pluralRu(dayLessons.length, "пара", "пары", "пар")}`
          : "нет пар";
        const bodyHtml = dayLessons.length
          ? dayLessons
              .map(
                (it) => `
                <div class="faq-lesson">
                  <div class="lesson-head">
                    <span class="badge">${escHtml(it.lesson)} пара</span>
                    <span class="muted" style="margin:0">🕒 ${escHtml(it.started_at || "")}–${escHtml(it.finished_at || "")}</span>
                  </div>
                  <div class="week-lesson-subj">${escHtml(it.subject_name || "—")}</div>
                  <div class="week-lesson-meta">🏫 ${escHtml(it.room_name || "—")} · 👨‍🏫 ${escHtml(it.teacher_name || "—")}</div>
                </div>`
              )
              .join("")
          : `<div class="muted" style="margin:0">Занятий нет — выходной.</div>`;

        return `
          <div class="faq-item">
            <button type="button" class="faq-btn${isOpen ? " active" : ""}" data-faq-toggle="${idx}">
              <span>${WEEKDAYS_LOWER[idx]} · ${fmtDateRu(iso)}</span>
              <span class="faq-btn-meta">${countText} <span class="faq-arrow">${isOpen ? "▴" : "▾"}</span></span>
            </button>
            <div class="faq-panel${isOpen ? "" : " hidden"}">${bodyHtml}</div>
          </div>`;
      })
      .join("");

    return `
      <div class="card">
        <h3>Расписание на неделю (${fmtDateRu(dayIsos[0])} — ${fmtDateRu(dayIsos[6])})</h3>
        <div class="faq-list">${faqItems}</div>
      </div>`;
  }

  function attachWeekFaqHandlers(container) {
    const items = Array.from(container.querySelectorAll(".faq-item"));
    items.forEach((item) => {
      const btn = item.querySelector(".faq-btn");
      const panel = item.querySelector(".faq-panel");
      const arrow = item.querySelector(".faq-arrow");
      btn.addEventListener("click", () => {
        const wasOpen = !panel.classList.contains("hidden");
        items.forEach((other) => {
          other.querySelector(".faq-panel").classList.add("hidden");
          other.querySelector(".faq-btn").classList.remove("active");
          other.querySelector(".faq-arrow").textContent = "▾";
        });
        if (!wasOpen) {
          panel.classList.remove("hidden");
          btn.classList.add("active");
          arrow.textContent = "▴";
        }
      });
    });
  }

  const MONTHS_UPPER = [
    "ЯНВАРЬ",
    "ФЕВРАЛЬ",
    "МАРТ",
    "АПРЕЛЬ",
    "МАЙ",
    "ИЮНЬ",
    "ИЮЛЬ",
    "АВГУСТ",
    "СЕНТЯБРЬ",
    "ОКТЯБРЬ",
    "НОЯБРЬ",
    "ДЕКАБРЬ",
  ];

  const CAL_ICON_SVG = `<svg class="cal-icon" viewBox="0 0 16 16" fill="none" aria-hidden="true"><rect x="1.5" y="2.5" width="11" height="10" rx="1.6" stroke="currentColor" stroke-width="1.4"/><path d="M1.5 5.8h11M4.5 1.3v2.2M9.5 1.3v2.2" stroke="currentColor" stroke-width="1.4" stroke-linecap="round"/><circle cx="11.5" cy="11.5" r="3" fill="#35bfe0" stroke="currentColor" stroke-width="1.3"/><path d="M11.5 10.2v1.4l.9.6" stroke="currentColor" stroke-width="1.2" stroke-linecap="round"/></svg>`;

  function shiftMonthIso(isoStr, deltaMonths) {
    const [y, m] = (isoStr || new Date().toISOString().slice(0, 10)).split("-").map(Number);
    const dt = new Date(Date.UTC(y, m - 1 + deltaMonths, 1));
    return dt.toISOString().slice(0, 10);
  }

  function renderSelectedDayCard(iso, dayList) {
    const [yy, mm, dd] = iso.split("-").map(Number);
    const wdIdx = (new Date(Date.UTC(yy, mm - 1, dd)).getUTCDay() + 6) % 7;
    const countText = dayList.length
      ? `${dayList.length} ${pluralRu(dayList.length, "пара", "пары", "пар")}`
      : "выходной";
    const bodyHtml = dayList.length
      ? dayList
          .map(
            (it) => `
            <div class="faq-lesson">
              <div class="lesson-head">
                <span class="badge">${escHtml(it.lesson)} пара</span>
                <span class="muted" style="margin:0">🕒 ${escHtml(it.started_at || "")}–${escHtml(it.finished_at || "")}</span>
              </div>
              <div class="week-lesson-subj">${escHtml(it.subject_name || "—")}</div>
              <div class="week-lesson-meta">🏫 ${escHtml(it.room_name || "—")} · 👨‍🏫 ${escHtml(it.teacher_name || "—")}</div>
            </div>`
          )
          .join("")
      : `<div class="muted" style="margin:0">Занятий нет — выходной.</div>`;

    return `
      <div class="card month-day-card" data-month-day-card="${escAttr(iso)}">
        <div class="lesson-head" style="margin-bottom:8px">
          <strong style="text-transform:capitalize">${escHtml(WEEKDAYS_LOWER[wdIdx])} · ${escHtml(fmtDateRu(iso))}</strong>
          <span class="badge">${escHtml(countText)}</span>
        </div>
        <div class="month-day-lessons">${bodyHtml}</div>
      </div>`;
  }

  function renderMonthSelectedContainer(container, byDate) {
    const selectedContainer = container.querySelector("#month-selected-list");
    if (!selectedContainer) return;
    if (!state.monthSelectedDates.size) {
      selectedContainer.innerHTML = `<div class="card"><p class="muted" style="margin:0">Нажмите на день в календаре, чтобы посмотреть расписание.</p></div>`;
      return;
    }
    const cardsHtml = Array.from(state.monthSelectedDates)
      .map((iso) => renderSelectedDayCard(iso, byDate.get(iso) || []))
      .join("");
    selectedContainer.innerHTML = cardsHtml;
  }

  function renderMonthGrid(refDateIso, items) {
    const [y, m] = (refDateIso || new Date().toISOString().slice(0, 10)).split("-").map(Number);
    const monthPrefix = `${y}-${String(m).padStart(2, "0")}-`;
    for (const selectedIso of Array.from(state.monthSelectedDates)) {
      if (!selectedIso.startsWith(monthPrefix)) {
        state.monthSelectedDates.delete(selectedIso);
      }
    }

    const firstDay = new Date(Date.UTC(y, m - 1, 1));
    const daysInMonth = new Date(Date.UTC(y, m, 0)).getUTCDate();
    const startPad = (firstDay.getUTCDay() + 6) % 7;
    const todayIso = new Date().toISOString().slice(0, 10);

    const byDate = new Map();
    for (const item of items || []) {
      const d = String(item.date || "").slice(0, 10);
      if (!d) continue;
      if (!byDate.has(d)) byDate.set(d, []);
      byDate.get(d).push(item);
    }
    for (const list of byDate.values()) {
      list.sort((a, b) => (a.lesson || 0) - (b.lesson || 0));
    }

    const headCells = WEEKDAYS_SHORT
      .map((name) => `<div class="cal-head-cell">${name}</div>`)
      .join("");

    const cells = [];
    for (let i = 0; i < startPad; i++) {
      cells.push(`<div class="cal-cell empty" aria-hidden="true"></div>`);
    }
    for (let day = 1; day <= daysInMonth; day++) {
      const iso = `${y}-${String(m).padStart(2, "0")}-${String(day).padStart(2, "0")}`;
      const dayList = byDate.get(iso) || [];
      const hasLessons = dayList.length > 0;
      const isSelected = state.monthSelectedDates.has(iso);
      const isToday = iso === todayIso;
      const cls = [
        "cal-day",
        hasLessons ? "has-lessons" : "no-lessons",
        isSelected ? "selected" : "",
        isToday ? "today" : "",
      ]
        .filter(Boolean)
        .join(" ");

      cells.push(
        `<button type="button" class="${cls}" data-cal-day="${escAttr(iso)}" aria-pressed="${isSelected ? "true" : "false"}">` +
          `<span>${day}</span>` +
          `${hasLessons ? CAL_ICON_SVG : ""}` +
        `</button>`
      );
    }
    while (cells.length % 7 !== 0) {
      cells.push(`<div class="cal-cell empty" aria-hidden="true"></div>`);
    }

    const html = `
      <div class="card cal-card">
        <div class="cal-nav">
          <button type="button" class="cal-nav-btn" data-cal-nav="-1" aria-label="Предыдущий месяц">‹</button>
          <div class="cal-nav-title">${MONTHS_UPPER[m - 1]} ${y}</div>
          <button type="button" class="cal-nav-btn" data-cal-nav="1" aria-label="Следующий месяц">›</button>
        </div>
        <div class="cal-grid cal-weekdays">${headCells}</div>
        <div class="cal-grid cal-days">${cells.join("")}</div>
      </div>
      <div id="month-selected-list" class="month-selected-list"></div>`;

    return { html, byDate, refIso: `${y}-${String(m).padStart(2, "0")}-01` };
  }

  function attachMonthGridHandlers(container, byDate, refIso) {
    renderMonthSelectedContainer(container, byDate);

    container.querySelectorAll("[data-cal-day]").forEach((btn) => {
      btn.addEventListener("click", () => {
        const iso = btn.dataset.calDay;
        if (!iso) return;
        if (state.monthSelectedDates.has(iso)) {
          state.monthSelectedDates.delete(iso);
          btn.classList.remove("selected");
          btn.setAttribute("aria-pressed", "false");
        } else {
          state.monthSelectedDates.add(iso);
          btn.classList.add("selected");
          btn.setAttribute("aria-pressed", "true");
        }
        renderMonthSelectedContainer(container, byDate);
      });
    });

    container.querySelectorAll("[data-cal-nav]").forEach((btn) => {
      btn.addEventListener("click", () => {
        const delta = Number(btn.dataset.calNav || 0);
        state.monthDate = shiftMonthIso(refIso, delta);
        state.monthSelectedDates.clear();
        loadSchedule("month");
      });
    });
  }

  let schRequestSeq = 0;
  async function loadSchedule(mode = state.schTab) {
    state.schTab = mode;
    const reqId = ++schRequestSeq;
    const box = $("schedule-content");
    box.innerHTML = `<div class="card"><p class="muted">Загрузка расписания...</p></div>`;
    let url = `/api/schedule?mode=${encodeURIComponent(mode)}`;
    if (mode === "month") {
      url += `&date=${encodeURIComponent(state.monthDate)}`;
    } else if (mode === "range") {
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
      if (reqId !== schRequestSeq) return;
      const items = res.items || [];
      if (mode === "week") {
        box.innerHTML = renderWeekFaq(res.date_start, items);
        attachWeekFaqHandlers(box);
        return;
      }
      if (mode === "month") {
        const rendered = renderMonthGrid(res.date || state.monthDate, items);
        box.innerHTML = rendered.html;
        attachMonthGridHandlers(box, rendered.byDate, rendered.refIso);
        return;
      }
      if (mode === "events") {
        box.innerHTML = renderDataCards("События месяца", items);
        return;
      }
      if (mode === "range") {
        box.innerHTML = renderDataCards("Расписание за период", items);
        return;
      }
      if (!Array.isArray(items) || items.length === 0) {
        box.innerHTML = `<div class="card"><h3>Занятий нет</h3><p class="muted">На выбранный день пар не найдено.</p></div>`;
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
            ${item.date ? `<div class="kv-row"><span class="kv-key">Дата</span><span class="kv-val">${escHtml(fmtDateValue(item.date) || item.date)}</span></div>` : ""}
          </div>`
        )
        .join("");
    } catch (err) {
      if (reqId !== schRequestSeq) return;
      box.innerHTML = `<div class="error-box">${escHtml(err.message)}</div>`;
    }
  }

  // --- Домашки ---
  let hwRequestSeq = 0;
  async function loadHomework(status = state.hwTab) {
    state.hwTab = String(status);
    const reqId = ++hwRequestSeq;
    const box = $("homework-content");
    box.innerHTML = `<div class="card"><p class="muted">Загрузка заданий...</p></div>`;
    try {
      const data = await api(`/api/homework?status=${encodeURIComponent(state.hwTab)}`);
      if (reqId !== hwRequestSeq) return;
      const items = data.items || [];
      if (!items.length) {
        box.innerHTML = `<div class="card"><h3>Заданий нет</h3><p class="muted">В этой вкладке домашних заданий не найдено.</p></div>`;
        return;
      }
      box.innerHTML =
        `<div class="muted" style="margin-bottom:8px">Найдено заданий: ${items.length}</div>` +
        items
          .map(
            (hw) => `
          <div class="card">
            <div class="lesson-head">
              <span class="badge">${escHtml(hw.name_spec)}</span>
              <span class="muted">до ${escHtml(fmtDateValue(hw.completion_time) || hw.completion_time)}</span>
            </div>
            <h3>${escHtml(hw.theme)}</h3>
            <div class="kv-row"><span class="kv-key">Преподаватель</span><span class="kv-val">${escHtml(hw.fio_teach)}</span></div>
            ${hw.homework_stud && hw.homework_stud.mark !== null ? `<div class="kv-row"><span class="kv-key">Оценка</span><span class="kv-val">${escHtml(hw.homework_stud.mark)}</span></div>` : ""}
            <div class="row-gap" style="margin-top:10px">
              <button class="btn small primary" data-hw-open="${hw.id}" type="button">Подробнее / Сдать</button>
              ${hw.file_path ? `<button class="btn small" data-hw-dl="${escAttr(hw.file_path)}" type="button">📥 Скачать ДЗ</button>` : ""}
            </div>
          </div>`
          )
          .join("");

      box.querySelectorAll("[data-hw-open]").forEach((btn) => {
        btn.addEventListener("click", () => openHomeworkModal(btn.dataset.hwOpen));
      });
      box.querySelectorAll("[data-hw-dl]").forEach((btn) => {
        btn.addEventListener("click", () => openDownload(btn.dataset.hwDl));
      });
    } catch (err) {
      if (reqId !== hwRequestSeq) return;
      box.innerHTML = `<div class="error-box">${escHtml(err.message)}</div>`;
    }
  }

  async function openHomeworkModal(hwId) {
    openModal("Загрузка домашнего задания", `<p class="muted">Загрузка...</p>`);
    try {
      const res = await api(`/api/homework/${hwId}?status=${encodeURIComponent(state.hwTab)}`);
      const hw = res.info || {};
      const apiTags = Array.isArray(res.tags)
        ? res.tags
            .map((t) => {
              const raw = typeof t === "string" ? t : t.name || t.title || t.translate_key || "";
              if (!raw) return null;
              return { value: raw, label: findTranslation(raw, state.translations) };
            })
            .filter(Boolean)
        : [];
      const tagList = apiTags.length
        ? apiTags
        : DEFAULT_HW_TAGS.map((t) => ({ value: t, label: t }));
      let selectedFile = null;
      let selectedMark = 0;
      const selectedTags = new Set();

      $("modal-title").textContent = hw.name_spec ? `${hw.name_spec} · ДЗ #${hwId}` : `ДЗ #${hwId}`;
      $("modal-body").innerHTML = `
        <div class="card">
          <h3>${escHtml(hw.theme || "Домашнее задание")}</h3>
          ${renderKvRows(
            {
              fio_teach: hw.fio_teach,
              completion_time: hw.completion_time,
              comment: hw.comment,
              has_material: res.has_material,
            },
            [],
            { valueMap: { status: HOMEWORK_STATUS_RU, common_status: HOMEWORK_STATUS_RU } }
          )}
          <div class="row-gap" style="margin-top:10px">
            ${hw.file_path ? `<button id="btn-dl-task" class="btn small primary" type="button">📥 Скачать задание</button>` : ""}
            ${hw.homework_stud && hw.homework_stud.file_path ? `<button id="btn-dl-stud" class="btn small" type="button">📥 Скачать мой файл</button>` : ""}
          </div>
        </div>

        <form id="hw-submit-form" class="form">
          <div id="hw-dropzone" class="dropzone">
            <div><strong>📤 Прикрепить файл</strong></div>
            <div class="dropzone-hint">Рекомендуется загружать файлы в архиве. Файлы в формате .txt и .csv не допускаются</div>
            <div id="hw-file-name" class="muted" style="margin-top:6px;margin-bottom:0">Файл не выбран — нажмите здесь</div>
            <input id="hw-file-input" type="file" class="hidden" />
          </div>

          <label class="field">
            <span>Текстовый ответ</span>
            <textarea id="hw-answer" maxlength="1024" placeholder="Здесь вы можете написать ваш текстовый ответ"></textarea>
            <div id="hw-char-counter" class="char-counter">0 / 500</div>
          </label>

          <div class="card" style="margin-bottom:0">
            <div style="font-weight:600;margin-bottom:4px">Потрачено времени на выполнение ДЗ</div>
            <div class="row-gap" style="justify-content:space-between">
              <span class="muted" style="margin:0">Часы и минуты</span>
              <div class="time-pair">
                <input id="hw-hours" type="number" min="0" max="99" value="00" />
                <span>:</span>
                <input id="hw-minutes" type="number" min="0" max="59" value="00" />
              </div>
            </div>
          </div>

          <div class="card" style="margin-bottom:0">
            <div style="font-weight:600;text-align:center">Оцените, насколько знания, полученные на уроке, были достаточными</div>
            <div id="hw-stars" class="star-row">
              ${[1, 2, 3, 4, 5].map((n) => `<button type="button" class="star-btn" data-star="${n}">★</button>`).join("")}
            </div>
            <div id="hw-tags" class="chip-grid" style="justify-content:center">
              ${tagList.map((t) => `<button type="button" class="tag-chip" data-tag="${escAttr(t.value)}">${escHtml(t.label)}</button>`).join("")}
            </div>
          </div>

          <label class="check-row">
            <input id="hw-want-comment" type="checkbox" />
            <span>Хочу оставить комментарий</span>
          </label>
          <input id="hw-rate-comment" type="text" class="hidden" placeholder="Комментарий к оценке урока..." />

          <div id="hw-modal-msg" class="muted"></div>
          <div class="row-gap" style="justify-content:space-between">
            <button id="hw-delete-btn" class="btn danger small" type="button">Удалить</button>
            <div class="row-gap">
              <button id="hw-cancel-btn" class="btn small" type="button">Отмена</button>
              <button id="hw-send-btn" class="btn primary small" type="submit">Отправить</button>
            </div>
          </div>
        </form>
      `;

      if ($("btn-dl-task")) {
        $("btn-dl-task").addEventListener("click", () => openDownload(hw.file_path));
      }
      if ($("btn-dl-stud")) {
        $("btn-dl-stud").addEventListener("click", () => openDownload(hw.homework_stud.file_path));
      }

      $("hw-cancel-btn").addEventListener("click", closeModal);

      const dropzone = $("hw-dropzone");
      const fileInput = $("hw-file-input");
      const setFile = (f) => {
        if (!f) return;
        const lower = f.name.toLowerCase();
        if (lower.endsWith(".txt") || lower.endsWith(".csv")) {
          $("hw-modal-msg").textContent = "❌ Файлы .txt и .csv не допускаются.";
          return;
        }
        selectedFile = f;
        $("hw-file-name").textContent = `📎 ${f.name}`;
      };
      dropzone.addEventListener("click", () => fileInput.click());
      dropzone.addEventListener("dragover", (e) => e.preventDefault());
      dropzone.addEventListener("drop", (e) => {
        e.preventDefault();
        if (e.dataTransfer.files && e.dataTransfer.files[0]) setFile(e.dataTransfer.files[0]);
      });
      fileInput.addEventListener("change", () => {
        if (fileInput.files && fileInput.files[0]) setFile(fileInput.files[0]);
      });

      $("hw-answer").addEventListener("input", () => {
        $("hw-char-counter").textContent = `${$("hw-answer").value.length} / 500`;
      });

      $("hw-stars").querySelectorAll("[data-star]").forEach((btn) => {
        btn.addEventListener("click", () => {
          selectedMark = Number(btn.dataset.star);
          $("hw-stars").querySelectorAll("[data-star]").forEach((b) => {
            b.classList.toggle("active", Number(b.dataset.star) <= selectedMark);
          });
        });
      });

      $("hw-tags").querySelectorAll("[data-tag]").forEach((btn) => {
        btn.addEventListener("click", () => {
          const t = btn.dataset.tag;
          if (selectedTags.has(t)) selectedTags.delete(t);
          else selectedTags.add(t);
          btn.classList.toggle("active");
        });
      });

      $("hw-want-comment").addEventListener("change", () => {
        $("hw-rate-comment").classList.toggle("hidden", !$("hw-want-comment").checked);
      });

      $("hw-submit-form").addEventListener("submit", async (e) => {
        e.preventDefault();
        $("hw-send-btn").disabled = true;
        $("hw-modal-msg").textContent = "Отправка...";
        try {
          const fd = new FormData();
          fd.append("id", String(hwId));
          fd.append("answer_text", $("hw-answer").value);
          fd.append("spent_hours", String($("hw-hours").value || "00").padStart(2, "0"));
          fd.append("spent_minutes", String($("hw-minutes").value || "00").padStart(2, "0"));
          if (selectedFile) {
            fd.append("file", selectedFile);
          }

          await api("/api/homework/submit", { method: "POST", body: fd });

          if (selectedMark > 0) {
            await api("/api/homework/rate", {
              method: "POST",
              body: JSON.stringify({
                id_dom_zad: Number(hwId),
                mark: selectedMark,
                comment: $("hw-want-comment").checked ? $("hw-rate-comment").value : "",
                tags: Array.from(selectedTags),
              }),
            });
          }

          $("hw-modal-msg").textContent = "✅ Домашнее задание отправлено!";
          await loadHomework(state.hwTab);
        } catch (err) {
          $("hw-modal-msg").textContent = "❌ " + err.message;
        } finally {
          $("hw-send-btn").disabled = false;
        }
      });

      $("hw-delete-btn").addEventListener("click", async () => {
        try {
          await api("/api/homework/delete", {
            method: "POST",
            body: JSON.stringify({ id: Number(hwId) }),
          });
          $("hw-modal-msg").textContent = "🗑 Ответ/черновик удалён.";
          await loadHomework(state.hwTab);
        } catch (err) {
          $("hw-modal-msg").textContent = "❌ " + err.message;
        }
      });
    } catch (err) {
      $("modal-body").innerHTML = `<div class="error-box">${escHtml(err.message)}</div>`;
    }
  }

  function renderLeaders(title, entries) {
    if (!Array.isArray(entries) || entries.length === 0) {
      return `<div class="card"><h3>${escHtml(title)}</h3><p class="muted">Список пуст.</p></div>`;
    }
    const rows = entries
      .slice(0, 20)
      .map((entry) => {
        const avatar = entry.photo_path
          ? `<img class="avatar-sm" src="${escAttr(entry.photo_path)}" alt="" loading="lazy" />`
          : "";
        return `
          <div class="leader-row">
            <div class="leader-left">
              <span class="badge">#${escHtml(entry.position)}</span>
              ${avatar}
              <span>${escHtml(entry.full_name || "Студент")}</span>
            </div>
            <strong>🪙 ${escHtml(entry.amount ?? 0)}</strong>
          </div>`;
      })
      .join("");
    return `<div class="card"><h3>${escHtml(title)}</h3>${rows}</div>`;
  }

  // --- Учёба / Рейтинг / Метрики ---
  let acRequestSeq = 0;
  async function loadAcademic(sub = state.acTab, force = false) {
    state.acTab = sub;
    const reqId = ++acRequestSeq;
    const box = $("academic-content");
    if (!state.academicCache || force) {
      box.innerHTML = `<div class="card"><p class="muted">Загрузка аналитики...</p></div>`;
      try {
        state.academicCache = await api("/api/academic");
      } catch (err) {
        if (reqId !== acRequestSeq) return;
        box.innerHTML = `<div class="error-box">${escHtml(err.message)}</div>`;
        return;
      }
    }
    if (reqId !== acRequestSeq) return;
    const d = state.academicCache;
    if (sub === "leaders") {
      box.innerHTML =
        renderLeaders("🏆 Лидеры группы", d.group_leaders) +
        renderLeaders("🏆 Лидеры потока", d.stream_leaders);
    } else if (sub === "exams") {
      box.innerHTML =
        renderDataCards("Предстоящие экзамены", d.future_exams, ["id", "id_spec", "id_teach"]) +
        renderDataCards("Экзамены студента", d.student_exams, ["id", "id_spec"]);
    } else if (sub === "visits") {
      box.innerHTML =
        renderDataCards("Посещения и оценки", d.student_visits, ["id", "id_spec", "id_teach"]) +
        renderDataCards("Статистика посещаемости", d.attendance_statistic);
    } else if (sub === "metrics") {
      box.innerHTML =
        renderDataCards("Средний балл", d.average_grade, ["has_rasp"]) +
        renderDataCards("Посещаемость по датам", d.attendance, ["has_rasp"]) +
        renderDataCards("График прогресса", d.progress_chart, ["has_rasp"]) +
        renderDataCards("Активность и достижения", d.activity, ["point_types_id", "achievements_id"]);
    } else {
      box.innerHTML =
        renderDataCards("Академическая успеваемость", d.academic_performance) +
        renderDataCards("Четвертные оценки", d.quarterly_grades) +
        renderDataCards("Учебный план", d.plan_url) +
        renderDataCards("Счётчики страниц", d.page_counters) +
        renderDataCards("Материалы библиотеки", d.library_count) +
        renderDataCards("Счётчики домашних заданий", d.homework_count, [], {
          valueMap: { counter_type: HOMEWORK_COUNTER_RU },
        });
    }
  }

  function findTranslation(key, translations = state.translations) {
    if (!key) return "Достижение";
    const text = stripTags(key);
    if (!text) return "Достижение";
    const fromApi = lookupApiTranslation(text, translations);
    if (fromApi) return fromApi;
    const lower = text.toLowerCase();
    if (ACHIEVEMENT_RU[text]) return ACHIEVEMENT_RU[text];
    if (ACHIEVEMENT_RU[lower]) return ACHIEVEMENT_RU[lower];
    if (VALUE_RU[lower]) return VALUE_RU[lower];
    if (/^[a-z][a-z0-9_]*_[a-z0-9_]+$/i.test(text)) {
      const cleaned = text.replace(/^achievement_|^point_type_/i, "");
      const translated = translateTokenList(cleaned);
      if (translated) return translated;
      return cleaned.replace(/_/g, " ").replace(/^\w/, (c) => c.toUpperCase());
    }
    return text;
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
        const key = a.achievements_name || a.achievement_name || a.translate_key || a.name || a.title || "";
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
      state.translations = p.translations || null;
      const info = p.info || {};
      const coins = (info.gaming_points || []).reduce((acc, x) => acc + (x.points || 0), 0);
      const photoUrl = info.photo || (p.settings && p.settings.photo_path) || "";
      const birthdayText = fmtDateValue(info.birthday) || info.birthday;

      box.innerHTML = `
        <div class="card">
          <div class="profile-head">
            ${photoUrl ? `<img class="avatar" src="${escAttr(photoUrl)}" alt="Фото студента" />` : ""}
            <div>
              <h3 style="margin-bottom:2px">${escHtml(info.full_name || "Студент")}</h3>
              <div class="muted" style="margin:0">${escHtml(info.group_name)} · ${escHtml(info.stream_name)}</div>
            </div>
          </div>
          <div class="kv-row"><span class="kv-key">Возраст</span><span class="kv-val">${escHtml(info.age)} (${escHtml(birthdayText)})</span></div>
          <div class="kv-row"><span class="kv-key">Топкоины / баллы</span><span class="kv-val">${coins}</span></div>
          ${p.group_points ? `<div class="kv-row"><span class="kv-key">Место в группе</span><span class="kv-val">#${escHtml(p.group_points.studentPosition)}</span></div>` : ""}
          ${p.stream_points ? `<div class="kv-row"><span class="kv-key">Место в потоке</span><span class="kv-val">#${escHtml(p.stream_points.studentPosition)}</span></div>` : ""}
        </div>
        ${renderAchievements(p.achievements, p.translations)}
        ${renderDataCards("Настройки профиля", p.settings, ["photo_path", "id"])}
        ${renderDataCards("Специальности группы", p.group_specs, ["id", "id_spec"])}
      `;
    } catch (err) {
      box.innerHTML = `<div class="error-box">${escHtml(err.message)}</div>`;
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
    state.translations = null;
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

  function setActivePill(selector, attrName, value) {
    let activeBtn = null;
    document.querySelectorAll(selector).forEach((btn) => {
      const isMatch = btn.dataset[attrName] === value;
      btn.classList.toggle("active", isMatch);
      if (isMatch) activeBtn = btn;
    });
    if (activeBtn && typeof activeBtn.scrollIntoView === "function") {
      activeBtn.scrollIntoView({ behavior: "smooth", inline: "center", block: "nearest" });
    }
  }

  function selectScheduleTab(mode) {
    setActivePill("[data-sch]", "sch", mode);
    $("schedule-range-box").classList.toggle("hidden", mode !== "range");
    loadSchedule(mode);
  }

  function selectHomeworkTab(status) {
    const val = String(status);
    setActivePill("[data-hw]", "hw", val);
    loadHomework(val);
  }

  function selectAcademicTab(sub) {
    setActivePill("[data-ac]", "ac", sub);
    loadAcademic(sub);
  }

  function resetSwipeVisuals() {
    document.querySelectorAll(".swipe-area").forEach((el) => {
      el.style.transition = "";
      el.style.transform = "";
      el.style.opacity = "";
    });
  }

  function attachSectionSwipe() {
    const appRoot = $("app") || document.body;
    const mainView = $("main-view");
    if (!mainView) return;

    const SECTIONS = {
      "tab-schedule": {
        swipeId: "schedule-swipe",
        selector: "[data-sch]",
        getValue: (btn) => btn.dataset.sch,
        getCurrent: () => state.schTab,
        select: selectScheduleTab,
      },
      "tab-homework": {
        swipeId: "homework-swipe",
        selector: "[data-hw]",
        getValue: (btn) => btn.dataset.hw,
        getCurrent: () => state.hwTab,
        select: selectHomeworkTab,
      },
      "tab-academic": {
        swipeId: "academic-swipe",
        selector: "[data-ac]",
        getValue: (btn) => btn.dataset.ac,
        getCurrent: () => state.acTab,
        select: selectAcademicTab,
      },
    };

    let gesture = null;
    let animSeq = 0;
    let lastTouchTs = 0;

    function getOverflowScroller(target) {
      const el = target && target.nodeType === 3 ? target.parentElement : target;
      if (!el || !el.closest) return null;
      const scroller = el.closest(".seg-bar, .week-grid-wrap, .table-wrap");
      if (!scroller) return null;
      return scroller.scrollWidth > scroller.clientWidth + 2 ? scroller : null;
    }

    function canScrollerMove(scroller, dx) {
      if (!scroller) return false;
      if (scroller.classList.contains("seg-bar")) return true;
      if (dx < 0) {
        return scroller.scrollLeft + scroller.clientWidth < scroller.scrollWidth - 2;
      }
      if (dx > 0) {
        return scroller.scrollLeft > 2;
      }
      return false;
    }

    function clearSwipeStylesLater(el, delayMs, token) {
      setTimeout(() => {
        if (token !== animSeq) return;
        el.style.transition = "";
        el.style.transform = "";
        el.style.opacity = "";
      }, delayMs);
    }

    function beginGesture(clientX, clientY, target, mode) {
      if (mainView.classList.contains("hidden")) return null;
      if (!$("modal").classList.contains("hidden")) return null;
      const el = target && target.nodeType === 3 ? target.parentElement : target;
      if (el && el.closest && el.closest("#bottom-nav, .topbar, #modal")) return null;
      if (el && el.closest && el.closest("input, textarea, select, option")) return null;
      if (mode === "mouse" && el && el.closest && el.closest("button, a, label")) return null;

      const activePanel = mainView.querySelector(".tab-panel.active");
      const cfg = activePanel ? SECTIONS[activePanel.id] : null;
      if (!cfg) return null;

      const swipeEl = $(cfg.swipeId) || activePanel.querySelector(".content-list") || activePanel;
      if (!swipeEl) return null;

      animSeq += 1;
      return {
        mode,
        cfg,
        swipeEl,
        scroller: getOverflowScroller(el),
        startX: clientX,
        startY: clientY,
        startTime: Date.now(),
        dx: 0,
        lock: null,
      };
    }

    function moveGesture(clientX, clientY, preventDefaultFn) {
      if (!gesture) return;
      const dx = clientX - gesture.startX;
      const dy = clientY - gesture.startY;

      if (gesture.lock === null) {
        if (Math.abs(dx) < 6 && Math.abs(dy) < 6) return;
        if (Math.abs(dy) >= 10 && Math.abs(dy) > Math.abs(dx) * 1.5) {
          gesture.lock = "vertical";
          return;
        }
        if (Math.abs(dx) < 6) return;
        if (canScrollerMove(gesture.scroller, dx)) {
          gesture = null;
          return;
        }
        gesture.lock = "horizontal";
        if (gesture.mode === "mouse") {
          document.body.classList.add("is-swiping");
          const sel = window.getSelection ? window.getSelection() : null;
          if (sel && sel.removeAllRanges) sel.removeAllRanges();
        }
      }

      if (gesture.lock !== "horizontal") return;
      if (preventDefaultFn) preventDefaultFn();

      gesture.dx = dx;
      const buttons = Array.from(document.querySelectorAll(gesture.cfg.selector));
      const currentIdx = buttons.findIndex((b) => gesture.cfg.getValue(b) === gesture.cfg.getCurrent());
      const atBoundary =
        (currentIdx <= 0 && dx > 0) ||
        (currentIdx >= buttons.length - 1 && dx < 0);

      const offset = atBoundary
        ? Math.max(-44, Math.min(44, dx * 0.24))
        : Math.max(-160, Math.min(160, dx * 0.72));

      gesture.swipeEl.style.transition = "none";
      gesture.swipeEl.style.transform = `translateX(${offset}px)`;
      gesture.swipeEl.style.opacity = String(Math.max(0.6, 1 - Math.abs(offset) / 340));
    }

    function finishSwipe(cancelled) {
      document.body.classList.remove("is-swiping");
      if (!gesture) return;
      const { cfg, swipeEl, dx, startTime, lock } = gesture;
      gesture = null;
      if (lock !== "horizontal") return;

      const token = ++animSeq;
      if (cancelled) {
        swipeEl.style.transition = "transform 200ms ease-out, opacity 200ms ease-out";
        swipeEl.style.transform = "translateX(0)";
        swipeEl.style.opacity = "1";
        clearSwipeStylesLater(swipeEl, 220, token);
        return;
      }

      const buttons = Array.from(document.querySelectorAll(cfg.selector));
      const currentIdx = buttons.findIndex((b) => cfg.getValue(b) === cfg.getCurrent());
      const elapsed = Date.now() - startTime;
      const triggered = Math.abs(dx) >= 48 || (Math.abs(dx) >= 24 && elapsed < 260);
      const dir = dx < 0 ? 1 : -1;
      const nextIdx = currentIdx + dir;

      if (triggered && currentIdx !== -1 && nextIdx >= 0 && nextIdx < buttons.length) {
        const nextVal = cfg.getValue(buttons[nextIdx]);
        swipeEl.style.transition = "none";
        swipeEl.style.transform = `translateX(${dir * 48}px)`;
        swipeEl.style.opacity = "0.25";
        cfg.select(nextVal);
        if (tg && tg.HapticFeedback && typeof tg.HapticFeedback.selectionChanged === "function") {
          tg.HapticFeedback.selectionChanged();
        }
        requestAnimationFrame(() => {
          requestAnimationFrame(() => {
            if (token !== animSeq) return;
            swipeEl.style.transition = "transform 220ms cubic-bezier(0.22, 1, 0.36, 1), opacity 220ms ease-out";
            swipeEl.style.transform = "translateX(0)";
            swipeEl.style.opacity = "1";
            clearSwipeStylesLater(swipeEl, 240, token);
          });
        });
      } else {
        swipeEl.style.transition = "transform 200ms ease-out, opacity 200ms ease-out";
        swipeEl.style.transform = "translateX(0)";
        swipeEl.style.opacity = "1";
        clearSwipeStylesLater(swipeEl, 220, token);
      }
    }

    appRoot.addEventListener(
      "touchstart",
      (e) => {
        lastTouchTs = Date.now();
        if (e.touches.length !== 1) {
          gesture = null;
          return;
        }
        const touch = e.touches[0];
        gesture = beginGesture(touch.clientX, touch.clientY, e.target, "touch");
      },
      { passive: true }
    );

    appRoot.addEventListener(
      "touchmove",
      (e) => {
        if (!gesture || gesture.mode !== "touch") return;
        if (e.touches.length !== 1) {
          finishSwipe(true);
          return;
        }
        const touch = e.touches[0];
        moveGesture(touch.clientX, touch.clientY, () => {
          if (e.cancelable) e.preventDefault();
        });
      },
      { passive: false }
    );

    appRoot.addEventListener("touchend", () => finishSwipe(false), { passive: true });
    appRoot.addEventListener("touchcancel", () => finishSwipe(true), { passive: true });

    appRoot.addEventListener("mousedown", (e) => {
      if (Date.now() - lastTouchTs < 700 || e.button !== 0) return;
      gesture = beginGesture(e.clientX, e.clientY, e.target, "mouse");
    });

    window.addEventListener("mousemove", (e) => {
      if (!gesture || gesture.mode !== "mouse") return;
      moveGesture(e.clientX, e.clientY);
    });

    window.addEventListener("mouseup", () => {
      if (!gesture || gesture.mode !== "mouse") return;
      finishSwipe(false);
    });
  }

  document.querySelectorAll(".nav-btn").forEach((btn) => {
    btn.addEventListener("click", () => {
      resetSwipeVisuals();
      document.querySelectorAll(".nav-btn").forEach((b) => b.classList.remove("active"));
      btn.classList.add("active");
      const tab = btn.dataset.tab;
      document.querySelectorAll(".tab-panel").forEach((p) => p.classList.remove("active"));
      $(`tab-${tab}`).classList.add("active");

      if (tab === "schedule") selectScheduleTab(state.schTab);
      if (tab === "homework") selectHomeworkTab(state.hwTab);
      if (tab === "academic") selectAcademicTab(state.acTab);
      if (tab === "profile") loadProfile();
    });
  });

  document.querySelectorAll("[data-sch]").forEach((btn) => {
    btn.addEventListener("click", () => selectScheduleTab(btn.dataset.sch));
  });
  $("btn-sch-range").addEventListener("click", () => loadSchedule("range"));

  document.querySelectorAll("[data-hw]").forEach((btn) => {
    btn.addEventListener("click", () => selectHomeworkTab(btn.dataset.hw));
  });

  document.querySelectorAll("[data-ac]").forEach((btn) => {
    btn.addEventListener("click", () => selectAcademicTab(btn.dataset.ac));
  });

  attachSectionSwipe();

  async function bootstrap() {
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
      const msg =
        tg && !tg.initData
          ? "Откройте Mini App через кнопку «📱 Журнал» слева внизу или команду /app (кнопка обычной клавиатуры не передаёт данные Telegram)."
          : err.message;
      showLogin(msg);
    }
  }

  bootstrap();
})();
