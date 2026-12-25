(() => {
  "use strict";

  const BRAND_LOGO_SVG = `
    <img src="/static/logo.jpg" alt="Эконом Автосервис" />
  `;

  const I18N = {
    ru: {
      brand: "ЭКОНОМ АВТОСЕРВИС",
      login_sub: "Войдите по логину и паролю",
      login_label: "Логин",
      password_label: "Пароль",
      login_btn: "Войти",
      login_ph: "Введите логин",
      password_ph: "Введите пароль",
      logout: "Выйти",
      lang_btn: "🇺🇿 O'zbekcha",
      menu_btn: "☰ Меню",
      admin_role: "Администратор",
      nav_add_car: "Принять машину",
      nav_assign: "Машины в мастерской",
      active_machines: "Активные машины",
      repairing_machines: "Ремонтируются",
      waiting_machines: "Не ремонтируются",
      filter_active_work: "Фильтр по активным работам",
      all_active_work: "Все активные работы",
      no_matching_work: "Нет активных машин с этой работой.",
      nav_repairing: "Машины в ремонте",
      nav_edit_cars: "Редактировать машины",
      nav_reports: "Отчёты и сотрудники",
      nav_attendance: "Приход / Уход",
      nav_workers: "Сотрудники",
      nav_services: "Услуги",
      nav_expenses: "Расходы",
      add_expense: "➕ Добавить расход",
      expense_name: "Название расхода",
      expense_amount: "Сумма (руб.)",
      expenses_total: "Расходы",
      profit_after_expenses: "Прибыль после расходов",
      nav_taxi_parks: "Таксопарки",
      nav_debtors: "Должники",
      add_taxi_park: "➕ Добавить таксопарк",
      taxi_park_name: "Название таксопарка",
      debt_payment: "Оплата позже / в долг",
      cash_payment: "Оплата наличными",
      choose_taxi_park: "Выберите таксопарк",
      debtor_full_name: "ФИО должника",
      debtor_phone: "Телефон должника",
      debtor_photo: "Фото должника",
      debtor_photo_select: "Сделать или выбрать фото",
      debtor_photo_hint: "Фото водителя, до 8 МБ",
      debtor_details: "Информация о должнике",
      debtor_order: "Заказ",
      debtor_services: "Услуги",
      debt_amount: "Сумма долга",
      debt_paid: "Оплачено",
      debt_remaining: "Остаток",
      mark_debt_paid: "Погасить долг",
      pay_all_debt: "Оплатить весь долг",
      pay_part_debt: "Оплатить часть",
      payment_amount: "Сумма оплаты",
      payment_confirmation: "Подтвердите оплату остатка: {amount} ₽",
      confirm_payment: "Подтвердить оплату",
      debt_payment_success: "Оплата {amount} ₽ записана.",
      debt_open: "Открыт",
      debt_partial: "Оплачен частично",
      debt_paid_status: "Оплачен",
      debtor_photo_unavailable: "Фото не загружено",
      photo_loading_failed: "Не удалось загрузить фото.",
      photo_view: "Открыть фото на весь экран",
      loading: "Загрузка...",
      close: "Закрыть",
      no_data: "Нет данных.",
      debtor_count: "Общее количество должников",
      debt_total: "Общая сумма долга",
      car_plate: "Номер машины",
      car_plate_ph: "Например: А123ВС 77 или Х123ХХ 799",
      phone_ph: "+7 900 123-45-67",
      owner_phone_opt: "Телефон владельца (необязательно)",
      select_services: "Выберите готовые услуги и/или напишите названия вручную:",
      custom_services_label: "Дополнительные работы (через запятую):",
      custom_services_ph: "Например: сварка, покраска или покраска 500 руб",
      add_text_btn: "Добавить в список",
      accept_car_btn: "Принять машину",
      choose_price_for: "Выберите цену для работы",
      btn_price_custom: "✏️ Ввести вручную",
      manual_price_ph: "Например: 1500",
      save: "Сохранить",
      cancel: "Отмена",
      back: "Назад",
      delete_btn: "Удалить",
      edit_btn: "Редактировать",
      status_repairing: "ремонтируется",
      status_not_repairing: "не ремонтируется",
      queue_empty: "Сейчас в очереди нет активных машин.",
      choose_tasks_for: "Выберите работы для мастера",
      next_choose_worker: "Выбрать мастера ➡️",
      choose_worker: "Выберите мастера",
      all_tasks_assigned: "Все работы по этой машине уже назначены мастерам.",
      no_repairing: "Сейчас нет машин в ремонте у мастеров.",
      reported_badge: "🔔 Мастер сообщил о готовности",
      in_progress_badge: "🛠️ В работе",
      confirm_worker_done: "✅ Мастер завершил работу",
      change_plate: "Изменить номер",
      add_work: "➕ Добавить работу",
      report_today: "📊 За сегодня",
      report_month: "📅 За месяц",
      report_all: "📈 За всё время",
      arrived_cars: "Приехало машин",
      done_cars: "Завершено",
      income: "Выручка",
      workers_month_stats: "👷‍♂️ Работа сотрудников за месяц",
      days_came: "Выходов на работу",
      worked_time: "Отработано времени",
      cars_repaired: "Отремонтировано машин",
      worker_income: "Принёс выручки",
      add_worker: "➕ Добавить сотрудника",
      full_name: "Имя и фамилия (ФИО)",
      specialty: "Специальность (что делает)",
      phone_opt: "Телефон (необязательно)",
      new_password_opt: "Новый пароль (оставьте пустым, если не менять)",
      at_work_badge: "🟢 В мастерской",
      off_work_badge: "⚪ Не в смене",
      add_service: "➕ Добавить услугу",
      name_uz: "Название (UZ)",
      name_ru: "Название (RU)",
      price_label: "Цена",
      currency_label: "Валюта",
      rub: "руб.",
      uzs: "сум",
      attendance_empty: "За последние 2 дня записей прихода/ухода пока нет.",
      arrived_event: "🟢 Пришёл в мастерскую",
      left_event: "🔴 Ушёл из мастерской",
      worker_arrived_btn: "🟢 Я пришёл в мастерскую",
      worker_left_btn: "🔴 Я ушёл из мастерской",
      worker_tasks_title: "🛠️ Ваши назначенные машины",
      worker_tasks_empty: "Пока нет назначенных машин. Ожидайте задания от администратора.",
      worker_you_fix: "Вы делаете эту машину:",
      worker_finish_btn: "✅ {name} — выполнил",
      worker_waiting_admin: "⏳ Ожидает подтверждения администратора",
      worker_record_title_arrived: "🎥 Видео для подтверждения прихода",
      worker_record_title_left: "🎥 Видео для подтверждения ухода",
      start_rec: "⏺️ Начать запись",
      stop_send_rec: "⏹️ Завершить и отправить",
      upload_video_fallback: "📁 Или выберите / снимите видео камерой телефона",
      recording_now: "Идёт запись... скажите время и нажмите «Завершить и отправить»",
      camera_unavailable: "Камера браузера недоступна — выберите видео через кнопку ниже 👇",
      confirm_delete_car: "Удалить машину и все её незавершённые работы?",
      confirm_delete_worker: "Удалить сотрудника?",
      confirm_delete_service: "Удалить услугу?",
      errors: {
        login_password_required: "Введите логин и пароль.",
        invalid_credentials: "Неверный логин или пароль.",
        bad_name: "Имя должно содержать от 3 до 100 символов.",
        bad_specialty: "Специальность должна содержать от 2 до 60 символов.",
        bad_login: "Логин от 2 до 40 символов без пробелов.",
        bad_password: "Пароль минимум 4 символа.",
        bad_phone: "Неверный формат телефона.",
        duplicate_login: "Сотрудник с таким логином уже существует.",
        bad_plate: "Введите российский номер машины (минимум 3 символа).",
        bad_custom_services: "Напишите названия работ (например: сварка, покраска).",
        no_services: "Выберите или добавьте хотя бы одну работу.",
        bad_service_name: "Название услуги от 2 до 80 символов.",
        bad_expense_name: "Название расхода должно содержать от 2 до 100 символов.",
        bad_expense_amount: "Введите сумму расхода больше нуля.",
        bad_taxi_park_name: "Название таксопарка от 2 до 80 символов.",
        duplicate_taxi_park: "Такой таксопарк уже существует.",
        taxi_park_required: "Выберите таксопарк.",
        bad_debt_name: "ФИО должника должно содержать от 3 до 100 символов.",
        photo_required: "Выберите фото должника.",
        photo_too_large: "Фото слишком большое.",
        invalid_payment_amount: "Введите корректную сумму оплаты.",
        amount_exceeds_balance: "Сумма больше остатка долга.",
        no_open_debt: "У этого должника нет непогашенного долга.",
        bad_price: "Введите корректную положительную цену.",
        duplicate_service: "Такая услуга в этой валюте уже существует.",
        cannot_delete_last_item: "Нельзя удалить последнюю работу. Удалите саму машину.",
        already_checked_in: "Вы уже отметили приход сегодня.",
        must_check_in: "Сначала нажмите «Я пришёл в мастерскую» и отправьте видео.",
        video_required: "Пожалуйста, запишите или выберите видео.",
        already_reported: "Вы уже сообщили администратору о готовности.",
        video_too_large: "Видео слишком большое (макс. 4 МБ). Сделайте запись покороче.",
        database_not_configured: "Подключите PostgreSQL (Neon / Supabase) в Vercel Storage и добавьте POSTGRES_URL.",
        admin_password_not_configured: "В настройках Vercel задайте ADMIN_LOGIN и ADMIN_PASSWORD.",
      },
      msg_car_accepted: "Машина принята в очередь!",
      msg_assigned: "Работа назначена мастеру!",
      msg_confirmed_done: "Работа подтверждена как выполненная!",
      msg_car_completed: "Все работы по машине завершены и учтены в выручке!",
      msg_saved: "Сохранено!",
      msg_deleted: "Удалено!",
      msg_arrived_ok: "Приход подтверждён! Хорошей работы!",
      msg_left_ok: "Уход отмечен! Отработано: {dur}",
      msg_reported_done: "Администратору отправлено сообщение о завершении работы!",
    },
    uz: {
      brand: "ЭКОНОМ АВТОСЕРВИС",
      login_sub: "Login va parolingiz bilan kiring",
      login_label: "Login",
      password_label: "Parol",
      login_btn: "Kirish",
      login_ph: "Loginni kiriting",
      password_ph: "Parolni kiriting",
      logout: "Chiqish",
      lang_btn: "🇷🇺 Русский",
      menu_btn: "☰ Menyu",
      admin_role: "Admin paneli",
      nav_add_car: "Mashina qabul qilish",
      nav_assign: "Ustaxonadagi mashinalar",
      active_machines: "Faol mashinalar",
      repairing_machines: "Tuzatilayotgan mashinalar",
      waiting_machines: "Tuzatilmayotgan mashinalar",
      filter_active_work: "Faol ishlar bo'yicha saralash",
      all_active_work: "Barcha faol ishlar",
      no_matching_work: "Bu xizmat bo'yicha faol mashina yo'q.",
      nav_repairing: "Ustalar tuzatayotgan mashinalar",
      nav_edit_cars: "Mashinalarni tahrirlash",
      nav_reports: "Hisobotlar va ishchilar",
      nav_attendance: "Keldi / Ketdi",
      nav_workers: "Ishchilar",
      nav_services: "Xizmatlar",
      nav_expenses: "Xarajatlar",
      add_expense: "➕ Xarajat qo'shish",
      expense_name: "Xarajat nomi",
      expense_amount: "Summasi (rubl)",
      expenses_total: "Xarajatlar",
      profit_after_expenses: "Xarajatlardan keyingi foyda",
      nav_taxi_parks: "Taksoparklar",
      nav_debtors: "Qarzdorlar",
      add_taxi_park: "➕ Taksopark qo'shish",
      taxi_park_name: "Taksopark nomi",
      debt_payment: "Pulini keyinroq to'layman",
      cash_payment: "Naqd to'lov",
      choose_taxi_park: "Taksoparkni tanlang",
      debtor_full_name: "Qarzdorning ism familiyasi",
      debtor_phone: "Qarzdorning telefon raqami",
      debtor_photo: "Qarzdorning rasmi",
      debtor_photo_select: "Rasmga olish yoki tanlash",
      debtor_photo_hint: "Haydovchi rasmi, 8 MB gacha",
      debtor_details: "Qarzdor haqida ma'lumot",
      debtor_order: "Buyurtma",
      debtor_services: "Xizmatlar",
      debt_amount: "Qarz summasi",
      debt_paid: "To'langan",
      debt_remaining: "Qoldiq",
      mark_debt_paid: "Qarz to'landi",
      pay_all_debt: "Hammasini to'ladi",
      pay_part_debt: "Bir qismini to'ladi",
      payment_amount: "To'langan summa",
      payment_confirmation: "Qoldiq to'lovini tasdiqlang: {amount} ₽",
      confirm_payment: "To'lovni tasdiqlash",
      debt_payment_success: "{amount} ₽ to'lov qayd qilindi.",
      debt_open: "Ochiq",
      debt_partial: "Qisman to'langan",
      debt_paid_status: "To'langan",
      debtor_photo_unavailable: "Rasm yuklanmagan",
      photo_loading_failed: "Rasmni yuklab bo'lmadi.",
      photo_view: "Rasmni to'liq ekranda ochish",
      loading: "Yuklanmoqda...",
      close: "Yopish",
      no_data: "Ma'lumot yo'q.",
      debtor_count: "Umumiy qarzdorlar soni",
      debt_total: "Umumiy qarz summasi",
      car_plate: "Mashina raqami",
      car_plate_ph: "Masalan: А123ВС 77 yoki Х123ХХ 799",
      phone_ph: "+7 900 123-45-67",
      owner_phone_opt: "Mashina egasining telefon raqami (ixtiyoriy)",
      select_services: "Tayyor xizmatlarni belgilang va/yoki nomini yozing:",
      custom_services_label: "Qo'shimcha ishlar (vergul bilan):",
      custom_services_ph: "Masalan: svarkalash, kraskalash yoki kraskalash 500 rubl",
      add_text_btn: "Ro'yxatga qo'shish",
      accept_car_btn: "Mashinani qabul qilish",
      choose_price_for: "Ish uchun narxni tanlang",
      btn_price_custom: "✏️ O'zim yozaman",
      manual_price_ph: "Masalan: 1500",
      save: "Saqlash",
      cancel: "Bekor qilish",
      back: "Orqaga",
      delete_btn: "O'chirish",
      edit_btn: "Tahrirlash",
      status_repairing: "tuzatilyapti",
      status_not_repairing: "tuzatilmayapti",
      queue_empty: "Hozircha navbatda faol mashinalar yo'q.",
      choose_tasks_for: "Usta bajaradigan ishlarni belgilang",
      next_choose_worker: "Ustani tanlash ➡️",
      choose_worker: "Ustani tanlang",
      all_tasks_assigned: "Bu mashinadagi barcha ishlar ustalarga biriktirilgan.",
      no_repairing: "Hozir ustalar tuzatayotgan mashinalar yo'q.",
      reported_badge: "🔔 Usta tugatdim dedi",
      in_progress_badge: "🛠️ Jarayonda",
      confirm_worker_done: "✅ Usta ishini tugatdi",
      change_plate: "Raqamini o'zgartirish",
      add_work: "➕ Ish qo'shish",
      report_today: "📊 Bugungi hisobot",
      report_month: "📅 Oylik hisobot",
      report_all: "📈 Umumiy hisobot",
      arrived_cars: "Kelgan mashinalar",
      done_cars: "Tugatilgan",
      income: "Tushum",
      workers_month_stats: "👷‍♂️ Ishchilarning oylik ishlari",
      days_came: "Ishga kelgan kunlari",
      worked_time: "Jami ishlagan vaqti",
      cars_repaired: "Tuzatgan mashinalari",
      worker_income: "Keltirgan tushumi",
      add_worker: "➕ Ishchi qo'shish",
      full_name: "Ism va familiya",
      specialty: "Nima ish qilishi (kasbi)",
      phone_opt: "Telefon (ixtiyoriy)",
      new_password_opt: "Yangi parol (o'zgartirmasangiz bo'sh qoldiring)",
      at_work_badge: "🟢 Ishxonada",
      off_work_badge: "⚪ Ishda emas",
      add_service: "➕ Xizmat qo'shish",
      name_uz: "Nomi (O'zbekcha)",
      name_ru: "Nomi (Ruscha)",
      price_label: "Narxi",
      currency_label: "Valyuta",
      rub: "rubl",
      uzs: "so'm",
      attendance_empty: "Oxirgi 2 kun ichida keldi-ketdi qaydlari yo'q.",
      arrived_event: "🟢 Ishxonaga keldi",
      left_event: "🔴 Ishxonadan ketdi",
      worker_arrived_btn: "🟢 Men ishxonaga keldim",
      worker_left_btn: "🔴 Men ishxonadan ketdim",
      worker_tasks_title: "🛠️ Menga berilgan mashinalar",
      worker_tasks_empty: "Hozircha sizga mashina biriktirilmagan. Admindan kutib turing.",
      worker_you_fix: "Sen mana shu mashinani qilasan:",
      worker_finish_btn: "✅ {name} — tugatdim",
      worker_waiting_admin: "⏳ Admin tasdiqlashi kutilmoqda",
      worker_record_title_arrived: "🎥 Kelganingizni tasdiqlash uchun dumaloq video",
      worker_record_title_left: "🎥 Ketayotganingizni tasdiqlash uchun dumaloq video",
      start_rec: "⏺️ Yozishni boshlash",
      stop_send_rec: "⏹️ Tugatib yuborish",
      upload_video_fallback: "📁 Yoki telefon kamerasidan video tanlang",
      recording_now: "Yozilmoqda... tugatgach «Tugatib yuborish» ni bosing",
      camera_unavailable: "Brauzer kamerasi ochilmadi — pastdagi tugmadan video oling 👇",
      confirm_delete_car: "Mashina va undagi tugallanmagan ishlarni o'chirasizmi?",
      confirm_delete_worker: "Ishchini o'chirasizmi?",
      confirm_delete_service: "Xizmatni o'chirasizmi?",
      errors: {
        login_password_required: "Login va parolni kiriting.",
        invalid_credentials: "Login yoki parol noto'g'ri.",
        bad_name: "Ism-familiya 3 tadan 100 tagacha belgi bo'lishi kerak.",
        bad_specialty: "Kasbi 2 tadan 60 tagacha belgi bo'lishi kerak.",
        bad_login: "Login 2–40 belgi va bo'shliqsiz bo'lishi kerak.",
        bad_password: "Parol kamida 4 ta belgi bo'lishi kerak.",
        bad_phone: "Telefon raqami noto'g'ri.",
        duplicate_login: "Bu login bilan ishchi allaqachon bor.",
        bad_plate: "Rossiya avtomobil raqamini kiriting (kamida 3 belgi).",
        bad_custom_services: "Ish nomini to'g'ri yozing (masalan: svarkalash, kraskalash).",
        no_services: "Kamida bitta ishni tanlang yoki yozing.",
        bad_service_name: "Xizmat nomi 2–80 belgi bo'lishi kerak.",
        bad_expense_name: "Xarajat nomi 2–100 belgi bo'lishi kerak.",
        bad_expense_amount: "Noldan katta xarajat summasini kiriting.",
        bad_taxi_park_name: "Taksopark nomi 2–80 belgi bo'lishi kerak.",
        duplicate_taxi_park: "Bu taksopark allaqachon mavjud.",
        taxi_park_required: "Taksoparkni tanlang.",
        bad_debt_name: "Qarzdorning F.I.Sh. 3–100 belgi bo'lishi kerak.",
        photo_required: "Qarzdorning rasmini tanlang.",
        photo_too_large: "Rasm hajmi juda katta.",
        invalid_payment_amount: "To'lov summasini to'g'ri kiriting.",
        amount_exceeds_balance: "Kiritilgan summa qarz qoldig'idan ko'p.",
        no_open_debt: "Bu qarzdorda to'lanmagan qarz yo'q.",
        bad_price: "To'g'ri musbat narx kiriting.",
        duplicate_service: "Bu xizmat shu valyutada allaqachon mavjud.",
        cannot_delete_last_item: "Oxirgi ishni o'chirib bo'lmaydi. Butun mashinani o'chiring.",
        already_checked_in: "Siz bugun allaqachon ishxonaga kelgansiz.",
        must_check_in: "Avval «Men ishxonaga keldim» tugmasini bosib video yuboring.",
        video_required: "Iltimos, video yozing yoki tanlang.",
        already_reported: "Bu ish tugatilgani haqida allaqachon yuborilgan.",
        video_too_large: "Video hajmi juda katta (maks. 4 MB). Qisqaroq yozib yuboring.",
        database_not_configured: "Vercel Storage bo'limida bepul PostgreSQL (Neon / Supabase) ulang.",
        admin_password_not_configured: "Vercel Environment Variables da ADMIN_LOGIN va ADMIN_PASSWORD kiriting.",
      },
      msg_car_accepted: "Mashina navbatga qo'shildi!",
      msg_assigned: "Ish ustaga biriktirildi!",
      msg_confirmed_done: "Ish tugatildi deb tasdiqlandi!",
      msg_car_completed: "Mashinaning barcha ishlari bitdi va tushumga qo'shildi!",
      msg_saved: "Saqlandi!",
      msg_deleted: "O'chirildi!",
      msg_arrived_ok: "Kelganingiz tasdiqlandi! Ishingizga omad!",
      msg_left_ok: "Ketganingiz tasdiqlandi! Ishlagan vaqt: {dur}",
      msg_reported_done: "Adminga ishni tugatganingiz haqida xabar yuborildi!",
    },
  };

  const state = {
    lang: localStorage.getItem("ekonom_lang") || "ru",
    user: null,
    presetPrices: [],
    adminTab: "assign",
    adminData: null,
    workerData: null,
    intakeSelectedIds: new Set(),
    intakeCustom: [],
    intakePlate: "",
    modalOpen: false,
    pollTimer: null,
    setupError: "",
    mobileMenuOpen: false,
    intakePaymentType: "cash",
    intakeOwnerPhone: "",
    intakeTaxiParkId: null,
    intakeDebtorName: "",
    intakeDebtorPhone: "",
    debtParkFilter: null,
    assignServiceFilter: "",
  };

  const $app = document.getElementById("app");
  const $modal = document.getElementById("modal-root");
  const $toast = document.getElementById("toast-root");

  function t(key, vars = {}) {
    const dict = I18N[state.lang] || I18N.ru;
    let str = dict[key] || I18N.ru[key] || key;
    for (const [k, v] of Object.entries(vars)) {
      str = str.replaceAll(`{${k}}`, String(v));
    }
    return str;
  }

  function errText(code) {
    const dict = I18N[state.lang] || I18N.ru;
    return (dict.errors && dict.errors[code]) || code || "Error";
  }

  function esc(val) {
    return String(val ?? "")
      .replace(/&/g, "&amp;")
      .replace(/</g, "&lt;")
      .replace(/>/g, "&gt;")
      .replace(/"/g, "&quot;");
  }

  function fmtAmt(n) {
    return Number(n || 0).toString().replace(/\B(?=(\d{3})+(?!\d))/g, " ");
  }

  function curLabel(cur) {
    return cur === "UZS" ? t("uzs") : t("rub");
  }

  function itemName(item) {
    if (state.lang === "ru" && item.service_name_ru) return item.service_name_ru;
    if (state.lang === "uz" && item.service_name_uz) return item.service_name_uz;
    return item.service_name || item.name_ru || item.name_uz || item.name || "";
  }

  function svcName(svc) {
    return state.lang === "ru" ? (svc.name_ru || svc.name_uz || svc.name) : (svc.name_uz || svc.name);
  }

  function fmtDur(sec) {
    const s = Math.max(0, Number(sec || 0));
    const h = Math.floor(s / 3600);
    const m = Math.floor((s % 3600) / 60);
    const r = s % 60;
    return state.lang === "uz" ? `${h} soat ${m} daqiqa ${r} soniya` : `${h} ч ${m} мин ${r} сек`;
  }

  function toast(msg, type = "") {
    const el = document.createElement("div");
    el.className = `toast ${type}`;
    el.textContent = msg;
    $toast.appendChild(el);
    setTimeout(() => el.remove(), 3400);
  }

  async function api(url, opts = {}) {
    const headers = opts.body && !(opts.body instanceof FormData)
      ? { "Content-Type": "application/json", ...(opts.headers || {}) }
      : (opts.headers || {});
    const res = await fetch(url, { credentials: "same-origin", ...opts, headers });
    let data = {};
    try { data = await res.json(); } catch (_) {}
    if (!res.ok || data.ok === false) {
      throw new Error(data.error || `HTTP_${res.status}`);
    }
    return data;
  }

  function toggleLang() {
    state.lang = state.lang === "ru" ? "uz" : "ru";
    localStorage.setItem("ekonom_lang", state.lang);
    render();
  }

  function openModal(title, bodyHtml, onMount) {
    state.modalOpen = true;
    $modal.innerHTML = `
      <div class="modal-card">
        <div class="modal-header">
          <h3>${esc(title)}</h3>
          <button type="button" class="close-btn" id="modal-close">✕</button>
        </div>
        <div id="modal-body">${bodyHtml}</div>
      </div>
    `;
    $modal.classList.remove("hidden");
    const closeFn = () => closeModal();
    document.getElementById("modal-close").onclick = closeFn;
    $modal.onclick = (e) => { if (e.target === $modal) closeFn(); };
    if (onMount) onMount(document.getElementById("modal-body"), closeFn);
  }

  function openFullscreenPhoto(src, alt) {
    state.modalOpen = true;
    $modal.innerHTML = `
      <div class="photo-lightbox">
        <button type="button" class="photo-lightbox-close" aria-label="${esc(t("close"))}">×</button>
        <img src="${esc(src)}" alt="${esc(alt)}" />
      </div>
    `;
    $modal.classList.remove("hidden");
    const closeFn = () => closeModal();
    $modal.querySelector(".photo-lightbox-close").onclick = closeFn;
    $modal.onclick = (event) => {
      if (event.target === $modal) closeFn();
    };
  }

  function closeModal() {
    const photoPreview = $modal.querySelector("#intake-debtor-photo-preview");
    if (photoPreview && photoPreview.dataset.previewUrl) {
      URL.revokeObjectURL(photoPreview.dataset.previewUrl);
    }
    if (window.__recAutoStopTimer) {
      clearTimeout(window.__recAutoStopTimer);
      window.__recAutoStopTimer = null;
    }
    if (window.__activeCameraStream) {
      window.__activeCameraStream.getTracks().forEach((tr) => tr.stop());
      window.__activeCameraStream = null;
    }
    state.modalOpen = false;
    $modal.classList.add("hidden");
    $modal.innerHTML = "";
  }

  function startPolling() {
    stopPolling();
    state.pollTimer = setInterval(async () => {
      if (!state.user || state.modalOpen) return;
      try {
        if (state.user.role === "admin") {
          const d = await api("/api/admin/dashboard");
          state.adminData = d;
          if (!document.activeElement || !["INPUT", "TEXTAREA", "SELECT"].includes(document.activeElement.tagName)) {
            render();
          }
        } else if (state.user.role === "worker") {
          state.workerData = await api("/api/worker/dashboard");
          render();
        }
      } catch (_) {}
    }, 5000);
  }

  function stopPolling() {
    if (state.pollTimer) {
      clearInterval(state.pollTimer);
      state.pollTimer = null;
    }
  }

  async function boot() {
    try {
      const me = await api("/api/me");
      state.user = me.user;
      state.presetPrices = me.preset_prices || [];
      state.setupError = me.setup_error || "";
      if (state.user) {
        await refreshRoleData();
        startPolling();
      }
    } catch (_) {
      state.user = null;
    }
    render();
  }

  async function refreshRoleData() {
    if (!state.user) return;
    if (state.user.role === "admin") {
      state.adminData = await api("/api/admin/dashboard");
    } else {
      state.workerData = await api("/api/worker/dashboard");
    }
  }

  function renderTopbar() {
    const sub = state.user.role === "admin"
      ? t("admin_role")
      : `${state.user.full_name} — ${state.user.specialty}`;
    return `
      <header class="topbar">
        <div class="topbar-inner">
          <div class="brand">
            <div class="brand-logo">${BRAND_LOGO_SVG}</div>
            <div class="brand-text">
              <div class="brand-title">${esc(t("brand"))}</div>
              <div class="brand-sub">${esc(sub)}</div>
            </div>
          </div>
          <div class="topbar-actions">
            <button type="button" class="btn btn-secondary btn-sm" id="btn-lang">${esc(t("lang_btn"))}</button>
            <button type="button" class="btn btn-secondary btn-sm" id="btn-logout">🚪 ${esc(t("logout"))}</button>
          </div>
          <button type="button" class="mobile-menu-btn ${state.mobileMenuOpen ? "active" : ""}" id="btn-mobile-menu">
            ${esc(t("menu_btn"))}
          </button>
        </div>
        <div class="mobile-menu-panel ${state.mobileMenuOpen ? "" : "hidden"}" id="mobile-menu-panel">
          <button type="button" class="btn btn-secondary btn-block" id="btn-lang-mobile">${esc(t("lang_btn"))}</button>
          <button type="button" class="btn btn-secondary btn-block" id="btn-logout-mobile">🚪 ${esc(t("logout"))}</button>
        </div>
      </header>
    `;
  }

  function bindTopbar() {
    const doLogout = async () => {
      state.mobileMenuOpen = false;
      stopPolling();
      await api("/api/logout", { method: "POST" }).catch(() => {});
      state.user = null;
      state.adminData = null;
      state.workerData = null;
      render();
    };
    const doToggleLang = () => {
      state.mobileMenuOpen = false;
      toggleLang();
    };

    const langBtn = document.getElementById("btn-lang");
    if (langBtn) langBtn.onclick = doToggleLang;
    const langMobile = document.getElementById("btn-lang-mobile");
    if (langMobile) langMobile.onclick = doToggleLang;
    const outBtn = document.getElementById("btn-logout");
    if (outBtn) outBtn.onclick = doLogout;
    const outMobile = document.getElementById("btn-logout-mobile");
    if (outMobile) outMobile.onclick = doLogout;

    const menuBtn = document.getElementById("btn-mobile-menu");
    if (menuBtn) {
      menuBtn.onclick = () => {
        state.mobileMenuOpen = !state.mobileMenuOpen;
        const panel = document.getElementById("mobile-menu-panel");
        if (panel) panel.classList.toggle("hidden", !state.mobileMenuOpen);
        menuBtn.classList.toggle("active", state.mobileMenuOpen);
      };
    }
  }

  // ============ LOGIN ============
  function renderLogin() {
    const setupWarn = state.setupError
      ? `<div class="card card-alert" style="margin-bottom:14px;font-size:13px">${esc(errText(state.setupError))}</div>`
      : "";
    $app.innerHTML = `
      <div class="login-wrap">
        <div class="login-top-lang">
          <button type="button" class="btn btn-secondary btn-sm" id="btn-lang">${esc(t("lang_btn"))}</button>
        </div>
        <form class="login-card" id="login-form">
          <div class="login-logo-box">
            ${BRAND_LOGO_SVG}
            <h1>${esc(t("brand"))}</h1>
            <p>${esc(t("login_sub"))}</p>
          </div>
          ${setupWarn}
          <div class="field">
            <label>${esc(t("login_label"))}</label>
            <input class="input" type="text" id="login-input" autocomplete="username" placeholder="${esc(t("login_ph"))}" required />
          </div>
          <div class="field">
            <label>${esc(t("password_label"))}</label>
            <div class="input-wrap">
              <input class="input" type="password" id="password-input" autocomplete="current-password" placeholder="${esc(t("password_ph"))}" required />
              <button type="button" class="eye-btn" id="toggle-pw">👁️</button>
            </div>
          </div>
          <button type="submit" class="btn btn-primary btn-block">${esc(t("login_btn"))}</button>
        </form>
      </div>
    `;
    document.getElementById("btn-lang").onclick = toggleLang;
    const pwInput = document.getElementById("password-input");
    document.getElementById("toggle-pw").onclick = () => {
      pwInput.type = pwInput.type === "password" ? "text" : "password";
    };
    document.getElementById("login-form").onsubmit = async (e) => {
      e.preventDefault();
      try {
        const res = await api("/api/login", {
          method: "POST",
          body: JSON.stringify({
            login: document.getElementById("login-input").value,
            password: pwInput.value,
          }),
        });
        state.user = res.user;
        await refreshRoleData();
        startPolling();
        render();
      } catch (err) {
        toast(errText(err.message), "err");
      }
    };
  }

  // ============ WORKER PANEL ============
  function renderWorker() {
    const wd = state.workerData || { at_work: false, assigned_items: [] };
    const groups = [];
    const byOrder = new Map();
    for (const it of wd.assigned_items || []) {
      if (!byOrder.has(it.order_id)) {
        const g = { order_id: it.order_id, car_plate: it.car_plate, owner_phone: it.owner_phone, items: [] };
        byOrder.set(it.order_id, g);
        groups.push(g);
      }
      byOrder.get(it.order_id).items.push(it);
    }

    const tasksHtml = groups.length === 0
      ? `<div class="empty-box">${esc(t("worker_tasks_empty"))}</div>`
      : groups.map((g) => `
          <div class="card card-highlight">
            <div class="row-between" style="margin-bottom:10px">
              <span style="color:var(--text-muted);font-weight:700">${esc(t("worker_you_fix"))}</span>
              <span class="plate-badge">🚗 ${esc(g.car_plate)}</span>
            </div>
            ${g.owner_phone ? `<div style="color:var(--text-muted);font-weight:700;margin-bottom:10px">📞 +${esc(g.owner_phone)}</div>` : ""}
            ${g.items.map((it) => `
              <div class="task-item">
                <div class="row-between" style="margin-bottom:10px">
                  <strong style="font-size:17px">${esc(itemName(it))}</strong>
                  <span class="pill pill-yellow">${fmtAmt(it.price)} ${esc(curLabel(it.currency))}</span>
                </div>
                ${it.worker_reported_done
                  ? `<div class="pill pill-blue" style="width:100%;justify-content:center;padding:10px">${esc(t("worker_waiting_admin"))}</div>`
                  : `<button type="button" class="btn btn-success btn-block worker-fin-btn" data-id="${it.id}">${esc(t("worker_finish_btn", { name: itemName(it) }))}</button>`
                }
              </div>
            `).join("")}
          </div>
        `).join("");

    $app.innerHTML = `
      ${renderTopbar()}
      <main class="container">
        <div class="worker-hero">
          <div class="row-between">
            <div>
              <div style="font-size:20px;font-weight:900">${esc(state.user.full_name)}</div>
              <div style="color:var(--text-muted);font-weight:700">${esc(state.user.specialty)}</div>
            </div>
            <span class="pill ${wd.at_work ? "pill-green" : "pill-muted"}">
              ${esc(wd.at_work ? t("at_work_badge") : t("off_work_badge"))}
            </span>
          </div>
          <div class="attendance-actions">
            <button type="button" class="btn btn-success" id="btn-w-arrived" ${wd.at_work ? "disabled" : ""}>
              ${esc(t("worker_arrived_btn"))}
            </button>
            <button type="button" class="btn btn-danger" id="btn-w-left" ${!wd.at_work ? "disabled" : ""}>
              ${esc(t("worker_left_btn"))}
            </button>
          </div>
        </div>

        <h2 class="section-title">${esc(t("worker_tasks_title"))}</h2>
        ${tasksHtml}
      </main>
    `;

    bindTopbar();
    document.getElementById("btn-w-arrived").onclick = () => openVideoAttendanceModal("arrive");
    document.getElementById("btn-w-left").onclick = () => openVideoAttendanceModal("leave");
    document.querySelectorAll(".worker-fin-btn").forEach((btn) => {
      btn.onclick = async () => {
        btn.disabled = true;
        try {
          await api(`/api/worker/items/${btn.dataset.id}/report-done`, { method: "POST" });
          toast(t("msg_reported_done"), "ok");
          await refreshRoleData();
          render();
        } catch (err) {
          toast(errText(err.message), "err");
          btn.disabled = false;
        }
      };
    });
  }

  function openVideoAttendanceModal(mode) {
    const title = mode === "arrive" ? t("worker_record_title_arrived") : t("worker_record_title_left");
    const endpoint = mode === "arrive" ? "/api/worker/arrive" : "/api/worker/leave";

    openModal(title, `
      <div class="stack" style="text-align:center">
        <div class="round-video-wrap">
          <video id="rec-preview" autoplay muted playsinline></video>
        </div>
        <div id="rec-status" style="color:var(--text-muted);font-weight:700"></div>
        <button type="button" class="btn btn-primary btn-block" id="btn-rec-toggle">${esc(t("start_rec"))}</button>
        <label class="btn btn-secondary btn-block" style="cursor:pointer">
          ${esc(t("upload_video_fallback"))}
          <input type="file" id="video-file-input" accept="video/*" capture="user" class="hidden" />
        </label>
      </div>
    `, async (bodyEl) => {
      const preview = bodyEl.querySelector("#rec-preview");
      const statusEl = bodyEl.querySelector("#rec-status");
      const recBtn = bodyEl.querySelector("#btn-rec-toggle");
      const fileInput = bodyEl.querySelector("#video-file-input");

      const uploadBlob = async (blob, filename) => {
        recBtn.disabled = true;
        const fd = new FormData();
        fd.append("video", blob, filename);
        try {
          const res = await api(endpoint, { method: "POST", body: fd });
          closeModal();
          if (mode === "arrive") {
            toast(t("msg_arrived_ok"), "ok");
          } else {
            toast(t("msg_left_ok", { dur: fmtDur(res.duration_sec) }), "ok");
          }
          await refreshRoleData();
          render();
        } catch (err) {
          toast(errText(err.message), "err");
          recBtn.disabled = false;
        }
      };

      fileInput.onchange = () => {
        const f = fileInput.files && fileInput.files[0];
        if (f) uploadBlob(f, f.name || "video.mp4");
      };

      let stream = null;
      let recorder = null;
      let chunks = [];
      let isRecording = false;

      if (navigator.mediaDevices && navigator.mediaDevices.getUserMedia && window.MediaRecorder) {
        try {
          stream = await navigator.mediaDevices.getUserMedia({
            video: { facingMode: "user", width: { ideal: 360 }, height: { ideal: 360 }, frameRate: { ideal: 20 } },
            audio: true,
          });
          window.__activeCameraStream = stream;
          preview.srcObject = stream;
        } catch (_) {
          statusEl.textContent = t("camera_unavailable");
          recBtn.classList.add("hidden");
        }
      } else {
        statusEl.textContent = t("camera_unavailable");
        recBtn.classList.add("hidden");
      }

      recBtn.onclick = () => {
        if (!stream) return;
        if (!isRecording) {
          chunks = [];
          try {
            try {
              recorder = new MediaRecorder(stream, { videoBitsPerSecond: 320000, audioBitsPerSecond: 48000 });
            } catch (_) {
              recorder = new MediaRecorder(stream);
            }
          } catch (_) {
            statusEl.textContent = t("camera_unavailable");
            return;
          }
          recorder.ondataavailable = (ev) => { if (ev.data && ev.data.size > 0) chunks.push(ev.data); };
          recorder.onstop = () => {
            if (window.__recAutoStopTimer) {
              clearTimeout(window.__recAutoStopTimer);
              window.__recAutoStopTimer = null;
            }
            const mime = recorder.mimeType || "video/webm";
            const blob = new Blob(chunks, { type: mime });
            uploadBlob(blob, mime.includes("mp4") ? "video.mp4" : "video.webm");
          };
          recorder.start();
          window.__recAutoStopTimer = setTimeout(() => {
            if (recorder && recorder.state === "recording") {
              recorder.stop();
              isRecording = false;
            }
          }, 20000);
          isRecording = true;
          recBtn.textContent = t("stop_send_rec");
          recBtn.classList.remove("btn-primary");
          recBtn.classList.add("btn-danger");
          statusEl.textContent = t("recording_now");
        } else if (recorder && recorder.state !== "inactive") {
          recorder.stop();
          isRecording = false;
        }
      };
    });
  }

  // ============ ADMIN PANEL ============
  function renderAdmin() {
    const ad = state.adminData || {
      reports: { today: {}, month: {}, all: {} },
      workers: [], services: [], queue: [], repairing: [], attendance: [],
      expenses: [], taxi_parks: [], debt_report: { summary: {}, debtors: [] },
    };

    const reportedCount = ad.repairing.reduce(
      (acc, o) => acc + o.repairing_items.filter((it) => it.worker_reported_done).length,
      0
    );

    const tabs = [
      { id: "intake", icon: "🚗", label: t("nav_add_car") },
      { id: "assign", icon: "🚘", label: t("nav_assign"), badge: ad.queue.length || "" },
      { id: "repairing", icon: "🛠️", label: t("nav_repairing"), badge: reportedCount || ad.repairing.length || "", alert: reportedCount > 0 },
      { id: "edit_cars", icon: "✏️", label: t("nav_edit_cars") },
      { id: "reports", icon: "📊", label: t("nav_reports") },
      { id: "attendance", icon: "🎥", label: t("nav_attendance"), badge: ad.attendance.length || "" },
      { id: "workers", icon: "👥", label: t("nav_workers") },
      { id: "services", icon: "🧾", label: t("nav_services") },
      { id: "expenses", icon: "💸", label: t("nav_expenses") },
      { id: "taxi_parks", icon: "🚕", label: t("nav_taxi_parks") },
      { id: "debtors", icon: "💳", label: t("nav_debtors") },
    ];

    let body = "";
    if (state.adminTab === "intake") body = renderAdminIntake(ad);
    else if (state.adminTab === "assign") body = renderAdminAssign(ad);
    else if (state.adminTab === "repairing") body = renderAdminRepairing(ad);
    else if (state.adminTab === "edit_cars") body = renderAdminEditCars(ad);
    else if (state.adminTab === "reports") body = renderAdminReports(ad);
    else if (state.adminTab === "attendance") body = renderAdminAttendance(ad);
    else if (state.adminTab === "workers") body = renderAdminWorkers(ad);
    else if (state.adminTab === "services") body = renderAdminServices(ad);
    else if (state.adminTab === "expenses") body = renderAdminExpenses(ad);
    else if (state.adminTab === "taxi_parks") body = renderAdminTaxiParks(ad);
    else if (state.adminTab === "debtors") body = renderAdminDebtors(ad);

    $app.innerHTML = `
      ${renderTopbar()}
      <main class="container">
        <nav class="nav-grid">
          ${tabs.map((tb) => `
            <button type="button" class="nav-tile ${state.adminTab === tb.id ? "active" : ""}" data-tab="${tb.id}">
              ${tb.badge ? `<span class="nav-badge ${tb.alert ? "alert" : ""}">${tb.badge}</span>` : ""}
              <span class="nav-icon">${tb.icon}</span>
              <span class="nav-label">${esc(tb.label)}</span>
            </button>
          `).join("")}
        </nav>
        ${body}
      </main>
    `;

    bindTopbar();
    document.querySelectorAll(".nav-tile").forEach((btn) => {
      btn.onclick = () => {
        state.adminTab = btn.dataset.tab;
        render();
      };
    });

    if (state.adminTab === "intake") bindAdminIntake(ad);
    else if (state.adminTab === "assign") bindAdminAssign(ad);
    else if (state.adminTab === "repairing") bindAdminRepairing();
    else if (state.adminTab === "edit_cars") bindAdminEditCars(ad);
    else if (state.adminTab === "reports") bindAdminReports(ad);
    else if (state.adminTab === "workers") bindAdminWorkers(ad);
    else if (state.adminTab === "services") bindAdminServices(ad);
    else if (state.adminTab === "expenses") bindAdminExpenses(ad);
    else if (state.adminTab === "taxi_parks") bindAdminTaxiParks(ad);
    else if (state.adminTab === "debtors") bindAdminDebtors(ad);
  }

  // ---- 1) Intake ----
  function renderAdminIntake(ad) {
    return `
      <div class="card">
        <h2 class="section-title">🚗 ${esc(t("nav_add_car"))}</h2>
        <div class="field">
          <label>${esc(t("car_plate"))}</label>
          <input class="input" id="intake-plate" value="${esc(state.intakePlate)}" placeholder="${esc(t("car_plate_ph"))}" />
        </div>
        <div class="field">
          <label>${esc(t("owner_phone_opt"))}</label>
          <input class="input" type="tel" id="intake-owner-phone" value="${esc(state.intakeOwnerPhone)}" placeholder="${esc(t("phone_ph"))}" />
        </div>
        <div class="field">
          <label>${esc(t("select_services"))}</label>
          <div class="stack">
            ${ad.services.map((s) => `
              <button type="button" class="pick-btn ${state.intakeSelectedIds.has(s.id) ? "selected" : ""}" data-sid="${s.id}">
                <span>${state.intakeSelectedIds.has(s.id) ? "✅ " : ""}${esc(svcName(s))}</span>
              </button>
            `).join("")}
          </div>
        </div>
        <div class="field">
          <label>${esc(t("custom_services_label"))}</label>
          <div class="row-between" style="flex-wrap:nowrap">
            <input class="input" id="intake-custom-input" placeholder="${esc(t("custom_services_ph"))}" />
            <button type="button" class="btn btn-outline-yellow" id="btn-add-custom" style="flex-shrink:0">+</button>
          </div>
        </div>
        ${state.intakeCustom.length ? `
          <div class="stack" style="margin-bottom:14px">
            ${state.intakeCustom.map((c, idx) => `
              <div class="row-between card" style="margin:0;padding:10px 12px">
                <strong>${esc(c.name)}</strong>
                <div style="display:flex;align-items:center;gap:8px">
                  <span class="pill ${c.price ? "pill-yellow" : "pill-muted"}">
                    ${c.price ? `${fmtAmt(c.price)} ${esc(curLabel(c.currency))}` : "⏳"}
                  </span>
                  <button type="button" class="btn btn-danger btn-sm rm-custom-btn" data-idx="${idx}">✕</button>
                </div>
              </div>
            `).join("")}
          </div>
        ` : ""}
        <div class="field">
          <label>💳 Способ оплаты</label>
          <div class="row-between" style="gap:8px;flex-wrap:wrap">
            <button type="button" class="btn ${state.intakePaymentType === "cash" ? "btn-primary" : "btn-secondary"}" id="intake-cash">💵 ${esc(t("cash_payment"))}</button>
            <button type="button" class="btn ${state.intakePaymentType === "debt" ? "btn-primary" : "btn-secondary"}" id="intake-debt">🚕 ${esc(t("debt_payment"))}</button>
          </div>
        </div>
        ${state.intakePaymentType === "debt" ? `
          <div class="field">
            <label>${esc(t("choose_taxi_park"))}</label>
            <select class="input" id="intake-taxi-park">
              <option value="">${esc(t("choose_taxi_park"))}</option>
              ${ad.taxi_parks.map((park) => `
                <option value="${park.id}" ${String(state.intakeTaxiParkId) === String(park.id) ? "selected" : ""}>${esc(park.name)}</option>
              `).join("")}
            </select>
          </div>
          <div class="field">
            <label>${esc(t("debtor_full_name"))}</label>
            <input class="input" id="intake-debtor-name" value="${esc(state.intakeDebtorName)}" />
          </div>
          <div class="field">
            <label>${esc(t("debtor_phone"))}</label>
            <input class="input" type="tel" id="intake-debtor-phone" value="${esc(state.intakeDebtorPhone)}" placeholder="${esc(t("phone_ph"))}" />
          </div>
          <div class="field">
            <label>${esc(t("debtor_photo"))}</label>
            <div class="debtor-photo-upload">
              <input
                class="debtor-photo-file"
                type="file"
                id="intake-debtor-photo"
                accept="image/jpeg,image/png,image/webp,image/gif"
                capture="environment"
                aria-describedby="intake-debtor-photo-help"
                required
              />
              <label class="debtor-photo-picker" for="intake-debtor-photo">
                <span class="debtor-photo-picker-icon" aria-hidden="true">📷</span>
                <span class="debtor-photo-picker-copy">
                  <strong>${esc(t("debtor_photo_select"))}</strong>
                  <small id="intake-debtor-photo-help">${esc(t("debtor_photo_hint"))}</small>
                </span>
                <span class="debtor-photo-picker-add" aria-hidden="true">+</span>
              </label>
              <div class="debtor-photo-preview hidden" id="intake-debtor-photo-preview">
                <img alt="" />
                <span class="debtor-photo-preview-name"></span>
              </div>
            </div>
          </div>
        ` : ""}
        <button type="button" class="btn btn-primary btn-block" id="btn-submit-intake">✅ ${esc(t("accept_car_btn"))}</button>
      </div>
    `;
  }

  function bindAdminIntake(ad) {
    const plateEl = document.getElementById("intake-plate");
    plateEl.oninput = () => { state.intakePlate = plateEl.value; };
    const ownerPhoneEl = document.getElementById("intake-owner-phone");
    ownerPhoneEl.oninput = () => { state.intakeOwnerPhone = ownerPhoneEl.value; };

    const photoInput = document.getElementById("intake-debtor-photo");
    if (photoInput) photoInput.onchange = () => {
      const preview = document.getElementById("intake-debtor-photo-preview");
      const previewImage = preview.querySelector("img");
      const previewName = preview.querySelector(".debtor-photo-preview-name");
      if (preview.dataset.previewUrl) URL.revokeObjectURL(preview.dataset.previewUrl);
      if (!photoInput.files || !photoInput.files[0]) {
        preview.dataset.previewUrl = "";
        preview.classList.add("hidden");
        previewImage.removeAttribute("src");
        previewName.textContent = "";
        return;
      }
      const previewUrl = URL.createObjectURL(photoInput.files[0]);
      preview.dataset.previewUrl = previewUrl;
      previewImage.src = previewUrl;
      previewName.textContent = photoInput.files[0].name;
      preview.classList.remove("hidden");
    };

    const cashBtn = document.getElementById("intake-cash");
    const debtBtn = document.getElementById("intake-debt");
    if (cashBtn) cashBtn.onclick = () => {
      state.intakePaymentType = "cash";
      render();
    };
    if (debtBtn) debtBtn.onclick = () => {
      state.intakePaymentType = "debt";
      render();
    };
    const taxiParkEl = document.getElementById("intake-taxi-park");
    if (taxiParkEl) taxiParkEl.onchange = () => {
      state.intakeTaxiParkId = Number(taxiParkEl.value) || null;
    };
    const debtorNameEl = document.getElementById("intake-debtor-name");
    if (debtorNameEl) debtorNameEl.oninput = () => {
      state.intakeDebtorName = debtorNameEl.value;
    };
    const debtorPhoneEl = document.getElementById("intake-debtor-phone");
    if (debtorPhoneEl) debtorPhoneEl.oninput = () => {
      state.intakeDebtorPhone = debtorPhoneEl.value;
    };

    document.querySelectorAll("[data-sid]").forEach((btn) => {
      btn.onclick = () => {
        const sid = Number(btn.dataset.sid);
        if (state.intakeSelectedIds.has(sid)) state.intakeSelectedIds.delete(sid);
        else state.intakeSelectedIds.add(sid);
        render();
      };
    });

    document.getElementById("btn-add-custom").onclick = async () => {
      const inp = document.getElementById("intake-custom-input");
      if (!inp.value.trim()) return;
      try {
        const res = await api("/api/admin/orders/parse-custom", {
          method: "POST",
          body: JSON.stringify({ text: inp.value }),
        });
        state.intakeCustom.push(...res.items);
        inp.value = "";
        render();
      } catch (err) {
        toast(errText(err.message), "err");
      }
    };

    document.querySelectorAll(".rm-custom-btn").forEach((btn) => {
      btn.onclick = () => {
        state.intakeCustom.splice(Number(btn.dataset.idx), 1);
        render();
      };
    });

    document.getElementById("btn-submit-intake").onclick = async () => {
      const plate = (plateEl.value || "").trim();
      const pendingText = (document.getElementById("intake-custom-input").value || "").trim();
      if (pendingText) {
        try {
          const res = await api("/api/admin/orders/parse-custom", {
            method: "POST",
            body: JSON.stringify({ text: pendingText }),
          });
          state.intakeCustom.push(...res.items);
          document.getElementById("intake-custom-input").value = "";
        } catch (err) {
          toast(errText(err.message), "err");
          return;
        }
      }

      if (state.intakeSelectedIds.size === 0 && state.intakeCustom.length === 0) {
        toast(errText("no_services"), "err");
        return;
      }

      const selectedSvcItems = Array.from(state.intakeSelectedIds).map((sid) => {
        const svc = ad.services.find((s) => s.id === sid);
        return svc ? { service_id: svc.id, name: svcName(svc), price: null, currency: "RUB" } : null;
      }).filter(Boolean);
      const pendingItems = [...selectedSvcItems, ...state.intakeCustom];

      const resolveNextPrice = () => {
        const nextItem = pendingItems.find((c) => !c.price);
        if (!nextItem) {
          submitCarOrder(plate, [], pendingItems);
          return;
        }
        openPricePickerModal(nextItem.name, (price, currency) => {
          nextItem.price = price;
          nextItem.currency = currency;
          resolveNextPrice();
        });
      };

      const submitCarOrder = async (carPlate, serviceIds, customServices) => {
        try {
          if (state.intakePaymentType === "debt") {
            if (!state.intakeTaxiParkId) {
              toast(t("choose_taxi_park"), "err");
              return;
            }
            if (!state.intakeDebtorName.trim()) {
              toast(t("debtor_full_name"), "err");
              return;
            }
            if (!state.intakeDebtorPhone.trim()) {
              toast(t("debtor_phone"), "err");
              return;
            }
            const photoEl = document.getElementById("intake-debtor-photo");
            if (!photoEl || !photoEl.files || !photoEl.files[0]) {
              toast(errText("photo_required"), "err");
              return;
            }
          }
          const orderPayload = {
            car_plate: carPlate,
            owner_phone: state.intakeOwnerPhone,
            service_ids: serviceIds,
            custom_services: customServices,
          };
          if (state.intakePaymentType === "debt") {
            const form = new FormData();
            form.append("payload", JSON.stringify({
              ...orderPayload,
              taxi_park_id: state.intakeTaxiParkId,
              debtor_full_name: state.intakeDebtorName,
              debtor_phone: state.intakeDebtorPhone,
            }));
            form.append("photo", document.getElementById("intake-debtor-photo").files[0]);
            await api("/api/admin/orders/debt", { method: "POST", body: form });
          } else {
            await api("/api/admin/orders", {
              method: "POST",
              body: JSON.stringify(orderPayload),
            });
          }
          state.intakePlate = "";
          state.intakeOwnerPhone = "";
          state.intakeSelectedIds.clear();
          state.intakeCustom = [];
          state.intakePaymentType = "cash";
          state.intakeTaxiParkId = null;
          state.intakeDebtorName = "";
          state.intakeDebtorPhone = "";
          toast(t("msg_car_accepted"), "ok");
          state.adminTab = "assign";
          await refreshRoleData();
          render();
        } catch (err) {
          toast(errText(err.message), "err");
        }
      };

      resolveNextPrice();
    };
  }

  function openPricePickerModal(workName, onPicked) {
    openModal(`${t("choose_price_for")}: «${workName}»`, `
      <div class="price-grid">
        ${state.presetPrices.map((p) => `
          <button type="button" class="price-btn" data-price="${p}">${fmtAmt(p)} ${esc(t("rub"))}</button>
        `).join("")}
      </div>
      <div style="margin-top:12px">
        <button type="button" class="btn btn-outline-yellow btn-block" id="btn-price-manual">${esc(t("btn_price_custom"))}</button>
      </div>
      <div id="manual-price-box" class="hidden" style="margin-top:12px">
        <div class="field">
          <input class="input" type="number" id="manual-price-val" placeholder="${esc(t("manual_price_ph"))}" />
        </div>
        <button type="button" class="btn btn-primary btn-block" id="manual-rub">${esc(t("save"))} (${esc(t("rub"))})</button>
      </div>
    `, (bodyEl) => {
      bodyEl.querySelectorAll("[data-price]").forEach((btn) => {
        btn.onclick = () => {
          const val = Number(btn.dataset.price);
          closeModal();
          onPicked(val, "RUB");
        };
      });
      bodyEl.querySelector("#btn-price-manual").onclick = () => {
        bodyEl.querySelector("#manual-price-box").classList.remove("hidden");
        bodyEl.querySelector("#manual-price-val").focus();
      };
      bodyEl.querySelector("#manual-rub").onclick = () => {
        const val = Number(bodyEl.querySelector("#manual-price-val").value);
        if (!Number.isInteger(val) || val <= 0) {
          toast(errText("bad_price"), "err");
          return;
        }
        closeModal();
        onPicked(val, "RUB");
      };
    });
  }

  // ---- 2) Assign Queue (each car's work item separately) ----
  function buildQueueItemEntries(queue) {
    const entries = [];
    for (const order of queue) {
      for (const it of order.items) {
        if (it.status === "in_progress") {
          entries.push({ order, item: it });
        }
      }
    }
    return entries;
  }

  function queueItemServiceKey(item) {
    return item.service_id
      ? `service:${item.service_id}`
      : `custom:${String(item.service_name || "").trim().toLocaleLowerCase()}`;
  }

  function renderAdminAssign(ad) {
    const allEntries = buildQueueItemEntries(ad.queue);
    const serviceOptionsByKey = new Map(ad.services.map((service) => [
      `service:${service.id}`,
      { key: `service:${service.id}`, name: svcName(service) },
    ]));
    for (const { item } of allEntries) {
      const key = queueItemServiceKey(item);
      if (!serviceOptionsByKey.has(key)) {
        serviceOptionsByKey.set(key, { key, name: itemName(item) });
      }
    }
    const serviceOptions = Array.from(serviceOptionsByKey.values())
      .sort((a, b) => a.name.localeCompare(b.name, state.lang));
    if (state.assignServiceFilter && !serviceOptionsByKey.has(state.assignServiceFilter)) {
      state.assignServiceFilter = "";
    }
    const entries = state.assignServiceFilter
      ? allEntries.filter(({ item }) => queueItemServiceKey(item) === state.assignServiceFilter)
      : allEntries;
    const activeOrderIds = new Set(entries.map(({ order }) => order.id));
    const repairingOrderIds = new Set(
      entries.filter(({ item }) => item.worker_id).map(({ order }) => order.id),
    );
    const activeMachineCount = activeOrderIds.size;
    const repairingCount = repairingOrderIds.size;
    const waitingCount = activeMachineCount - repairingCount;
    return `
      <h2 class="section-title">🚘 ${esc(t("nav_assign"))}</h2>
      <div class="field machine-work-filter">
        <label for="assign-service-filter">${esc(t("filter_active_work"))}</label>
        <select class="input" id="assign-service-filter">
          <option value="">${esc(t("all_active_work"))}</option>
          ${serviceOptions.map((option) => `
            <option value="${esc(option.key)}" ${state.assignServiceFilter === option.key ? "selected" : ""}>
              ${esc(option.name)}
            </option>
          `).join("")}
        </select>
      </div>
      <div class="machine-stats-grid">
        <div class="card machine-stat-card">
          <span>${esc(t("active_machines"))}</span>
          <strong class="stat-value">${activeMachineCount}</strong>
        </div>
        <div class="card machine-stat-card machine-stat-repairing">
          <span>${esc(t("repairing_machines"))}</span>
          <strong class="stat-value">${repairingCount}</strong>
        </div>
        <div class="card machine-stat-card machine-stat-waiting">
          <span>${esc(t("waiting_machines"))}</span>
          <strong class="stat-value">${waitingCount}</strong>
        </div>
      </div>
      ${!allEntries.length
        ? `<div class="empty-box">${esc(t("queue_empty"))}</div>`
        : !entries.length
          ? `<div class="empty-box">${esc(t("no_matching_work"))}</div>`
          : `<h3 class="machine-work-count">${esc(t("nav_assign"))} · ${entries.length}</h3>
      ${entries.map(({ order, item }, idx) => {
        const isRepairing = Boolean(item.worker_id);
        return `
          <button type="button" class="queue-btn" data-asg-oid="${order.id}" data-asg-iid="${item.id}">
            <div style="display:flex;align-items:center;gap:12px">
              <span class="queue-num">${idx + 1}</span>
              <div>
                <div style="font-weight:900;font-size:18px">${esc(order.car_plate)}</div>
                ${order.owner_phone ? `<div style="color:var(--text-muted);font-size:13px">📞 +${esc(order.owner_phone)}</div>` : ""}
                <div style="color:var(--text-muted);font-size:13px">
                  ${esc(itemName(item))}${item.worker_name ? ` · 👷 ${esc(item.worker_name)}` : ""}
                </div>
              </div>
            </div>
            <span class="pill ${isRepairing ? "pill-yellow" : "pill-muted"}">
              ${esc(isRepairing ? t("status_repairing") : t("status_not_repairing"))}
            </span>
          </button>
        `;
      }).join("")}`}
    `;
  }

  function bindAdminAssign(ad) {
    const serviceFilter = document.getElementById("assign-service-filter");
    if (serviceFilter) serviceFilter.onchange = () => {
      state.assignServiceFilter = serviceFilter.value;
      render();
    };
    document.querySelectorAll("[data-asg-iid]").forEach((btn) => {
      btn.onclick = () => {
        const order = ad.queue.find((o) => o.id === Number(btn.dataset.asgOid));
        const item = order?.items.find((it) => it.id === Number(btn.dataset.asgIid));
        if (!order || !item) return;

        if (item.worker_id) {
          openModal(`${order.car_plate} — ${itemName(item)}`, `
            <div class="card" style="margin:0">
              <strong>${esc(itemName(item))}</strong> (${fmtAmt(item.price)} ${esc(curLabel(item.currency))})
              <div style="margin-top:8px;color:var(--text-muted)">👷 ${esc(item.worker_name || "-")}</div>
            </div>
          `);
          return;
        }

        openModal(`${order.car_plate} — ${itemName(item)}`, `
          <p style="margin-top:0;font-weight:700">${esc(t("choose_worker"))}:</p>
          <div class="stack">
            ${ad.workers.map((w) => `
              <button type="button" class="pick-btn" data-wid="${w.id}">
                <span>👷 ${esc(w.full_name)} — ${esc(w.specialty)}</span>
                <span class="pill ${w.at_work ? "pill-green" : "pill-muted"}">${esc(w.at_work ? t("at_work_badge") : t("off_work_badge"))}</span>
              </button>
            `).join("")}
          </div>
        `, (bodyEl) => {
          bodyEl.querySelectorAll("[data-wid]").forEach((b) => {
            b.onclick = async () => {
              try {
                await api(`/api/admin/orders/${order.id}/assign`, {
                  method: "POST",
                  body: JSON.stringify({ worker_id: Number(b.dataset.wid), item_ids: [item.id] }),
                });
                closeModal();
                toast(t("msg_assigned"), "ok");
                await refreshRoleData();
                render();
              } catch (err) {
                toast(errText(err.message), "err");
              }
            };
          });
        });
      };
    });
  }

  // ---- 3) Repairing Cars ----
  function renderAdminRepairing(ad) {
    if (!ad.repairing.length) {
      return `<div class="empty-box">${esc(t("no_repairing"))}</div>`;
    }
    return `
      <h2 class="section-title">🛠️ ${esc(t("nav_repairing"))} (${ad.repairing.length})</h2>
      ${ad.repairing.map((order) => {
        const hasReported = order.repairing_items.some((it) => it.worker_reported_done);
        return `
          <div class="card ${hasReported ? "card-alert" : ""}">
            <div class="row-between" style="margin-bottom:10px">
              <span class="plate-badge">🚗 ${esc(order.car_plate)}</span>
            </div>
            ${order.owner_phone ? `<div style="color:var(--text-muted);font-weight:700;margin-bottom:10px">📞 +${esc(order.owner_phone)}</div>` : ""}
            ${order.repairing_items.map((it) => `
              <div class="task-item">
                <div class="row-between" style="margin-bottom:8px">
                  <strong>${esc(itemName(it))} (${fmtAmt(it.price)} ${esc(curLabel(it.currency))})</strong>
                  <span class="pill ${it.worker_reported_done ? "pill-green" : "pill-yellow"}">
                    ${esc(it.worker_reported_done ? t("reported_badge") : t("in_progress_badge"))}
                  </span>
                </div>
                <div style="color:var(--text-muted);font-weight:700;margin-bottom:10px">
                  👷 ${esc(it.worker_name)} (${esc(it.worker_specialty)})
                </div>
                <button type="button" class="btn btn-success btn-block confirm-item-btn" data-itemid="${it.id}">
                  ${esc(t("confirm_worker_done"))}
                </button>
              </div>
            `).join("")}
          </div>
        `;
      }).join("")}
    `;
  }

  function bindAdminRepairing() {
    document.querySelectorAll(".confirm-item-btn").forEach((btn) => {
      btn.onclick = async () => {
        btn.disabled = true;
        try {
          const res = await api(`/api/admin/order-items/${btn.dataset.itemid}/confirm-done`, { method: "POST" });
          toast(res.item.completed_order ? t("msg_car_completed") : t("msg_confirmed_done"), "ok");
          await refreshRoleData();
          render();
        } catch (err) {
          toast(errText(err.message), "err");
          btn.disabled = false;
        }
      };
    });
  }

  // ---- 4) Edit Cars ----
  function renderAdminEditCars(ad) {
    if (!ad.queue.length) return `<div class="empty-box">${esc(t("queue_empty"))}</div>`;
    return `
      <h2 class="section-title">✏️ ${esc(t("nav_edit_cars"))} (${ad.queue.length})</h2>
      ${ad.queue.map((order) => `
        <div class="card">
          <div class="row-between" style="margin-bottom:10px">
            <span class="plate-badge">🚗 ${esc(order.car_plate)}</span>
            <div style="display:flex;gap:6px">
              <button type="button" class="btn btn-secondary btn-sm edit-plate-btn" data-oid="${order.id}">${esc(t("change_plate"))}</button>
              <button type="button" class="btn btn-danger btn-sm del-order-btn" data-oid="${order.id}">🗑️</button>
            </div>
          </div>
          ${order.owner_phone ? `<div style="color:var(--text-muted);font-weight:700;margin-bottom:10px">📞 +${esc(order.owner_phone)}</div>` : ""}
          <div class="stack">
            ${order.items.map((it) => `
              <div class="row-between" style="background:var(--surface-2);padding:10px 12px;border-radius:10px">
                <div>
                  <strong>${it.status === "done" ? "✅" : "🛠️"} ${esc(itemName(it))}</strong>
                  <div style="font-size:13px;color:var(--text-muted)">
                    ${fmtAmt(it.price)} ${esc(curLabel(it.currency))}${it.worker_name ? ` · 👷 ${esc(it.worker_name)}` : ""}
                  </div>
                </div>
                ${it.status === "in_progress" ? `
                  <div style="display:flex;gap:6px">
                    <button type="button" class="btn btn-outline-yellow btn-sm edit-it-price" data-oid="${order.id}" data-iid="${it.id}" data-name="${esc(itemName(it))}">💰</button>
                    <button type="button" class="btn btn-danger btn-sm del-it-btn" data-oid="${order.id}" data-iid="${it.id}">🗑️</button>
                  </div>
                ` : ""}
              </div>
            `).join("")}
            <button type="button" class="btn btn-outline-yellow btn-sm add-order-svc-btn" data-oid="${order.id}">
              ${esc(t("add_work"))}
            </button>
          </div>
        </div>
      `).join("")}
    `;
  }

  function bindAdminEditCars(ad) {
    document.querySelectorAll(".edit-plate-btn").forEach((btn) => {
      btn.onclick = () => {
        const order = ad.queue.find((o) => o.id === Number(btn.dataset.oid));
        openModal(t("change_plate"), `
          <div class="field"><input class="input" id="new-plate-inp" value="${esc(order.car_plate)}" /></div>
          <button type="button" class="btn btn-primary btn-block" id="save-plate-btn">${esc(t("save"))}</button>
        `, (bodyEl) => {
          bodyEl.querySelector("#save-plate-btn").onclick = async () => {
            try {
              await api(`/api/admin/orders/${order.id}/plate`, {
                method: "PUT",
                body: JSON.stringify({ car_plate: bodyEl.querySelector("#new-plate-inp").value }),
              });
              closeModal();
              toast(t("msg_saved"), "ok");
              await refreshRoleData();
              render();
            } catch (err) { toast(errText(err.message), "err"); }
          };
        });
      };
    });

    document.querySelectorAll(".del-order-btn").forEach((btn) => {
      btn.onclick = () => {
        if (!confirm(t("confirm_delete_car"))) return;
        api(`/api/admin/orders/${btn.dataset.oid}`, { method: "DELETE" })
          .then(async () => { toast(t("msg_deleted"), "ok"); await refreshRoleData(); render(); })
          .catch((err) => toast(errText(err.message), "err"));
      };
    });

    document.querySelectorAll(".del-it-btn").forEach((btn) => {
      btn.onclick = async () => {
        try {
          await api(`/api/admin/orders/${btn.dataset.oid}/items/${btn.dataset.iid}`, { method: "DELETE" });
          toast(t("msg_deleted"), "ok");
          await refreshRoleData();
          render();
        } catch (err) { toast(errText(err.message), "err"); }
      };
    });

    document.querySelectorAll(".edit-it-price").forEach((btn) => {
      btn.onclick = () => {
        openPricePickerModal(btn.dataset.name, async (price, currency) => {
          try {
            await api(`/api/admin/orders/${btn.dataset.oid}/items/${btn.dataset.iid}/price`, {
              method: "PUT",
              body: JSON.stringify({ price, currency }),
            });
            toast(t("msg_saved"), "ok");
            await refreshRoleData();
            render();
          } catch (err) { toast(errText(err.message), "err"); }
        });
      };
    });

    document.querySelectorAll(".add-order-svc-btn").forEach((btn) => {
      btn.onclick = () => {
        const oid = Number(btn.dataset.oid);
        const pickedSvc = new Set();
        openModal(t("add_work"), `
          <div class="stack" style="margin-bottom:12px">
            ${ad.services.map((s) => `
              <button type="button" class="pick-btn" data-add-sid="${s.id}">
                <span>${esc(svcName(s))}</span>
              </button>
            `).join("")}
          </div>
          <div class="field">
            <label>${esc(t("custom_services_label"))}</label>
            <input class="input" id="extra-custom-inp" placeholder="${esc(t("custom_services_ph"))}" />
          </div>
          <button type="button" class="btn btn-primary btn-block" id="btn-save-extra-svcs">${esc(t("save"))}</button>
        `, (bodyEl) => {
          bodyEl.querySelectorAll("[data-add-sid]").forEach((b) => {
            b.onclick = () => {
              const sid = Number(b.dataset.addSid);
              if (pickedSvc.has(sid)) { pickedSvc.delete(sid); b.classList.remove("selected"); }
              else { pickedSvc.add(sid); b.classList.add("selected"); }
            };
          });
          bodyEl.querySelector("#btn-save-extra-svcs").onclick = async () => {
            const raw = bodyEl.querySelector("#extra-custom-inp").value.trim();
            let customList = [];
            if (raw) {
              try {
                const res = await api("/api/admin/orders/parse-custom", { method: "POST", body: JSON.stringify({ text: raw }) });
                customList = res.items;
              } catch (err) { toast(errText(err.message), "err"); return; }
            }
            if (!pickedSvc.size && !customList.length) { toast(errText("no_services"), "err"); return; }
            const selectedItems = Array.from(pickedSvc).map((sid) => {
              const svc = ad.services.find((s) => s.id === sid);
              return svc ? { service_id: svc.id, name: svcName(svc), price: null, currency: "RUB" } : null;
            }).filter(Boolean);
            const allExtra = [...selectedItems, ...customList];
            const nextStep = () => {
              const unpriced = allExtra.find((c) => !c.price);
              if (!unpriced) {
                api(`/api/admin/orders/${oid}/items`, {
                  method: "POST",
                  body: JSON.stringify({ service_ids: [], custom_services: allExtra }),
                }).then(async () => {
                  closeModal();
                  toast(t("msg_saved"), "ok");
                  await refreshRoleData();
                  render();
                }).catch((e) => toast(errText(e.message), "err"));
                return;
              }
              openPricePickerModal(unpriced.name, (price, currency) => {
                unpriced.price = price;
                unpriced.currency = currency;
                nextStep();
              });
            };
            closeModal();
            nextStep();
          };
        });
      };
    });
  }

  // ---- 5) Reports & Worker Monthly Stats ----
  function renderReportCard(title, rep) {
    const inc = (rep.income || []).map((r) => `${fmtAmt(r.total)} ${curLabel(r.currency)}`).join(" · ") || `0 ${t("rub")}`;
    return `
      <div class="card">
        <div style="font-weight:800;margin-bottom:8px">${esc(title)}</div>
        <div style="display:flex;justify-content:space-between;margin-bottom:4px">
          <span style="color:var(--text-muted)">${esc(t("arrived_cars"))}:</span>
          <strong>${rep.arrived || 0}</strong>
        </div>
        <div style="display:flex;justify-content:space-between;margin-bottom:8px">
          <span style="color:var(--text-muted)">${esc(t("done_cars"))}:</span>
          <strong>${rep.done || 0}</strong>
        </div>
        <div style="display:flex;justify-content:space-between;align-items:baseline;gap:8px;padding-top:8px;border-top:1px solid var(--border)">
          <span style="color:var(--text-muted)">💰 ${esc(t("income"))}:</span>
          <span class="stat-value" style="font-size:22px">${esc(inc)}</span>
        </div>
        <div style="display:flex;justify-content:space-between;align-items:baseline;gap:8px;margin-top:8px">
          <span style="color:var(--text-muted)">💸 ${esc(t("expenses_total"))}:</span>
          <strong>${fmtAmt(rep.expenses || 0)} ${esc(t("rub"))}</strong>
        </div>
        <div style="display:flex;justify-content:space-between;align-items:baseline;gap:8px;margin-top:4px">
          <span style="color:var(--text-muted)">📈 ${esc(t("profit_after_expenses"))}:</span>
          <span class="stat-value" style="font-size:22px">${fmtAmt(rep.profit || 0)} ${esc(t("rub"))}</span>
        </div>
      </div>
    `;
  }

  function renderAdminReports(ad) {
    return `
      <div class="stats-grid">
        ${renderReportCard(`${t("report_today")} (${ad.today_label})`, ad.reports.today)}
        ${renderReportCard(`${t("report_month")} (${ad.month_label})`, ad.reports.month)}
        ${renderReportCard(t("report_all"), ad.reports.all)}
      </div>
      <h2 class="section-title">${esc(t("workers_month_stats"))}</h2>
      <div class="stack">
        ${ad.workers.map((w) => `
          <button type="button" class="pick-btn wstat-btn" data-wid="${w.id}">
            <span>👷 ${esc(w.full_name)} — ${esc(w.specialty)}</span>
            <span class="pill pill-yellow">📊</span>
          </button>
        `).join("")}
      </div>
    `;
  }

  function bindAdminReports() {
    document.querySelectorAll(".wstat-btn").forEach((btn) => {
      btn.onclick = async () => {
        try {
          const res = await api(`/api/admin/workers/${btn.dataset.wid}/stats`);
          const st = res.stats;
          const inc = (st.income || []).map((r) => `${fmtAmt(r.total)} ${curLabel(r.currency)}`).join(" · ") || "0";
          openModal(`${res.worker.full_name} (${res.month})`, `
            <div class="stack">
              <div class="card" style="margin:0">
                <div>📅 ${esc(t("days_came"))}: <strong>${st.days_came}</strong></div>
                <div>⏱️ ${esc(t("worked_time"))}: <strong>${esc(fmtDur(st.worked_seconds))}</strong></div>
                <div>🚗 ${esc(t("cars_repaired"))}: <strong>${st.cars_done}</strong></div>
                <div style="margin-top:8px">💰 ${esc(t("worker_income"))}: <span class="stat-value" style="font-size:20px">${esc(inc)}</span></div>
              </div>
            </div>
          `);
        } catch (err) { toast(errText(err.message), "err"); }
      };
    });
  }

  // ---- 6) Attendance ----
  function renderAdminAttendance(ad) {
    if (!ad.attendance.length) return `<div class="empty-box">${esc(t("attendance_empty"))}</div>`;
    return `
      <h2 class="section-title">🎥 ${esc(t("nav_attendance"))}</h2>
      ${ad.attendance.map((ev) => `
        <div class="card">
          <div class="row-between">
            <div>
              <strong>${esc(ev.worker_name)}</strong> (${esc(ev.worker_specialty)})
              <div style="color:var(--text-muted);font-size:14px">${esc(ev.event_time_local || "")}</div>
            </div>
            <span class="pill ${ev.event_type === "arrived" ? "pill-green" : "pill-red"}">
              ${esc(ev.event_type === "arrived" ? t("arrived_event") : t("left_event"))}
            </span>
          </div>
          ${ev.event_type === "left" ? `
            <div style="margin-top:8px;font-size:14px;color:var(--text-muted)">
              ⏱️ ${esc(t("worked_time"))}: <strong>${esc(fmtDur(ev.duration_sec))}</strong>
            </div>
          ` : ""}
          ${ev.video_file ? `
            <video class="att-video-player" controls playsinline preload="metadata" src="/api/admin/videos/${encodeURIComponent(ev.video_file)}"></video>
          ` : ""}
        </div>
      `).join("")}
    `;
  }

  // ---- 7) Workers ----
  function renderAdminWorkers(ad) {
    return `
      <div class="section-title">
        <span>👥 ${esc(t("nav_workers"))} (${ad.workers.length})</span>
        <button type="button" class="btn btn-primary btn-sm" id="btn-new-worker">${esc(t("add_worker"))}</button>
      </div>
      <div class="stack">
        ${ad.workers.map((w) => `
          <div class="card" style="margin:0">
            <div class="row-between">
              <div>
                <div style="font-weight:900;font-size:17px">${esc(w.full_name)}</div>
                <div style="color:var(--text-muted)">🔧 ${esc(w.specialty)} · 🔑 <code>${esc(w.login)}</code>${w.phone ? ` · 📱 +${esc(w.phone)}` : ""}</div>
              </div>
              <span class="pill ${w.at_work ? "pill-green" : "pill-muted"}">${esc(w.at_work ? t("at_work_badge") : t("off_work_badge"))}</span>
            </div>
            <div class="btn-row" style="margin-top:10px">
              <button type="button" class="btn btn-secondary btn-sm edit-wrk-btn" data-wid="${w.id}">✏️ ${esc(t("edit_btn"))}</button>
              <button type="button" class="btn btn-danger btn-sm del-wrk-btn" data-wid="${w.id}">🗑️ ${esc(t("delete_btn"))}</button>
            </div>
          </div>
        `).join("")}
      </div>
    `;
  }

  function bindAdminWorkers(ad) {
    const openWorkerForm = (existing = null) => {
      openModal(existing ? t("edit_btn") : t("add_worker"), `
        <form id="worker-form">
          <div class="field"><label>${esc(t("full_name"))}</label><input class="input" id="wf-name" value="${esc(existing ? existing.full_name : "")}" required /></div>
          <div class="field"><label>${esc(t("specialty"))}</label><input class="input" id="wf-spec" value="${esc(existing ? existing.specialty : "")}" required /></div>
          <div class="field"><label>${esc(t("phone_opt"))}</label><input class="input" type="tel" id="wf-phone" value="${esc(existing && existing.phone ? "+" + existing.phone : "")}" placeholder="${esc(t("phone_ph"))}" /></div>
          <div class="field"><label>${esc(t("login_label"))}</label><input class="input" id="wf-login" value="${esc(existing ? existing.login : "")}" required /></div>
          <div class="field"><label>${esc(existing ? t("new_password_opt") : t("password_label"))}</label><input class="input" type="text" id="wf-pw" ${existing ? "" : "required"} /></div>
          <button type="submit" class="btn btn-primary btn-block">${esc(t("save"))}</button>
        </form>
      `, (bodyEl) => {
        bodyEl.querySelector("#worker-form").onsubmit = async (e) => {
          e.preventDefault();
          const payload = {
            full_name: bodyEl.querySelector("#wf-name").value,
            specialty: bodyEl.querySelector("#wf-spec").value,
            phone: bodyEl.querySelector("#wf-phone").value,
            login: bodyEl.querySelector("#wf-login").value,
            password: bodyEl.querySelector("#wf-pw").value,
          };
          try {
            if (existing) {
              await api(`/api/admin/workers/${existing.id}`, { method: "PUT", body: JSON.stringify(payload) });
            } else {
              await api("/api/admin/workers", { method: "POST", body: JSON.stringify(payload) });
            }
            closeModal();
            toast(t("msg_saved"), "ok");
            await refreshRoleData();
            render();
          } catch (err) { toast(errText(err.message), "err"); }
        };
      });
    };

    document.getElementById("btn-new-worker").onclick = () => openWorkerForm(null);
    document.querySelectorAll(".edit-wrk-btn").forEach((btn) => {
      btn.onclick = () => openWorkerForm(ad.workers.find((w) => w.id === Number(btn.dataset.wid)));
    });
    document.querySelectorAll(".del-wrk-btn").forEach((btn) => {
      btn.onclick = async () => {
        if (!confirm(t("confirm_delete_worker"))) return;
        try {
          await api(`/api/admin/workers/${btn.dataset.wid}`, { method: "DELETE" });
          toast(t("msg_deleted"), "ok");
          await refreshRoleData();
          render();
        } catch (err) { toast(errText(err.message), "err"); }
      };
    });
  }

  // ---- 8) Таксопарки и должники ----
  function renderAdminTaxiParks(ad) {
    return `
      <div class="section-title">
        <span>🚕 ${esc(t("nav_taxi_parks"))} (${ad.taxi_parks.length})</span>
        <button type="button" class="btn btn-primary btn-sm" id="btn-new-taxi-park">${esc(t("add_taxi_park"))}</button>
      </div>
      <div class="stack">
        ${ad.taxi_parks.map((park) => `
          <div class="card" style="margin:0">
            <div class="row-between">
              <strong style="font-size:17px">${esc(park.name)}</strong>
              <button type="button" class="btn btn-danger btn-sm del-taxi-park-btn" data-pid="${park.id}">🗑️ ${esc(t("delete_btn"))}</button>
            </div>
          </div>
        `).join("") || `<div class="card">${esc(t("choose_taxi_park"))}</div>`}
      </div>
    `;
  }

  function renderAdminExpenses(ad) {
    const expenses = ad.expenses || [];
    return `
      <div class="section-title">
        <span>💸 ${esc(t("nav_expenses"))} (${expenses.length})</span>
      </div>
      <form id="expense-form" class="card">
        <div class="field">
          <label for="expense-name">${esc(t("expense_name"))}</label>
          <input class="input" id="expense-name" maxlength="100" required />
        </div>
        <div class="field">
          <label for="expense-amount">${esc(t("expense_amount"))}</label>
          <input class="input" id="expense-amount" type="number" min="1" step="1" required />
        </div>
        <button type="submit" class="btn btn-primary btn-block">${esc(t("add_expense"))}</button>
      </form>
      <div class="stack">
        ${expenses.map((expense) => `
          <div class="card" style="margin:0">
            <div class="row-between">
              <div>
                <strong style="font-size:17px">${esc(expense.name)}</strong>
                <div class="stat-value" style="font-size:20px">${fmtAmt(expense.amount)} ${esc(t("rub"))}</div>
              </div>
              <button type="button" class="btn btn-secondary btn-sm edit-expense-btn" data-expense-id="${expense.id}">
                ✏️ ${esc(t("edit_btn"))}
              </button>
            </div>
          </div>
        `).join("") || `<div class="card">${esc(t("no_data"))}</div>`}
      </div>
    `;
  }

  function bindAdminExpenses(ad) {
    async function saveExpense(form, expenseId = null) {
      const name = form.querySelector("#expense-name").value.trim();
      const amount = form.querySelector("#expense-amount").value;
      try {
        await api(expenseId ? `/api/admin/expenses/${expenseId}` : "/api/admin/expenses", {
          method: expenseId ? "PUT" : "POST",
          body: JSON.stringify({ name, amount }),
        });
        if (expenseId) closeModal();
        toast(t("msg_saved"), "ok");
        await refreshRoleData();
        render();
      } catch (err) {
        toast(errText(err.message), "err");
      }
    }

    document.getElementById("expense-form").onsubmit = (event) => {
      event.preventDefault();
      saveExpense(event.currentTarget);
    };

    document.querySelectorAll(".edit-expense-btn").forEach((btn) => {
      btn.onclick = () => {
        const expense = (ad.expenses || []).find((item) => item.id === Number(btn.dataset.expenseId));
        if (!expense) return;
        openModal(t("edit_btn"), `
          <form id="expense-edit-form">
            <div class="field">
              <label for="expense-name">${esc(t("expense_name"))}</label>
              <input class="input" id="expense-name" maxlength="100" value="${esc(expense.name)}" required />
            </div>
            <div class="field">
              <label for="expense-amount">${esc(t("expense_amount"))}</label>
              <input class="input" id="expense-amount" type="number" min="1" step="1" value="${expense.amount}" required />
            </div>
            <button type="submit" class="btn btn-primary btn-block">${esc(t("save"))}</button>
          </form>
        `, (bodyEl) => {
          bodyEl.querySelector("#expense-edit-form").onsubmit = (event) => {
            event.preventDefault();
            saveExpense(event.currentTarget, expense.id);
          };
        });
      };
    });
  }

  function bindAdminTaxiParks(ad) {
    document.getElementById("btn-new-taxi-park").onclick = () => {
      openModal(t("add_taxi_park"), `
        <form id="taxi-park-form">
          <div class="field">
            <label>${esc(t("taxi_park_name"))}</label>
            <input class="input" id="taxi-park-name" required />
          </div>
          <button type="submit" class="btn btn-primary btn-block">${esc(t("save"))}</button>
        </form>
      `, (bodyEl) => {
        bodyEl.querySelector("#taxi-park-form").onsubmit = async (e) => {
          e.preventDefault();
          const name = bodyEl.querySelector("#taxi-park-name").value.trim();
          try {
            await api("/api/admin/taxi-parks", {
              method: "POST",
              body: JSON.stringify({ name }),
            });
            closeModal();
            toast(t("msg_saved"), "ok");
            await refreshRoleData();
            render();
          } catch (err) {
            toast(errText(err.message), "err");
          }
        };
      });
    };
    document.querySelectorAll(".del-taxi-park-btn").forEach((btn) => {
      btn.onclick = async () => {
        if (!confirm(t("confirm_delete_service"))) return;
        try {
          await api(`/api/admin/taxi-parks/${btn.dataset.pid}`, { method: "DELETE" });
          toast(t("msg_deleted"), "ok");
          await refreshRoleData();
          render();
        } catch (err) {
          toast(errText(err.message), "err");
        }
      };
    });
  }

  function renderAdminDebtors(ad) {
    const report = ad.debt_report || { summary: { debtor_count: 0, debt_total: 0 }, debtors: [] };
    return `
      <div class="section-title">
        <span>💳 ${esc(t("nav_debtors"))}</span>
      </div>
      <div class="debt-park-filter-scroll" role="group" aria-label="Фильтр по таксопаркам" tabindex="0">
        <button type="button" class="nav-tile ${state.debtParkFilter === null ? "active" : ""}" data-debt-park="">
          <span class="nav-icon">📊</span>
          <span class="nav-label">Все таксопарки</span>
        </button>
        ${ad.taxi_parks.map((park) => `
          <button type="button" class="nav-tile ${String(state.debtParkFilter) === String(park.id) ? "active" : ""}" data-debt-park="${park.id}">
            <span class="nav-icon">🚕</span>
            <span class="nav-label">${esc(park.name)}</span>
          </button>
        `).join("")}
      </div>
      <div class="nav-grid" style="margin-bottom:14px">
        <div class="card" style="margin:0">
          <div style="color:var(--text-muted);font-weight:700">${esc(t("debtor_count"))}</div>
          <div style="font-size:24px;font-weight:900">${Number(report.summary.debtor_count || 0)}</div>
        </div>
        <div class="card" style="margin:0">
          <div style="color:var(--text-muted);font-weight:700">${esc(t("debt_total"))}</div>
          <div style="font-size:24px;font-weight:900">${fmtAmt(report.summary.debt_total || 0)} ₽</div>
        </div>
      </div>
      <div class="stack">
        ${report.debtors.map((debtor) => `
          <button type="button" class="card debtor-list-item" data-debtor-id="${debtor.id}">
            <div style="font-weight:900;font-size:17px">${esc(debtor.full_name)}</div>
            <div style="color:var(--text-muted);font-weight:700">📞 +${esc(debtor.phone)} · 🚕 ${esc(debtor.taxi_park_name)}</div>
            <div style="font-weight:900;color:var(--yellow);margin-top:8px">${fmtAmt(debtor.debt_total)} ₽</div>
          </button>
        `).join("") || `<div class="card">Должников нет.</div>`}
      </div>
    `;
  }

  function openDebtorDetails(debtorId) {
    openModal(t("debtor_details"), `<div class="card">${esc(t("loading"))}</div>`, async (body, closeFn) => {
      try {
        const { debtor } = await api(`/api/admin/debtors/${debtorId}`);
        const photoUrl = `/api/admin/debtors/${debtorId}/photo`;
        const debtStatus = (status) => ({
          open: t("debt_open"),
          partial: t("debt_partial"),
          paid: t("debt_paid_status"),
        }[status] || status);
        const balance = debtor.debts.reduce(
          (sum, debt) => sum + Number(debt.amount) - Number(debt.paid_amount), 0,
        );
        body.innerHTML = `
          <div class="debtor-details">
            ${debtor.has_photo
              ? `<button type="button" class="debtor-photo-trigger" aria-label="${esc(t("photo_view"))}">
                  <img class="debtor-detail-photo" src="${photoUrl}" alt="${esc(debtor.full_name)}" />
                </button>`
              : `<div class="debtor-photo-empty">${esc(t("debtor_photo_unavailable"))}</div>`}
            <div class="card debtor-info-card">
              <div><strong>${esc(debtor.full_name)}</strong></div>
              <div>📞 +${esc(debtor.phone)}</div>
              <div>🚕 ${esc(debtor.taxi_park_name)}</div>
              <div>${esc(t("debt_remaining"))}: <strong>${fmtAmt(balance)} ₽</strong></div>
              <button type="button" class="btn btn-primary btn-block" id="debtor-payment-start" ${balance <= 0 ? "disabled" : ""}>
                ${esc(t("mark_debt_paid"))}
              </button>
              <div class="debtor-payment-panel hidden" id="debtor-payment-panel"></div>
            </div>
            <h4>${esc(t("debtor_order"))} (${debtor.debts.length})</h4>
            ${debtor.debts.map((debt) => `
              <div class="card debtor-debt-card">
                <div class="row-between">
                  <strong>#${Number(debt.order_id)} · ${esc(debt.car_plate)}</strong>
                  <span class="pill">${esc(debtStatus(debt.status))}</span>
                </div>
                <div>${esc(t("debt_amount"))}: ${fmtAmt(debt.amount)} ₽</div>
                <div>${esc(t("debt_paid"))}: ${fmtAmt(debt.paid_amount)} ₽</div>
                <div>${esc(t("debt_remaining"))}: <strong>${fmtAmt(Number(debt.amount) - Number(debt.paid_amount))} ₽</strong></div>
                <div class="debtor-debt-date">${esc(debt.order_created_at)}</div>
                <div class="debtor-services">
                  <strong>${esc(t("debtor_services"))}:</strong>
                  ${debt.services.map((service) => `
                    <div>${esc(service.service_name)} — ${fmtAmt(service.price)} ${esc(curLabel(service.currency))}</div>
                  `).join("")}
                </div>
              </div>
            `).join("") || `<div class="card">${esc(t("no_data"))}</div>`}
          </div>
        `;
        const photoButton = body.querySelector(".debtor-photo-trigger");
        if (photoButton) {
          const image = photoButton.querySelector("img");
          image.onerror = () => {
            photoButton.outerHTML = `<div class="debtor-photo-empty">${esc(t("photo_loading_failed"))}</div>`;
          };
          photoButton.onclick = () => openFullscreenPhoto(photoUrl, debtor.full_name);
        }
        const paymentStart = body.querySelector("#debtor-payment-start");
        const paymentPanel = body.querySelector("#debtor-payment-panel");
        if (paymentStart && paymentPanel && balance > 0) {
          paymentStart.onclick = () => {
            paymentPanel.innerHTML = `
              <div class="debtor-payment-choices">
                <button type="button" class="btn btn-secondary btn-sm" data-payment-mode="all">${esc(t("pay_all_debt"))}</button>
                <button type="button" class="btn btn-secondary btn-sm" data-payment-mode="partial">${esc(t("pay_part_debt"))}</button>
              </div>
              <div class="debtor-payment-entry hidden" id="debtor-payment-entry"></div>
              <button type="button" class="btn btn-secondary btn-sm" id="debtor-payment-cancel">${esc(t("cancel"))}</button>
            `;
            paymentPanel.classList.remove("hidden");
            paymentStart.classList.add("hidden");

            paymentPanel.querySelectorAll("[data-payment-mode]").forEach((choice) => {
              choice.onclick = () => {
                const isFullPayment = choice.dataset.paymentMode === "all";
                const entry = paymentPanel.querySelector("#debtor-payment-entry");
                entry.innerHTML = isFullPayment
                  ? `<div class="debtor-payment-confirmation">${esc(t("payment_confirmation", { amount: fmtAmt(balance) }))}</div>`
                  : `<label class="debtor-payment-label" for="debtor-payment-amount">${esc(t("payment_amount"))}</label>
                     <input class="input" type="number" id="debtor-payment-amount" min="1" max="${balance}" step="1" inputmode="numeric" required />`;
                entry.innerHTML += `
                  <button type="button" class="btn btn-primary btn-block" id="debtor-payment-confirm">${esc(t("confirm_payment"))}</button>
                `;
                entry.classList.remove("hidden");
                paymentPanel.querySelectorAll("[data-payment-mode]").forEach((button) => {
                  button.classList.toggle("btn-primary", button === choice);
                  button.classList.toggle("btn-secondary", button !== choice);
                });
                paymentPanel.querySelector("#debtor-payment-confirm").onclick = async (event) => {
                  const confirmButton = event.currentTarget;
                  let payload;
                  if (isFullPayment) {
                    payload = { all: true };
                  } else {
                    const input = paymentPanel.querySelector("#debtor-payment-amount");
                    const amount = Number(input.value);
                    if (!Number.isSafeInteger(amount) || amount <= 0) {
                      toast(errText("invalid_payment_amount"), "err");
                      return;
                    }
                    if (amount > balance) {
                      toast(errText("amount_exceeds_balance"), "err");
                      return;
                    }
                    payload = { amount };
                  }
                  confirmButton.disabled = true;
                  try {
                    const result = await api(`/api/admin/debtors/${debtorId}/payments`, {
                      method: "POST",
                      body: JSON.stringify(payload),
                    });
                    closeFn();
                    toast(t("debt_payment_success", { amount: fmtAmt(result.paid_amount) }));
                    try {
                      const suffix = state.debtParkFilter ? `?park_id=${state.debtParkFilter}` : "";
                      const report = await api(`/api/admin/debtors${suffix}`);
                      state.adminData.debt_report = report.report;
                      render();
                      openDebtorDetails(debtorId);
                    } catch (refreshError) {
                      toast(errText(refreshError.message), "err");
                    }
                  } catch (err) {
                    confirmButton.disabled = false;
                    toast(errText(err.message), "err");
                  }
                };
              };
            });
            paymentPanel.querySelector("#debtor-payment-cancel").onclick = () => {
              paymentPanel.innerHTML = "";
              paymentPanel.classList.add("hidden");
              paymentStart.classList.remove("hidden");
            };
          };
        }
      } catch (err) {
        closeFn();
        toast(errText(err.message), "err");
      }
    });
  }

  function bindAdminDebtors(ad) {
    document.querySelectorAll("[data-debt-park]").forEach((btn) => {
      btn.onclick = async () => {
        state.debtParkFilter = btn.dataset.debtPark ? Number(btn.dataset.debtPark) : null;
        try {
          const suffix = state.debtParkFilter ? `?park_id=${state.debtParkFilter}` : "";
          const res = await api(`/api/admin/debtors${suffix}`);
          state.adminData.debt_report = res.report;
          render();
        } catch (err) {
          toast(errText(err.message), "err");
        }
      };
    });
    document.querySelectorAll("[data-debtor-id]").forEach((card) => {
      card.onclick = () => openDebtorDetails(Number(card.dataset.debtorId));
    });
  }

  // ---- 8) Services ----
  function renderAdminServices(ad) {
    return `
      <div class="section-title">
        <span>🧾 ${esc(t("nav_services"))} (${ad.services.length})</span>
        <button type="button" class="btn btn-primary btn-sm" id="btn-new-svc">${esc(t("add_service"))}</button>
      </div>
      <div class="stack">
        ${ad.services.map((s) => `
          <div class="card" style="margin:0">
            <div class="row-between">
              <div>
                <div style="font-weight:900;font-size:17px">${esc(svcName(s))}</div>
              </div>
            </div>
            <div class="btn-row" style="margin-top:10px">
              <button type="button" class="btn btn-secondary btn-sm edit-svc-btn" data-sid="${s.id}">✏️ ${esc(t("edit_btn"))}</button>
              <button type="button" class="btn btn-danger btn-sm del-svc-btn" data-sid="${s.id}">🗑️ ${esc(t("delete_btn"))}</button>
            </div>
          </div>
        `).join("")}
      </div>
    `;
  }

  function bindAdminServices(ad) {
    const openServiceForm = (existing = null) => {
      openModal(existing ? t("edit_btn") : t("add_service"), `
        <form id="svc-form">
          <div class="field"><label>${esc(t("name_ru"))}</label><input class="input" id="sf-name" lang="ru" spellcheck="true" value="${esc(existing ? (existing.name_ru || existing.name) : "")}" required /></div>
          <button type="submit" class="btn btn-primary btn-block">${esc(t("save"))}</button>
        </form>
      `, (bodyEl) => {
        bodyEl.querySelector("#svc-form").onsubmit = async (e) => {
          e.preventDefault();
          const payload = {
            name_ru: bodyEl.querySelector("#sf-name").value.trim(),
            currency: "RUB",
          };
          try {
            if (existing) {
              await api(`/api/admin/services/${existing.id}`, { method: "PUT", body: JSON.stringify(payload) });
            } else {
              await api("/api/admin/services", { method: "POST", body: JSON.stringify(payload) });
            }
            closeModal();
            toast(t("msg_saved"), "ok");
            await refreshRoleData();
            render();
          } catch (err) { toast(errText(err.message), "err"); }
        };
      });
    };

    document.getElementById("btn-new-svc").onclick = () => openServiceForm(null);
    document.querySelectorAll(".edit-svc-btn").forEach((btn) => {
      btn.onclick = () => openServiceForm(ad.services.find((s) => s.id === Number(btn.dataset.sid)));
    });
    document.querySelectorAll(".del-svc-btn").forEach((btn) => {
      btn.onclick = async () => {
        if (!confirm(t("confirm_delete_service"))) return;
        try {
          await api(`/api/admin/services/${btn.dataset.sid}`, { method: "DELETE" });
          toast(t("msg_deleted"), "ok");
          await refreshRoleData();
          render();
        } catch (err) { toast(errText(err.message), "err"); }
      };
    });
  }

  function render() {
    document.documentElement.lang = state.lang;
    if (!state.user) renderLogin();
    else if (state.user.role === "admin") renderAdmin();
    else renderWorker();
  }

  boot();
})();
