"""
===================================================================================
        СРАВНЕНИЕ: asyncio.create_task() vs asyncio.gather()
===================================================================================

Оба способа запускают задачи КОНКУРЕНТНО, но есть важные различия!

КРАТКИЙ ВЫВОД:
--------------
• gather() - проще, для большинства случаев
• create_task() - больше контроля, для сложной логики

===================================================================================
"""

import asyncio
import time
from typing import List


# ===================================================================================
# ВСПОМОГАТЕЛЬНЫЕ ФУНКЦИИ
# ===================================================================================

async def task_worker(task_id: int, duration: float):
    """Имитация работы задачи"""
    print(f"  ✓ Задача {task_id} начата (длительность: {duration}с)")
    await asyncio.sleep(duration)
    print(f"  ✓ Задача {task_id} завершена!")
    return f"Результат задачи {task_id}"


async def failing_task(task_id: int):
    """Задача, которая падает с ошибкой"""
    print(f"  ⚠️  Задача {task_id} начата (упадёт с ошибкой)")
    await asyncio.sleep(0.5)
    raise ValueError(f"Ошибка в задаче {task_id}")


# ===================================================================================
# РАЗДЕЛ 1: БАЗОВОЕ СРАВНЕНИЕ
# ===================================================================================

async def demo_create_task_basic():
    """
    create_task() - создаём задачи явно
    
    ОСОБЕННОСТИ:
    • Задачи начинают выполняться СРАЗУ при создании
    • Можно делать что-то между созданием и ожиданием
    • Получаем результаты отдельно для каждой задачи
    """
    print("\n" + "="*80)
    print("ПРИМЕР 1.1: create_task() - базовое использование")
    print("="*80 + "\n")
    
    start = time.time()
    
    # Создаём задачи - они СРАЗУ начинают выполняться!
    task1 = asyncio.create_task(task_worker(1, 2))
    task2 = asyncio.create_task(task_worker(2, 1))
    task3 = asyncio.create_task(task_worker(3, 1.5))
    
    print("📌 Задачи созданы и уже работают в фоне!\n")
    
    # Можем делать что-то ещё, пока задачи работают
    await asyncio.sleep(0.5)
    print("💡 Прошло 0.5 секунды, задачи всё ещё работают!\n")
    
    # Теперь ждём результаты
    result1 = await task1
    result2 = await task2
    result3 = await task3
    
    elapsed = time.time() - start
    print(f"\n⏱️  Время выполнения: {elapsed:.2f}с")
    print(f"📊 Результаты: [{result1}, {result2}, {result3}]")


async def demo_gather_basic():
    """
    gather() - запускаем и ждём одной строкой
    
    ОСОБЕННОСТИ:
    • Задачи начинают выполняться при вызове gather()
    • Сразу ждём результаты, нельзя делать что-то между запуском и ожиданием
    • Получаем список результатов
    """
    print("\n" + "="*80)
    print("ПРИМЕР 1.2: gather() - базовое использование")
    print("="*80 + "\n")
    
    start = time.time()
    
    # Запускаем все задачи и сразу ждём результаты
    results = await asyncio.gather(
        task_worker(1, 2),
        task_worker(2, 1),
        task_worker(3, 1.5)
    )
    
    elapsed = time.time() - start
    print(f"\n⏱️  Время выполнения: {elapsed:.2f}с")
    print(f"📊 Результаты: {results}")


# ===================================================================================
# РАЗДЕЛ 2: МОМЕНТ ЗАПУСКА ЗАДАЧ
# ===================================================================================

async def demo_task_start_timing():
    """
    Демонстрация КОГДА задачи начинают выполняться
    """
    print("\n" + "="*80)
    print("ПРИМЕР 2: Момент запуска задач")
    print("="*80 + "\n")
    
    print("--- create_task(): задачи запускаются СРАЗУ ---")
    task1 = asyncio.create_task(task_worker(1, 1))
    print("  (задача 1 уже работает)")
    
    await asyncio.sleep(0.3)
    print("  (прошло 0.3с, делаем что-то ещё)")
    
    task2 = asyncio.create_task(task_worker(2, 1))
    print("  (задача 2 тоже запустилась)")
    
    await task1
    await task2
    
    print("\n--- gather(): задачи запускаются при вызове gather() ---")
    results = await asyncio.gather(
        task_worker(3, 1),
        task_worker(4, 1)
    )
    print("  (обе задачи запустились одновременно при вызове gather)")


# ===================================================================================
# РАЗДЕЛ 3: ГИБКОСТЬ И КОНТРОЛЬ
# ===================================================================================

async def demo_task_control():
    """
    create_task() даёт больше контроля над задачами
    """
    print("\n" + "="*80)
    print("ПРИМЕР 3: Контроль над задачами (create_task)")
    print("="*80 + "\n")
    
    # Создаём задачи
    task1 = asyncio.create_task(task_worker(1, 3))
    task2 = asyncio.create_task(task_worker(2, 2))
    task3 = asyncio.create_task(task_worker(3, 1))
    
    # Ждём немного
    await asyncio.sleep(1.5)
    
    # Проверяем статус задач
    print("\n📋 Проверка статуса задач:")
    print(f"  Задача 1 завершена? {task1.done()}")
    print(f"  Задача 2 завершена? {task2.done()}")
    print(f"  Задача 3 завершена? {task3.done()}")
    
    # Отменяем задачу 1
    print("\n🛑 Отменяем задачу 1...")
    task1.cancel()
    
    # Ждём оставшиеся задачи
    try:
        await task1
    except asyncio.CancelledError:
        print("  ✓ Задача 1 отменена")
    
    result2 = await task2
    result3 = await task3
    
    print(f"\n📊 Результаты: [отменена, {result2}, {result3}]")


async def demo_gather_no_control():
    """
    gather() не даёт доступа к отдельным задачам
    """
    print("\n" + "="*80)
    print("ПРИМЕР 3.2: Ограниченный контроль (gather)")
    print("="*80 + "\n")
    
    print("⚠️  С gather() нельзя:")
    print("  • Отменить отдельную задачу")
    print("  • Проверить статус отдельной задачи")
    print("  • Получить результат одной задачи раньше других")
    
    # Можно только получить все результаты сразу
    results = await asyncio.gather(
        task_worker(1, 1),
        task_worker(2, 2),
        task_worker(3, 1.5)
    )
    
    print(f"\n📊 Все результаты сразу: {results}")


# ===================================================================================
# РАЗДЕЛ 4: ОБРАБОТКА ОШИБОК
# ===================================================================================

async def demo_error_handling_create_task():
    """
    create_task() - индивидуальная обработка ошибок
    """
    print("\n" + "="*80)
    print("ПРИМЕР 4.1: Обработка ошибок (create_task)")
    print("="*80 + "\n")
    
    task1 = asyncio.create_task(task_worker(1, 1))
    task2 = asyncio.create_task(failing_task(2))
    task3 = asyncio.create_task(task_worker(3, 1))
    
    results = []
    
    # Обрабатываем каждую задачу отдельно
    try:
        result1 = await task1
        results.append(result1)
        print(f"  ✓ Задача 1: {result1}")
    except Exception as e:
        print(f"  ❌ Задача 1: {e}")
        results.append(None)
    
    try:
        result2 = await task2
        results.append(result2)
        print(f"  ✓ Задача 2: {result2}")
    except Exception as e:
        print(f"  ❌ Задача 2: {e}")
        results.append(None)
    
    try:
        result3 = await task3
        results.append(result3)
        print(f"  ✓ Задача 3: {result3}")
    except Exception as e:
        print(f"  ❌ Задача 3: {e}")
        results.append(None)
    
    print(f"\n📊 Результаты: {results}")
    print("💡 Одна ошибка НЕ остановила другие задачи!")


async def demo_error_handling_gather_default():
    """
    gather() - по умолчанию одна ошибка останавливает всё
    """
    print("\n" + "="*80)
    print("ПРИМЕР 4.2: Обработка ошибок (gather - по умолчанию)")
    print("="*80 + "\n")
    
    try:
        results = await asyncio.gather(
            task_worker(1, 1),
            failing_task(2),
            task_worker(3, 1)
        )
        print(f"📊 Результаты: {results}")
    except Exception as e:
        print(f"❌ Одна из задач упала: {e}")
        print("⚠️  gather() прервал выполнение при первой ошибке!")


async def demo_error_handling_gather_exceptions():
    """
    gather() с return_exceptions=True - ошибки возвращаются как результаты
    """
    print("\n" + "="*80)
    print("ПРИМЕР 4.3: Обработка ошибок (gather с return_exceptions=True)")
    print("="*80 + "\n")
    
    results = await asyncio.gather(
        task_worker(1, 1),
        failing_task(2),
        task_worker(3, 1),
        return_exceptions=True  # Ошибки возвращаются как результаты
    )
    
    print("\n📊 Результаты:")
    for i, result in enumerate(results, 1):
        if isinstance(result, Exception):
            print(f"  Задача {i}: ❌ {result}")
        else:
            print(f"  Задача {i}: ✓ {result}")
    
    print("\n💡 Все задачи выполнились, ошибки вернулись как результаты!")


# ===================================================================================
# РАЗДЕЛ 5: ВОЗВРАЩАЕМЫЕ ЗНАЧЕНИЯ
# ===================================================================================

async def demo_return_values():
    """
    Различия в получении результатов
    """
    print("\n" + "="*80)
    print("ПРИМЕР 5: Возвращаемые значения")
    print("="*80 + "\n")
    
    print("--- create_task(): результаты отдельно ---")
    task1 = asyncio.create_task(task_worker(1, 1))
    task2 = asyncio.create_task(task_worker(2, 1))
    
    result1 = await task1  # Отдельная переменная
    result2 = await task2  # Отдельная переменная
    
    print(f"  result1 = {result1}")
    print(f"  result2 = {result2}")
    
    print("\n--- gather(): список результатов ---")
    results = await asyncio.gather(
        task_worker(3, 1),
        task_worker(4, 1)
    )
    
    print(f"  results = {results}")
    print(f"  results[0] = {results[0]}")
    print(f"  results[1] = {results[1]}")


# ===================================================================================
# РАЗДЕЛ 6: КОГДА ЧТО ИСПОЛЬЗОВАТЬ
# ===================================================================================

async def demo_when_to_use():
    """
    Рекомендации по выбору подхода
    """
    print("\n" + "="*80)
    print("КОГДА ЧТО ИСПОЛЬЗОВАТЬ?")
    print("="*80 + "\n")
    
    print("✅ ИСПОЛЬЗУЙ gather(), ЕСЛИ:")
    print("  • Просто хочешь запустить несколько задач и получить результаты")
    print("  • Не нужен контроль над отдельными задачами")
    print("  • Код проще и читабельнее")
    print("  • Все задачи одинаково важны")
    
    print("\n📝 Пример:")
    print("  results = await asyncio.gather(")
    print("      fetch_user(1),")
    print("      fetch_orders(1),")
    print("      fetch_products()")
    print("  )")
    
    print("\n" + "-"*80 + "\n")
    
    print("✅ ИСПОЛЬЗУЙ create_task(), ЕСЛИ:")
    print("  • Нужно делать что-то между запуском и ожиданием")
    print("  • Нужно отменять отдельные задачи")
    print("  • Нужно проверять статус задач")
    print("  • Нужна гибкая обработка ошибок")
    print("  • Задачи запускаются в разное время")
    
    print("\n📝 Пример:")
    print("  task1 = asyncio.create_task(long_operation())")
    print("  task2 = asyncio.create_task(another_operation())")
    print("  ")
    print("  # Делаем что-то пока задачи работают")
    print("  await do_something_else()")
    print("  ")
    print("  # Отменяем task1 если нужно")
    print("  if some_condition:")
    print("      task1.cancel()")
    print("  ")
    print("  result2 = await task2")


# ===================================================================================
# РАЗДЕЛ 7: ПРАКТИЧЕСКИЕ ПРИМЕРЫ
# ===================================================================================

async def example_gather_simple():
    """
    ПРИМЕР: Загрузка данных пользователя (gather)
    """
    print("\n" + "="*80)
    print("ПРАКТИЧЕСКИЙ ПРИМЕР 1: Загрузка данных пользователя (gather)")
    print("="*80 + "\n")
    
    async def fetch_user_profile(user_id: int):
        await asyncio.sleep(0.5)
        return {"id": user_id, "name": "User"}
    
    async def fetch_user_orders(user_id: int):
        await asyncio.sleep(0.7)
        return [{"order_id": 1}, {"order_id": 2}]
    
    async def fetch_user_settings(user_id: int):
        await asyncio.sleep(0.3)
        return {"theme": "dark", "lang": "ru"}
    
    # Загружаем всё конкурентно
    profile, orders, settings = await asyncio.gather(
        fetch_user_profile(1),
        fetch_user_orders(1),
        fetch_user_settings(1)
    )
    
    print(f"  Профиль: {profile}")
    print(f"  Заказы: {orders}")
    print(f"  Настройки: {settings}")
    print("\n💡 Просто и понятно с gather()!")


async def example_create_task_complex():
    """
    ПРИМЕР: Обработка с таймаутом (create_task)
    """
    print("\n" + "="*80)
    print("ПРАКТИЧЕСКИЙ ПРИМЕР 2: Обработка с таймаутом (create_task)")
    print("="*80 + "\n")
    
    async def slow_operation():
        print("  🐌 Медленная операция начата...")
        await asyncio.sleep(5)
        return "Результат медленной операции"
    
    async def fast_operation():
        print("  🚀 Быстрая операция начата...")
        await asyncio.sleep(1)
        return "Результат быстрой операции"
    
    # Запускаем обе задачи
    slow_task = asyncio.create_task(slow_operation())
    fast_task = asyncio.create_task(fast_operation())
    
    # Ждём быструю задачу
    fast_result = await fast_task
    print(f"  ✓ Быстрая задача завершена: {fast_result}")
    
    # Ждём медленную задачу максимум 2 секунды
    try:
        slow_result = await asyncio.wait_for(slow_task, timeout=2.0)
        print(f"  ✓ Медленная задача завершена: {slow_result}")
    except asyncio.TimeoutError:
        print("  ⏰ Медленная задача превысила таймаут, отменяем...")
        slow_task.cancel()
    
    print("\n💡 create_task() позволяет гибко управлять задачами!")


# ===================================================================================
# СРАВНИТЕЛЬНАЯ ТАБЛИЦА
# ===================================================================================

def print_comparison_table():
    """
    Печатает сравнительную таблицу
    """
    print("\n" + "="*80)
    print("СРАВНИТЕЛЬНАЯ ТАБЛИЦА")
    print("="*80 + "\n")
    
    table = """
┌─────────────────────────┬──────────────────────┬──────────────────────┐
│ Критерий                │ create_task()        │ gather()             │
├─────────────────────────┼──────────────────────┼──────────────────────┤
│ Простота использования  │ Средняя              │ Высокая              │
│ Количество кода         │ Больше               │ Меньше               │
│ Гибкость                │ Высокая              │ Средняя              │
│ Контроль над задачами   │ Полный               │ Ограниченный         │
│ Отмена задач            │ Да, индивидуально    │ Нет                  │
│ Проверка статуса        │ Да                   │ Нет                  │
│ Обработка ошибок        │ Индивидуальная       │ Общая                │
│ Момент запуска          │ При create_task()    │ При gather()         │
│ Возвращаемое значение   │ Отдельно для каждой  │ Список результатов   │
│ Когда использовать      │ Сложная логика       │ Простые случаи       │
└─────────────────────────┴──────────────────────┴──────────────────────┘
    """
    print(table)


# ===================================================================================
# ГЛАВНАЯ ФУНКЦИЯ
# ===================================================================================

async def main():
    """
    Запускаем все примеры
    """
    print("\n" + "="*80)
    print("  СРАВНЕНИЕ: asyncio.create_task() vs asyncio.gather()")
    print("="*80)
    
    # Раздел 1: Базовое сравнение
    await demo_create_task_basic()
    await demo_gather_basic()
    
    # Раздел 2: Момент запуска
    await demo_task_start_timing()
    
    # Раздел 3: Гибкость и контроль
    await demo_task_control()
    await demo_gather_no_control()
    
    # Раздел 4: Обработка ошибок
    await demo_error_handling_create_task()
    await demo_error_handling_gather_default()
    await demo_error_handling_gather_exceptions()
    
    # Раздел 5: Возвращаемые значения
    await demo_return_values()
    
    # Раздел 6: Когда что использовать
    await demo_when_to_use()
    
    # Раздел 7: Практические примеры
    await example_gather_simple()
    await example_create_task_complex()
    
    # Сравнительная таблица
    print_comparison_table()
    
    print("\n" + "="*80)
    print("  ИТОГОВЫЕ РЕКОМЕНДАЦИИ")
    print("="*80 + "\n")
    print("🎯 ДЛЯ БОЛЬШИНСТВА СЛУЧАЕВ:")
    print("   Используй gather() - проще и читабельнее!")
    print("")
    print("🎯 ДЛЯ СЛОЖНОЙ ЛОГИКИ:")
    print("   Используй create_task() - больше контроля!")
    print("")
    print("🎯 ЗОЛОТОЕ ПРАВИЛО:")
    print("   Начни с gather(), переходи на create_task() когда нужно!")
    print("="*80 + "\n")


if __name__ == "__main__":
    asyncio.run(main())
