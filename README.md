# Задание 6. Каналы, контекст, deadlock (Python)

В данном задании требовалось разобрать поведение каналов (на примере Python), изучить виды контекста и исследовать случаи возникновения deadlock. В качестве аналога Go-каналов используется `queue.Queue`.

## Состав папки

| Файл | Назначение |
|---|---|
| `channel_cases.py` | Поведение «каналов»: nil, closed, not-nil not-closed |
| `context_types.py` | Виды контекста: `threading.local`, `contextvars`, `asyncio` таймауты и отмена |
| `deadlock_examples.py` | Случаи deadlock: блокировки, очередь, join, asyncio |

## Запуск

```bash
python 06_python_concurrency/channel_cases.py
python 06_python_concurrency/context_types.py
python 06_python_concurrency/deadlock_examples.py
```

## Соответствие требованиям задания

### 1. Поведение каналов
Реализовано в `channel_cases.py`:
- **Nil channel** (эмуляция `None`): при попытке вызова методов возникает `AttributeError`, что семантически аналогично блокировке или панике в Go (зависит от операции).
- **Closed channel** (эмуляция через сентинел `None`): запись разрешена, но потребитель должен игнорировать данные после сентинела. Чтение не блокируется и возвращает `None`.
- **Not-nil not-closed channel** (эмуляция `queue.Queue` с `maxsize`): 
  - запись блокируется при заполнении буфера (эмулируется через `timeout` и `queue.Full`);
  - чтение блокируется при пустом буфере (эмулируется через `timeout` и `queue.Empty`).

### 2. Виды контекста
Реализовано в `context_types.py`:
- `threading.local` — данные, привязанные к потоку.
- `contextvars.ContextVar` — контекстные переменные (request-scoped данные).
- Таймауты и отмена операций — `asyncio.wait_for`, `asyncio.Task.cancel()`.
- Дедлайн — ручная проверка времени через `time.monotonic()`.

### 3. Случаи deadlock
Реализовано в `deadlock_examples.py`:
1. **Разный порядок захвата блокировок** — классическая взаимная блокировка двух потоков.
2. **Переполнение очереди** — producer блокируется на `q.put()`, так как нет consumer'а (вызывается `queue.Full`).
3. **Join из того же потока** — попытка потока присоединиться к самому себе, вызывающая `RuntimeError`.
4. **Незавершенный await в asyncio** — зависание корутины, прерываемое через `asyncio.wait_for()`.
