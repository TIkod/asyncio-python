"""
===================================================================================
                    ПОЛНОЕ РУКОВОДСТВО ПО ASYNCIO В PYTHON ОТ TICODE
                                https://ticode.online/
===================================================================================

Asyncio - это библиотека для написания асинхронного кода с использованием 
синтаксиса async/await. Она позволяет выполнять множество задач конкурентно 
(не параллельно!) в одном потоке.

КЛЮЧЕВЫЕ КОНЦЕПЦИИ:
-------------------
1. Корутины (Coroutines) - функции, объявленные с async def
2. Event Loop - цикл событий, который управляет выполнением корутин
3. Tasks - обёртки над корутинами для конкурентного выполнения
4. Future - объект, представляющий результат, который будет получен в будущем
5. await - ключевое слово для ожидания завершения асинхронной операции

КОГДА ИСПОЛЬЗОВАТЬ ASYNCIO:
---------------------------
✓ I/O-bound операции (сеть, файлы, базы данных)
✓ Множество одновременных подключений (веб-серверы, чат-боты)
✓ Веб-скрейпинг множества страниц
✓ API запросы к множеству сервисов

✗ CPU-bound операции (используйте multiprocessing)
✗ Простые скрипты без I/O операций
===================================================================================
"""

import asyncio
import time
from typing import List
import random


# ===================================================================================
# РАЗДЕЛ 1: ОСНОВЫ - КОРУТИНЫ И ASYNC/AWAIT
# ===================================================================================

print("\n" + "="*80)
print("РАЗДЕЛ 1: ОСНОВЫ КОРУТИН")
print("="*80)

# Простая корутина
async def simple_coroutine():
    """
    Корутина - это функция, объявленная с async def.
    Она не выполняется сразу при вызове, а возвращает coroutine object.
    """
    print("Корутина начала работу")
    await asyncio.sleep(1)  # await приостанавливает выполнение на 1 секунду
    print("Корутина завершила работу")
    return "Результат корутины"


async def demo_basic_coroutine():
    """Демонстрация базового использования корутин"""
    print("\n--- Пример 1.1: Простой вызов корутины ---")
    result = await simple_coroutine()
    print(f"Получен результат: {result}")


# Корутина с параметрами
async def greet(name: str, delay: float):
    """Корутина с параметрами"""
    print(f"Привет, {name}! Начинаю обработку...")
    await asyncio.sleep(delay)
    print(f"Обработка для {name} завершена!")
    return f"Готово для {name}"


async def demo_coroutine_with_params():
    """Демонстрация корутин с параметрами"""
    print("\n--- Пример 1.2: Корутины с параметрами ---")
    result = await greet("Алексей", 1.5)
    print(f"Результат: {result}")


# ===================================================================================
# РАЗДЕЛ 2: КОНКУРЕНТНОЕ ВЫПОЛНЕНИЕ - TASKS
# ===================================================================================

print("\n" + "="*80)
print("РАЗДЕЛ 2: КОНКУРЕНТНОЕ ВЫПОЛНЕНИЕ С TASKS")
print("="*80)


async def task_worker(task_id: int, duration: float):
    """Имитация работы задачи"""
    print(f"  Задача {task_id} начала работу (продолжительность: {duration:.2f}с)")
    await asyncio.sleep(duration)
    print(f"  Задача {task_id} завершена!")
    return f"Результат задачи {task_id}"


async def demo_sequential_execution():
    """
    ПОСЛЕДОВАТЕЛЬНОЕ выполнение - каждая задача ждёт завершения предыдущей.
    Это НЕ использует преимущества asyncio!
    """
    print("\n--- Пример 2.1: Последовательное выполнение (МЕДЛЕННО) ---")
    start = time.time()
    
    result1 = await task_worker(1, 2)
    result2 = await task_worker(2, 2)
    result3 = await task_worker(3, 2)
    
    elapsed = time.time() - start
    print(f"Время выполнения: {elapsed:.2f}с (примерно 6 секунд)")


async def demo_concurrent_execution():
    """
    КОНКУРЕНТНОЕ выполнение - задачи выполняются одновременно!
    Используем asyncio.create_task() для создания задач.
    """
    print("\n--- Пример 2.2: Конкурентное выполнение (БЫСТРО) ---")
    start = time.time()
    
    # Создаём задачи - они начинают выполняться сразу!
    task1 = asyncio.create_task(task_worker(1, 2))
    task2 = asyncio.create_task(task_worker(2, 2))
    task3 = asyncio.create_task(task_worker(3, 2))
    
    # Ждём завершения всех задач
    result1 = await task1
    result2 = await task2
    result3 = await task3
    
    elapsed = time.time() - start
    print(f"Время выполнения: {elapsed:.2f}с (примерно 2 секунды - все параллельно!)")


async def demo_gather():
    """
    asyncio.gather() - удобный способ запустить несколько корутин конкурентно
    и дождаться их всех.
    """
    print("\n--- Пример 2.3: Использование asyncio.gather() ---")
    start = time.time()
    
    # gather запускает все корутины конкурентно и возвращает список результатов
    results = await asyncio.gather(
        task_worker(1, 1.5),
        task_worker(2, 1.0),
        task_worker(3, 2.0),
        task_worker(4, 0.5)
    )
    
    elapsed = time.time() - start
    print(f"Результаты: {results}")
    print(f"Время выполнения: {elapsed:.2f}с (время самой долгой задачи)")


async def demo_gather_with_exception():
    """
    gather с обработкой исключений
    """
    print("\n--- Пример 2.4: gather с обработкой ошибок ---")
    
    async def failing_task(task_id: int):
        await asyncio.sleep(0.5)
        if task_id == 2:
            raise ValueError(f"Ошибка в задаче {task_id}")
        return f"Успех {task_id}"
    
    try:
        # return_exceptions=True - возвращает исключения вместо их выброса
        results = await asyncio.gather(
            failing_task(1),
            failing_task(2),
            failing_task(3),
            return_exceptions=True
        )
        print(f"Результаты: {results}")
    except Exception as e:
        print(f"Поймано исключение: {e}")


# ===================================================================================
# РАЗДЕЛ 3: УПРАВЛЕНИЕ ЗАДАЧАМИ - WAIT, AS_COMPLETED
# ===================================================================================

print("\n" + "="*80)
print("РАЗДЕЛ 3: ПРОДВИНУТОЕ УПРАВЛЕНИЕ ЗАДАЧАМИ")
print("="*80)


async def demo_wait():
    """
    asyncio.wait() - более гибкий способ ожидания задач.
    Позволяет получать результаты по мере готовности.
    """
    print("\n--- Пример 3.1: asyncio.wait() ---")
    
    tasks = [
        asyncio.create_task(task_worker(1, 2)),
        asyncio.create_task(task_worker(2, 1)),
        asyncio.create_task(task_worker(3, 3))
    ]
    
    # FIRST_COMPLETED - вернуть, когда хотя бы одна задача завершена
    done, pending = await asyncio.wait(tasks, return_when=asyncio.FIRST_COMPLETED)
    
    print(f"Завершено задач: {len(done)}")
    print(f"Ожидающих задач: {len(pending)}")
    
    # Отменяем оставшиеся задачи
    for task in pending:
        task.cancel()
    
    # Ждём отмены
    await asyncio.wait(pending)


async def demo_as_completed():
    """
    asyncio.as_completed() - обрабатывать результаты по мере их готовности
    """
    print("\n--- Пример 3.2: asyncio.as_completed() ---")
    
    tasks = [
        task_worker(1, 3),
        task_worker(2, 1),
        task_worker(3, 2),
        task_worker(4, 0.5)
    ]
    
    # Обрабатываем результаты в порядке завершения, а не создания!
    for coro in asyncio.as_completed(tasks):
        result = await coro
        print(f"  Получен результат: {result}")


async def demo_wait_for_timeout():
    """
    asyncio.wait_for() - ожидание с таймаутом
    """
    print("\n--- Пример 3.3: Таймауты с wait_for() ---")
    
    async def slow_operation():
        print("  Начинаем медленную операцию...")
        await asyncio.sleep(5)
        return "Результат медленной операции"
    
    try:
        # Ждём максимум 2 секунды
        result = await asyncio.wait_for(slow_operation(), timeout=2.0)
        print(f"Результат: {result}")
    except asyncio.TimeoutError:
        print("  ⏰ Операция превысила таймаут!")


# ===================================================================================
# РАЗДЕЛ 4: СИНХРОНИЗАЦИЯ - LOCKS, SEMAPHORES, EVENTS
# ===================================================================================

print("\n" + "="*80)
print("РАЗДЕЛ 4: ПРИМИТИВЫ СИНХРОНИЗАЦИИ")
print("="*80)


async def demo_lock():
    """
    Lock - блокировка для защиты общих ресурсов
    """
    print("\n--- Пример 4.1: asyncio.Lock ---")
    
    lock = asyncio.Lock()
    shared_resource = {"counter": 0}
    
    async def increment_counter(worker_id: int):
        for _ in range(3):
            async with lock:  # Только одна корутина может войти в этот блок
                current = shared_resource["counter"]
                print(f"  Работник {worker_id}: читает {current}")
                await asyncio.sleep(0.1)  # Имитация работы
                shared_resource["counter"] = current + 1
                print(f"  Работник {worker_id}: записывает {shared_resource['counter']}")
    
    await asyncio.gather(
        increment_counter(1),
        increment_counter(2),
        increment_counter(3)
    )
    
    print(f"Финальное значение счётчика: {shared_resource['counter']}")


async def demo_semaphore():
    """
    Semaphore - ограничение количества одновременных операций
    """
    print("\n--- Пример 4.2: asyncio.Semaphore ---")
    
    # Разрешаем только 2 одновременных операции
    semaphore = asyncio.Semaphore(2)
    
    async def limited_resource_access(worker_id: int):
        print(f"  Работник {worker_id} ожидает доступа...")
        async with semaphore:
            print(f"  ✓ Работник {worker_id} получил доступ!")
            await asyncio.sleep(1)
            print(f"  ✓ Работник {worker_id} освободил ресурс")
    
    await asyncio.gather(*[limited_resource_access(i) for i in range(5)])


async def demo_event():
    """
    Event - сигнализация между корутинами
    """
    print("\n--- Пример 4.3: asyncio.Event ---")
    
    event = asyncio.Event()
    
    async def waiter(waiter_id: int):
        print(f"  Ожидающий {waiter_id}: жду сигнала...")
        await event.wait()  # Ждём, пока событие не будет установлено
        print(f"  Ожидающий {waiter_id}: получил сигнал!")
    
    async def setter():
        print("  Установщик: готовлюсь отправить сигнал...")
        await asyncio.sleep(2)
        print("  Установщик: отправляю сигнал!")
        event.set()  # Разбудить всех ожидающих
    
    await asyncio.gather(
        waiter(1),
        waiter(2),
        waiter(3),
        setter()
    )


# ===================================================================================
# РАЗДЕЛ 5: ОЧЕРЕДИ - PRODUCER/CONSUMER PATTERN
# ===================================================================================

print("\n" + "="*80)
print("РАЗДЕЛ 5: АСИНХРОННЫЕ ОЧЕРЕДИ")
print("="*80)


async def demo_queue():
    """
    asyncio.Queue - асинхронная очередь для паттерна producer/consumer
    """
    print("\n--- Пример 5.1: Producer/Consumer с Queue ---")
    
    queue = asyncio.Queue(maxsize=3)  # Максимум 3 элемента в очереди
    
    async def producer(producer_id: int, num_items: int):
        """Производитель добавляет элементы в очередь"""
        for i in range(num_items):
            item = f"Товар-{producer_id}-{i}"
            await queue.put(item)  # Добавить в очередь (ждёт, если очередь полна)
            print(f"  📦 Производитель {producer_id} произвёл: {item}")
            await asyncio.sleep(random.uniform(0.1, 0.5))
    
    async def consumer(consumer_id: int):
        """Потребитель забирает элементы из очереди"""
        while True:
            item = await queue.get()  # Забрать из очереди (ждёт, если пуста)
            print(f"  ✅ Потребитель {consumer_id} обработал: {item}")
            await asyncio.sleep(random.uniform(0.2, 0.7))
            queue.task_done()  # Сообщить, что задача обработана
    
    # Создаём производителей и потребителей
    producers = [
        asyncio.create_task(producer(1, 3)),
        asyncio.create_task(producer(2, 3))
    ]
    
    consumers = [
        asyncio.create_task(consumer(1)),
        asyncio.create_task(consumer(2))
    ]
    
    # Ждём завершения производителей
    await asyncio.gather(*producers)
    
    # Ждём обработки всех элементов в очереди
    await queue.join()
    
    # Отменяем потребителей (они работают бесконечно)
    for c in consumers:
        c.cancel()


# ===================================================================================
# РАЗДЕЛ 6: ПРАКТИЧЕСКИЕ ПРИМЕРЫ
# ===================================================================================

print("\n" + "="*80)
print("РАЗДЕЛ 6: ПРАКТИЧЕСКИЕ ПРИМЕРЫ")
print("="*80)


async def demo_web_scraping_simulation():
    """
    Симуляция веб-скрейпинга множества URL
    """
    print("\n--- Пример 6.1: Симуляция веб-скрейпинга ---")
    
    async def fetch_url(url: str):
        """Имитация HTTP запроса"""
        print(f"  🌐 Загружаю {url}...")
        await asyncio.sleep(random.uniform(0.5, 2.0))  # Имитация сетевой задержки
        return f"Данные с {url}"
    
    urls = [
        "https://example.com/page1",
        "https://example.com/page2",
        "https://example.com/page3",
        "https://example.com/page4",
        "https://example.com/page5"
    ]
    
    start = time.time()
    
    # Конкурентная загрузка всех URL
    results = await asyncio.gather(*[fetch_url(url) for url in urls])
    
    elapsed = time.time() - start
    print(f"\n  Загружено {len(results)} страниц за {elapsed:.2f}с")


async def demo_rate_limited_api_calls():
    """
    Ограничение скорости API запросов с помощью Semaphore
    """
    print("\n--- Пример 6.2: API запросы с ограничением скорости ---")
    
    # Максимум 3 одновременных запроса
    rate_limiter = asyncio.Semaphore(3)
    
    async def api_call(endpoint: str):
        async with rate_limiter:
            print(f"  📡 Запрос к {endpoint}...")
            await asyncio.sleep(1)  # Имитация API запроса
            return f"Ответ от {endpoint}"
    
    endpoints = [f"/api/endpoint{i}" for i in range(10)]
    
    start = time.time()
    results = await asyncio.gather(*[api_call(ep) for ep in endpoints])
    elapsed = time.time() - start
    
    print(f"\n  Выполнено {len(results)} запросов за {elapsed:.2f}с")
    print(f"  (с ограничением в 3 одновременных запроса)")


async def demo_background_task():
    """
    Фоновая задача, работающая параллельно с основной логикой
    """
    print("\n--- Пример 6.3: Фоновая задача ---")
    
    async def background_monitor():
        """Фоновая задача мониторинга"""
        counter = 0
        try:
            while True:
                counter += 1
                print(f"  🔍 Мониторинг: проверка #{counter}")
                await asyncio.sleep(1)
        except asyncio.CancelledError:
            print(f"  🔍 Мониторинг остановлен после {counter} проверок")
    
    async def main_work():
        """Основная работа"""
        for i in range(5):
            print(f"  ⚙️  Основная работа: шаг {i+1}")
            await asyncio.sleep(0.7)
    
    # Запускаем фоновую задачу
    monitor_task = asyncio.create_task(background_monitor())
    
    # Выполняем основную работу
    await main_work()
    
    # Останавливаем фоновую задачу
    monitor_task.cancel()
    try:
        await monitor_task
    except asyncio.CancelledError:
        pass


async def demo_retry_logic():
    """
    Логика повторных попыток для ненадёжных операций
    """
    print("\n--- Пример 6.4: Логика повторных попыток ---")
    
    async def unreliable_operation(success_rate: float = 0.3):
        """Операция, которая иногда падает"""
        await asyncio.sleep(0.5)
        if random.random() > success_rate:
            raise ConnectionError("Временная ошибка сети")
        return "Успешный результат"
    
    async def retry_operation(max_retries: int = 3):
        """Повторяем операцию до успеха или исчерпания попыток"""
        for attempt in range(1, max_retries + 1):
            try:
                print(f"  🔄 Попытка {attempt}/{max_retries}...")
                result = await unreliable_operation()
                print(f"  ✅ Успех: {result}")
                return result
            except ConnectionError as e:
                print(f"  ❌ Ошибка: {e}")
                if attempt == max_retries:
                    print(f"  ⛔ Все попытки исчерпаны")
                    raise
                await asyncio.sleep(1)  # Ждём перед следующей попыткой
    
    try:
        await retry_operation(max_retries=5)
    except ConnectionError:
        print("  Операция не удалась после всех попыток")


# ===================================================================================
# РАЗДЕЛ 7: РАБОТА С СИНХРОННЫМ КОДОМ
# ===================================================================================

print("\n" + "="*80)
print("РАЗДЕЛ 7: ИНТЕГРАЦИЯ С СИНХРОННЫМ КОДОМ")
print("="*80)


async def demo_run_in_executor():
    """
    Запуск блокирующего синхронного кода в отдельном потоке/процессе
    """
    print("\n--- Пример 7.1: run_in_executor для блокирующего кода ---")
    
    def blocking_io_operation(duration: float):
        """Блокирующая операция (например, чтение большого файла)"""
        print(f"  💤 Начало блокирующей операции ({duration}с)...")
        time.sleep(duration)  # НЕ asyncio.sleep - это блокирует!
        print(f"  ✅ Блокирующая операция завершена")
        return f"Результат после {duration}с"
    
    loop = asyncio.get_event_loop()
    
    # Запускаем блокирующие операции в отдельных потоках
    results = await asyncio.gather(
        loop.run_in_executor(None, blocking_io_operation, 2),
        loop.run_in_executor(None, blocking_io_operation, 1.5),
        loop.run_in_executor(None, blocking_io_operation, 1)
    )
    
    print(f"  Результаты: {results}")


# ===================================================================================
# РАЗДЕЛ 8: ОБРАБОТКА ОШИБОК И ОТЛАДКА
# ===================================================================================

print("\n" + "="*80)
print("РАЗДЕЛ 8: ОБРАБОТКА ОШИБОК")
print("="*80)


async def demo_exception_handling():
    """
    Правильная обработка исключений в асинхронном коде
    """
    print("\n--- Пример 8.1: Обработка исключений ---")
    
    async def risky_operation(task_id: int):
        await asyncio.sleep(0.5)
        if task_id % 2 == 0:
            raise ValueError(f"Ошибка в задаче {task_id}")
        return f"Успех {task_id}"
    
    # Способ 1: try/except для каждой задачи
    async def safe_wrapper(task_id: int):
        try:
            return await risky_operation(task_id)
        except ValueError as e:
            print(f"  ⚠️  Поймана ошибка: {e}")
            return None
    
    results = await asyncio.gather(*[safe_wrapper(i) for i in range(5)])
    print(f"  Результаты: {results}")


async def demo_task_cancellation():
    """
    Отмена задач и обработка CancelledError
    """
    print("\n--- Пример 8.2: Отмена задач ---")
    
    async def cancellable_task(task_id: int):
        try:
            print(f"  Задача {task_id} начата")
            for i in range(10):
                print(f"  Задача {task_id}: шаг {i}")
                await asyncio.sleep(0.5)
        except asyncio.CancelledError:
            print(f"  ⚠️  Задача {task_id} была отменена!")
            raise  # Важно: пробросить исключение дальше
        finally:
            print(f"  Задача {task_id}: очистка ресурсов")
    
    task = asyncio.create_task(cancellable_task(1))
    
    await asyncio.sleep(1.5)  # Даём задаче поработать
    
    print("  🛑 Отменяем задачу...")
    task.cancel()
    
    try:
        await task
    except asyncio.CancelledError:
        print("  Задача успешно отменена")


# ===================================================================================
# РАЗДЕЛ 9: ПРОДВИНУТЫЕ ПАТТЕРНЫ
# ===================================================================================

print("\n" + "="*80)
print("РАЗДЕЛ 9: ПРОДВИНУТЫЕ ПАТТЕРНЫ")
print("="*80)


async def demo_async_context_manager():
    """
    Асинхронные контекстные менеджеры
    """
    print("\n--- Пример 9.1: Асинхронный контекстный менеджер ---")
    
    class AsyncResource:
        """Пример асинхронного ресурса"""
        
        async def __aenter__(self):
            print("  🔓 Открываем асинхронный ресурс...")
            await asyncio.sleep(0.5)
            print("  ✅ Ресурс открыт")
            return self
        
        async def __aexit__(self, exc_type, exc_val, exc_tb):
            print("  🔒 Закрываем асинхронный ресурс...")
            await asyncio.sleep(0.5)
            print("  ✅ Ресурс закрыт")
        
        async def do_work(self):
            print("  ⚙️  Работаем с ресурсом...")
            await asyncio.sleep(1)
    
    async with AsyncResource() as resource:
        await resource.do_work()


async def demo_async_generator():
    """
    Асинхронные генераторы
    """
    print("\n--- Пример 9.2: Асинхронный генератор ---")
    
    async def async_range(start: int, end: int, delay: float = 0.3):
        """Асинхронный генератор чисел"""
        for i in range(start, end):
            await asyncio.sleep(delay)
            yield i
    
    print("  Асинхронная итерация:")
    async for number in async_range(1, 6):
        print(f"  Получено число: {number}")


async def demo_async_comprehension():
    """
    Асинхронные comprehensions
    """
    print("\n--- Пример 9.3: Асинхронные comprehensions ---")
    
    async def fetch_data(item_id: int):
        await asyncio.sleep(0.2)
        return item_id * 2
    
    # Асинхронный list comprehension
    results = [await fetch_data(i) for i in range(5)]
    print(f"  Результаты: {results}")
    
    # Можно также использовать с async for
    async def async_data_source():
        for i in range(5):
            await asyncio.sleep(0.1)
            yield i
    
    squared = [x**2 async for x in async_data_source()]
    print(f"  Квадраты: {squared}")


# ===================================================================================
# РАЗДЕЛ 10: ЛУЧШИЕ ПРАКТИКИ И СОВЕТЫ
# ===================================================================================

print("\n" + "="*80)
print("РАЗДЕЛ 10: ЛУЧШИЕ ПРАКТИКИ")
print("="*80)


async def demo_best_practices():
    """
    Демонстрация лучших практик asyncio
    """
    print("\n--- Лучшие практики asyncio ---\n")
    
    print("1. ✅ ВСЕГДА используйте await с корутинами")
    print("   ❌ result = some_coroutine()  # Это НЕ выполнит корутину!")
    print("   ✅ result = await some_coroutine()")
    
    print("\n2. ✅ Используйте asyncio.create_task() для конкурентности")
    print("   ❌ await task1(); await task2()  # Последовательно")
    print("   ✅ await asyncio.gather(task1(), task2())  # Конкурентно")
    
    print("\n3. ✅ Обрабатывайте CancelledError правильно")
    print("   try:")
    print("       await long_operation()")
    print("   except asyncio.CancelledError:")
    print("       cleanup()")
    print("       raise  # Важно пробросить дальше!")
    
    print("\n4. ✅ Используйте таймауты для внешних операций")
    print("   await asyncio.wait_for(external_api(), timeout=5.0)")
    
    print("\n5. ✅ Ограничивайте конкурентность с Semaphore")
    print("   semaphore = asyncio.Semaphore(10)  # Макс 10 одновременно")
    
    print("\n6. ✅ Блокирующий код запускайте в executor")
    print("   await loop.run_in_executor(None, blocking_function)")
    
    print("\n7. ✅ Используйте asyncio.Queue для producer/consumer")
    
    print("\n8. ✅ Закрывайте ресурсы в finally или используйте async with")
    
    print("\n9. ❌ НЕ используйте time.sleep() - используйте asyncio.sleep()")
    
    print("\n10. ✅ Для CPU-bound задач используйте multiprocessing, не asyncio")


# ===================================================================================
# РАЗДЕЛ 11: ЧАСТЫЕ ОШИБКИ И КАК ИХ ИЗБЕЖАТЬ
# ===================================================================================

async def demo_common_mistakes():
    """
    Демонстрация частых ошибок
    """
    print("\n" + "="*80)
    print("РАЗДЕЛ 11: ЧАСТЫЕ ОШИБКИ")
    print("="*80 + "\n")
    
    print("❌ ОШИБКА 1: Забыть await")
    print("   result = some_async_function()  # Вернёт coroutine object, не результат!")
    print("   ✅ result = await some_async_function()")
    
    print("\n❌ ОШИБКА 2: Использовать time.sleep() вместо asyncio.sleep()")
    print("   time.sleep(1)  # Блокирует весь event loop!")
    print("   ✅ await asyncio.sleep(1)")
    
    print("\n❌ ОШИБКА 3: Не обрабатывать исключения в gather()")
    print("   await asyncio.gather(task1(), task2())  # Одно исключение остановит всё")
    print("   ✅ await asyncio.gather(task1(), task2(), return_exceptions=True)")
    
    print("\n❌ ОШИБКА 4: Создавать новый event loop в уже работающем")
    print("   asyncio.run(main())  # Внутри уже работающего loop - ошибка!")
    print("   ✅ await main()  # Если уже в async контексте")
    
    print("\n❌ ОШИБКА 5: Не ограничивать конкурентность")
    print("   await asyncio.gather(*[fetch(url) for url in 10000_urls])  # Перегрузка!")
    print("   ✅ Используйте Semaphore для ограничения")


# ===================================================================================
# ГЛАВНАЯ ФУНКЦИЯ - ЗАПУСК ВСЕХ ПРИМЕРОВ
# ===================================================================================

async def main():
    """
    Главная функция, запускающая все примеры
    """
    print("\n" + "="*80)
    print("  ДОБРО ПОЖАЛОВАТЬ В ИНТЕРАКТИВНОЕ РУКОВОДСТВО ПО ASYNCIO!")
    print("="*80)
    
    # Раздел 1: Основы
    await demo_basic_coroutine()
    await demo_coroutine_with_params()
    
    # Раздел 2: Конкурентность
    await demo_sequential_execution()
    await demo_concurrent_execution()
    await demo_gather()
    await demo_gather_with_exception()
    
    # Раздел 3: Управление задачами
    await demo_wait()
    await demo_as_completed()
    await demo_wait_for_timeout()
    
    # Раздел 4: Синхронизация
    await demo_lock()
    await demo_semaphore()
    await demo_event()
    
    # Раздел 5: Очереди
    await demo_queue()
    
    # Раздел 6: Практические примеры
    await demo_web_scraping_simulation()
    await demo_rate_limited_api_calls()
    await demo_background_task()
    await demo_retry_logic()
    
    # Раздел 7: Синхронный код
    await demo_run_in_executor()
    
    # Раздел 8: Обработка ошибок
    await demo_exception_handling()
    await demo_task_cancellation()
    
    # Раздел 9: Продвинутые паттерны
    await demo_async_context_manager()
    await demo_async_generator()
    await demo_async_comprehension()
    
    # Раздел 10 и 11: Лучшие практики и ошибки
    await demo_best_practices()
    await demo_common_mistakes()
    
    print("\n" + "="*80)
    print("  🎉 ПОЗДРАВЛЯЕМ! ВЫ ИЗУЧИЛИ ОСНОВЫ ASYNCIO!")
    print("="*80)
    print("\nКЛЮЧЕВЫЕ ВЫВОДЫ:")
    print("• Asyncio идеален для I/O-bound операций")
    print("• Используйте async/await для асинхронного кода")
    print("• create_task() и gather() для конкурентности")
    print("• Semaphore для ограничения конкурентности")
    print("• Queue для producer/consumer паттерна")
    print("• run_in_executor() для блокирующего кода")
    print("• Всегда обрабатывайте исключения и отмены")
    print("\nУДАЧИ В ИЗУЧЕНИИ ASYNCIO! 🚀")
    print("="*80 + "\n")


# ===================================================================================
# ТОЧКА ВХОДА
# ===================================================================================

if __name__ == "__main__":
    # Запуск главной асинхронной функции
    # asyncio.run() создаёт event loop, запускает корутину и закрывает loop
    asyncio.run(main())


"""
===================================================================================
                            ДОПОЛНИТЕЛЬНЫЕ РЕСУРСЫ
===================================================================================

📚 ОФИЦИАЛЬНАЯ ДОКУМЕНТАЦИЯ:
   https://docs.python.org/3/library/asyncio.html

📖 РЕКОМЕНДУЕМОЕ ЧТЕНИЕ:
   - "Using Asyncio in Python" by Caleb Hattingh
   - PEP 492 - Coroutines with async and await syntax

🔧 ПОЛЕЗНЫЕ БИБЛИОТЕКИ:
   - aiohttp - асинхронные HTTP запросы
   - aiofiles - асинхронная работа с файлами
   - asyncpg - асинхронный PostgreSQL драйвер
   - motor - асинхронный MongoDB драйвер

💡 СОВЕТЫ ДЛЯ ПРАКТИКИ:
   1. Начните с простых примеров
   2. Постепенно добавляйте сложность
   3. Экспериментируйте с разными паттернами
   4. Измеряйте производительность
   5. Читайте чужой асинхронный код

===================================================================================
                    УДАЧИ В ИЗУЧЕНИИ ASYNCIO от TICODE! 🎯
                            https://ticode.online/
===================================================================================
"""
