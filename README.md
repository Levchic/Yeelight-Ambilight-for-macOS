# 🎨 Yeelight Ambilight for macOS

Превращает заднюю RGB-подсветку **Yeelight LED Monitor Light Bar Pro** в ambilight — цвет лампы синхронизируется с содержимым экрана в реальном времени.

На Windows это делают Razer Chroma / Overwolf, на macOS — не было ничего. Этот скрипт решает проблему.

![demo](docs/demo.gif)

## Совместимость

- ✅ Yeelight LED Monitor Light Bar Pro (модель `lamp15`)
- ✅ macOS 12+
- ✅ Apple Silicon и Intel
- ✅ Обычные и Retina-дисплеи
- ✅ BetterDisplay, внешние мониторы

## Установка

**1. Клонируй репозиторий:**
```bash
git clone https://github.com/YOUR_USERNAME/yeelight-ambilight.git
cd yeelight-ambilight
```

**2. Создай виртуальное окружение и установи зависимости:**
```bash
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
```

**3. Включи LAN Control на лампе:**

В приложении Yeelight → устройство → настройки → **LAN Control** (включить).

**4. Узнай IP лампы:**
```bash
python3 -c "from yeelight import discover_bulbs; print(discover_bulbs())"
```

**5. Укажи IP в настройках скрипта** (`ambilight.py`, строка `LAMP_IP`).

**6. Разреши захват экрана:**

Системные настройки → Конфиденциальность и безопасность → Запись экрана → добавить Terminal.

## Запуск

```bash
source venv/bin/activate
python3 ambilight.py
```

Для остановки — `Ctrl+C`. Лампа вернётся к тёплому белому.

## Настройки

Все параметры в начале `ambilight.py`:

| Параметр | По умолчанию | Описание |
|---|---|---|
| `LAMP_IP` | `192.168.0.169` | IP лампы в локальной сети |
| `INTERVAL` | `0.3` | Секунд между обновлениями (меньше = быстрее) |
| `TOP_STRIP` | `0.20` | Доля экрана для захвата (верхние 20%) |
| `SMOOTHING` | `0.3` | Плавность перехода (0 = резко, 1 = очень плавно) |
| `BRIGHTNESS` | `90` | Яркость задней подсветки (1–100) |
| `KEEPALIVE_INTERVAL` | `30` | Секунд до keepalive-команды при статичном экране |

## Как это работаетЭкран macOS

↓  Quartz CoreGraphics (нативный захват)

Верхняя полоса пикселей

↓  Среднее RGB + сглаживание

Yeelight LAN API → bg_set_rgb

↓

Задняя RGB-подсветка лампы Захват через `Quartz.CGWindowListCreateImage` — работает корректно с Display P3, BetterDisplay и виртуальными дисплеями, в отличие от `PIL.ImageGrab`.

## Зависимости

- Python 3.10+
- `yeelight` — LAN API
- `pyobjc-framework-Quartz` — захват экрана
- `numpy` — усреднение цвета
- `pillow` — вспомогательная обработка

## Лицензия

MIT
