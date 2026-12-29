# Управление задачами через GPIO

## Структура

- button.py — графический эмулятор физической кнопки.
- gpio_handler.py — обработчик событий GPIO.
- demo.py — пример интеграции с интерфейсом Tkinter.

## Подготовка окружения

Из корневой директории проекта выполнить:

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

Предварительно необходимо установить и запустить
эмулятор GPIO согласно инструкции в gpio-sim/README.md.

## Запуск демонстрации

Первый терминал:

```bash
source .venv/bin/activate
python src/demo.py
```

Второй терминал:

```bash
source .venv/bin/activate
python src/button.py
```
---
Или одним скриптом:

```bash
source .venv/bin/activate
python src/run.py
```

## Управление

| Действие | Результат |
|---|---|
| Нажатие менее 1 секунды | Выполнение задачи |
| Нажатие от 1 секунды | Переход к следующей задаче |

Действие выполняется при отпускании кнопки.

## Интеграция с основным интерфейсом

В файле интерфейса внутри директории src импортировать
класс GPIOHandler.

```python
from gpio_handler import GPIOHandler

gpio = GPIOHandler(
    on_short=complete_task,
    on_long=next_task
)

def check_gpio():
    gpio.poll()
    root.after(20, check_gpio)

check_gpio()
```

Перед созданием обработчика необходимо определить:

- complete_task() — функция выполнения выбранной задачи.
- next_task() — функция переключения задачи.
- root — главное окно Tkinter.

При закрытии приложения необходимо вызвать gpio.close()
для освобождения линии GPIO.

## Параметры GPIOHandler

| Параметр | По умолчанию | Назначение |
|---|---|---|
| chip | /dev/gpiochip0 | GPIO-контроллер |
| button | 17 | Номер линии |
| hold_time | 0.5 | Порог удержания в секундах |
| on_short | Обязательный | Короткое нажатие |
| on_long | Обязательный | Длинное нажатие |

## Ограничения

- Одновременно линию GPIO может занимать только один обработчик.
- В демонстрации задачи хранятся в оперативной памяти.
- button.py настроен на gpio-sim.0 и gpiochip0.
