from .options import TEXTS

# Each line contains a key followed by Ukrainian, English, German and Russian.
_STRINGS = """
recent|Останні події|Recent events|Letzte Ereignisse|Недавние события
home|Огляд|Overview|Übersicht|Обзор
network|Мережа|Network|Netzwerk|Сеть
audit|Аудит безпеки|Security audit|Sicherheitscheck|Аудит защиты
scan|Сканер|Scanner|Scanner|Сканер
history|Історія|History|Verlauf|История
events|Журнал подій|Event log|Ereignisse|Журнал событий
prefs|Налаштування|Settings|Einstellungen|Настройки
download|Отримання|Download|Download|Получение
upload|Надсилання|Upload|Upload|Отправка
traffic|Мережевий трафік|Network traffic|Datenverkehr|Трафик сети
live|Моніторинг|Monitoring|Überwachung|Мониторинг
local|Цей комп’ютер|This computer|Dieser Computer|Этот компьютер
connections|З’єднання|Connections|Verbindungen|Подключения
interfaces|Інтерфейси|Interfaces|Schnittstellen|Интерфейсы
interface|Інтерфейс|Interface|Schnittstelle|Интерфейс
all|Усі інтерфейси|All interfaces|Alle Schnittstellen|Все интерфейсы
process|Процес|Process|Prozess|Процесс
address|Локальна адреса|Local address|Lokale Adresse|Локальный адрес
remote|Віддалена адреса|Remote address|Gegenstelle|Удалённый адрес
received|Отримано|Received|Empfangen|Получено
sent|Надіслано|Sent|Gesendet|Отправлено
check|Перевірка|Check|Prüfung|Проверка
advice|Рекомендація|Recommendation|Empfehlung|Рекомендация
run|Перевірити зараз|Check now|Jetzt prüfen|Проверить
firewall|Брандмауер|Firewall|Firewall|Брандмауэр
antivirus|Антивірус|Antivirus|Virenschutz|Антивирус
updates|Оновлення у кеші|Cached updates|Updates im Cache|Обновления в кеше
startup|Автозапуск|Startup apps|Autostart|Автозагрузка
listeners|TCP-порти в режимі очікування|TCP listeners|TCP-Listener|Слушающие порты TCP
services|Служби|Services|Dienste|Службы
enabled|Увімкнено|Enabled|Aktiv|Включено
disabled|Вимкнено|Disabled|Inaktiv|Отключено
cached|У кеші немає|None cached|Keine im Cache|Нет в кеше
review|Переглянути|Review|Prüfen|Проверить
unknown|Немає даних|Unavailable|Unbekannt|Нет данных
info|Відомості|Details|Details|Данные
added|Додано|Added|Hinzugefügt|Добавлено
removed|Видалено|Removed|Entfernt|Удалено
changed|Змінено|Changed|Geändert|Изменено
tip_firewall|Перевір активні профілі в системних налаштуваннях.|Review active profiles in system settings.|Aktive Profile in den Systemeinstellungen prüfen.|Проверь активные профили в настройках системы.
tip_antivirus|Перевір захист у реальному часі у своєму антивірусі.|Check real-time protection in your antivirus app.|Echtzeitschutz im Virenschutz prüfen.|Проверь защиту в реальном времени в антивирусе.
tip_updates|Перевір свіжі дані в центрі оновлень ОС.|Check for current updates in your OS updater.|Im System nach aktuellen Updates suchen.|Проверь наличие обновлений в центре обновлений ОС.
tip_startup|Переглянь незнайомі програми, особливо з тимчасових папок.|Review unfamiliar apps, especially those in temporary folders.|Unbekannte Programme in temporären Ordnern prüfen.|Проверь незнакомые программы из временных папок.
tip_listeners|Звір служби з тими, які ти використовуєш.|Review which local services you need.|Benötigte lokale Dienste prüfen.|Проверь, какие локальные службы тебе нужны.
when|Дата й час|Date and time|Zeitpunkt|Дата и время
type|Тип|Type|Typ|Тип
report_title|Назва|Title|Name|Название
message|Повідомлення|Message|Nachricht|Сообщение
compare|Порівняти два|Compare two|Zwei vergleichen|Сравнить два
view|Переглянути|View|Anzeigen|Посмотреть
export|Експорт|Export|Export|Экспорт
before|Раніше|Before|Vorher|Ранее
after|Тепер|After|Nachher|Теперь
same|Змін немає|No changes|Keine Änderungen|Нет изменений
choose|Виділи два звіти одного типу з Ctrl.|Ctrl-click two reports of the same type.|Zwei gleichartige Berichte mit Strg anklicken.|Выбери два отчёта одного типа с Ctrl.
theme|Тема|Theme|Design|Тема
dark|Темна|Dark|Dunkel|Тёмная
light|Світла|Light|Hell|Светлая
interval|Оновлення графіка (с)|Refresh interval (s)|Intervall (s)|Обновление графика (с)
retention|Зберігати історію (днів)|History retention (days)|Aufbewahrung (Tage)|Хранить историю (дней)
notify|Системні сповіщення|Desktop notifications|Benachrichtigungen|Системные уведомления
apply|Застосувати|Apply|Anwenden|Применить
restart|Мова зміниться після перезапуску.|Language changes after restart.|Sprachwechsel nach Neustart.|Язык изменится после перезапуска.
working|Перевіряю…|Checking…|Prüfung läuft…|Проверяю…
partial|Часткові дані|Partial data|Teildaten|Частичные данные
empty|Поки немає записів|No entries yet|Noch keine Einträge|Пока нет записей
now|Зараз|Now|Jetzt|Сейчас
seconds|с|s|s|с
ok|Збережено|Saved|Gespeichert|Сохранено
loading_data|Очікування даних|Waiting for data|Warten auf Daten|Ожидание данных
notray|Системний трей недоступний. Події залишаються в журналі.|No system tray. Alerts stay in the event log.|Keine Taskleiste. Meldungen bleiben im Protokoll.|Трей недоступен. События остаются в журнале.
audit_note|Лише читання. Вибери рядок для деталей.|Read only. Select a row for details.|Nur lesend. Zeile für Details wählen.|Только чтение. Выбери строку для подробностей.
socket_note|ОС може приховувати процеси інших користувачів.|The OS may hide other users’ processes.|Fremde Prozesse können verborgen sein.|ОС может скрывать чужие процессы.
"""
for line in _STRINGS.strip().splitlines():
    key, *translations = line.split("|")
    for lang, value in zip(("uk", "en", "de", "ru"), translations, strict=True):
        TEXTS[lang][key] = value
