"""
РЕАЛЬНЫЕ ПРИМЕРЫ ASYNCIO БЕЗ asyncio.sleep()
================================================

Конкурентность работает, когда есть ОЖИДАНИЕ (I/O операции):
- HTTP запросы (await response)
- Чтение/запись файлов (await file.read())
- Запросы к базе данных (await db.execute())
- WebSocket соединения (await websocket.recv())
"""

import asyncio
import aiohttp
import aiofiles
import time


# ===================================================================================
# ПРИМЕР 1: HTTP ЗАПРОСЫ (самый частый случай!)
# ===================================================================================

async def fetch_url_real(session, url):
    """
    Реальный HTTP запрос - здесь НЕТ asyncio.sleep()!
    Конкурентность происходит во время ОЖИДАНИЯ ответа от сервера
    """
    print(f"📡 Запрос к {url}...")
    async with session.get(url) as response:
        # await response.text() - ждём ответ от сервера
        # В это время event loop может переключиться на другие задачи!
        data = await response.text()
        print(f"✅ Получен ответ от {url} ({len(data)} байт)")
        return len(data)


async def demo_real_http_requests():
    """
    Загружаем несколько сайтов КОНКУРЕНТНО
    Без asyncio это заняло бы сумму всех времён ожидания
    """
    print("\n" + "="*80)
    print("ПРИМЕР 1: РЕАЛЬНЫЕ HTTP ЗАПРОСЫ")
    print("="*80 + "\n")
    
    urls = [
        'http://httpbin.org/delay/2',  # Искусственная задержка 2 сек
        'http://httpbin.org/delay/1',  # Задержка 1 сек
        'http://httpbin.org/delay/3',  # Задержка 3 сек
    ]
    
    start = time.time()
    
    async with aiohttp.ClientSession() as session:
        # Все запросы идут КОНКУРЕНТНО!
        # Пока ждём ответ от одного сервера, делаем запросы к другим
        results = await asyncio.gather(*[
            fetch_url_real(session, url) for url in urls
        ])
    
    elapsed = time.time() - start
    print(f"\n⏱️  Время: {elapsed:.2f}с (примерно 3 сек - время самого долгого)")
    print(f"📊 Результаты: {results}")
    print("💡 Последовательно заняло бы: 2+1+3 = 6 секунд!")


# ===================================================================================
# ПРИМЕР 2: АСИНХРОННОЕ ЧТЕНИЕ ФАЙЛОВ
# ===================================================================================

async def read_file_async(filename):
    """
    Асинхронное чтение файла - конкурентность при I/O операциях
    """
    print(f"📂 Читаю файл {filename}...")
    async with aiofiles.open(filename, 'r') as f:
        # await f.read() - ждём чтения с диска
        # Event loop может переключиться на другие задачи!
        content = await f.read()
        print(f"✅ Прочитан {filename} ({len(content)} символов)")
        return len(content)


async def write_file_async(filename, content):
    """
    Асинхронная запись в файл
    """
    print(f"💾 Записываю в {filename}...")
    async with aiofiles.open(filename, 'w') as f:
        # await f.write() - ждём записи на диск
        await f.write(content)
        print(f"✅ Записан {filename}")


async def demo_real_file_operations():
    """
    Работа с несколькими файлами КОНКУРЕНТНО
    """
    print("\n" + "="*80)
    print("ПРИМЕР 2: АСИНХРОННАЯ РАБОТА С ФАЙЛАМИ")
    print("="*80 + "\n")
    
    # Создаём тестовые файлы
    test_files = {
        '/tmp/test1.txt': 'A' * 10000,
        '/tmp/test2.txt': 'B' * 20000,
        '/tmp/test3.txt': 'C' * 15000,
    }
    
    start = time.time()
    
    # Записываем все файлы КОНКУРЕНТНО
    await asyncio.gather(*[
        write_file_async(filename, content)
        for filename, content in test_files.items()
    ])
    
    # Читаем все файлы КОНКУРЕНТНО
    results = await asyncio.gather(*[
        read_file_async(filename)
        for filename in test_files.keys()
    ])
    
    elapsed = time.time() - start
    print(f"\n⏱️  Время: {elapsed:.2f}с")
    print(f"📊 Прочитано байт: {results}")


# ===================================================================================
# ПРИМЕР 3: БАЗА ДАННЫХ (симуляция с aiosqlite)
# ===================================================================================

async def db_query_simulation(query_id, delay):
    """
    Симуляция запроса к БД
    В реальности: await conn.execute(sql) - ждём ответ от БД
    """
    print(f"🗄️  Запрос {query_id} к базе данных...")
    # В реальности здесь был бы: await conn.execute(...)
    await asyncio.sleep(delay)  # Симуляция задержки БД
    print(f"✅ Запрос {query_id} выполнен")
    return f"Результат запроса {query_id}"


async def demo_database_queries():
    """
    Множественные запросы к БД КОНКУРЕНТНО
    
    Реальный пример с asyncpg (PostgreSQL):
    
    async with pool.acquire() as conn:
        results = await asyncio.gather(
            conn.fetch('SELECT * FROM users WHERE id = $1', 1),
            conn.fetch('SELECT * FROM orders WHERE user_id = $1', 1),
            conn.fetch('SELECT * FROM products WHERE category = $1', 'books')
        )
    """
    print("\n" + "="*80)
    print("ПРИМЕР 3: КОНКУРЕНТНЫЕ ЗАПРОСЫ К БД")
    print("="*80 + "\n")
    
    start = time.time()
    
    # Выполняем 5 запросов к БД КОНКУРЕНТНО
    results = await asyncio.gather(*[
        db_query_simulation(i, delay=1.5)
        for i in range(1, 6)
    ])
    
    elapsed = time.time() - start
    print(f"\n⏱️  Время: {elapsed:.2f}с (примерно 1.5 сек)")
    print("💡 Последовательно заняло бы: 1.5 * 5 = 7.5 секунд!")


# ===================================================================================
# ПРИМЕР 4: РЕАЛЬНЫЙ ВЕБ-СКРЕЙПЕР
# ===================================================================================

async def scrape_page(session, url):
    """
    Реальный веб-скрейпер - парсим данные с сайта
    """
    try:
        async with session.get(url, timeout=10) as response:
            # await response.text() - ждём загрузки HTML
            html = await response.text()
            
            # Здесь можно парсить HTML с BeautifulSoup
            # soup = BeautifulSoup(html, 'html.parser')
            # data = soup.find_all('div', class_='product')
            
            title_start = html.find('<title>')
            title_end = html.find('</title>')
            if title_start != -1 and title_end != -1:
                title = html[title_start+7:title_end]
            else:
                title = "No title"
            
            print(f"✅ {url}: {title[:50]}...")
            return {'url': url, 'title': title, 'size': len(html)}
    except Exception as e:
        print(f"❌ Ошибка при загрузке {url}: {e}")
        return None


async def demo_web_scraping():
    """
    Скрейпинг множества страниц КОНКУРЕНТНО
    """
    print("\n" + "="*80)
    print("ПРИМЕР 4: ВЕБ-СКРЕЙПИНГ")
    print("="*80 + "\n")
    
    urls = [
        'http://example.com',
        'http://httpbin.org/html',
        'http://httpbin.org/robots.txt',
    ]
    
    start = time.time()
    
    async with aiohttp.ClientSession() as session:
        # Скрейпим все страницы КОНКУРЕНТНО!
        results = await asyncio.gather(*[
            scrape_page(session, url) for url in urls
        ])
    
    elapsed = time.time() - start
    print(f"\n⏱️  Время: {elapsed:.2f}с")
    print(f"📊 Обработано страниц: {len([r for r in results if r])}")


# ===================================================================================
# ПРИМЕР 5: API С ОГРАНИЧЕНИЕМ СКОРОСТИ (Rate Limiting)
# ===================================================================================

async def api_call_with_rate_limit(session, endpoint, semaphore):
    """
    API запрос с ограничением количества одновременных запросов
    """
    async with semaphore:  # Ограничиваем конкурентность
        print(f"📡 API запрос: {endpoint}")
        async with session.get(f'http://httpbin.org{endpoint}') as response:
            data = await response.json()  # await - ждём JSON
            print(f"✅ Ответ от {endpoint}")
            return data


async def demo_rate_limited_api():
    """
    Делаем много API запросов, но не более 3 одновременно
    """
    print("\n" + "="*80)
    print("ПРИМЕР 5: API С ОГРАНИЧЕНИЕМ СКОРОСТИ")
    print("="*80 + "\n")
    
    # Максимум 3 одновременных запроса
    semaphore = asyncio.Semaphore(3)
    
    endpoints = [f'/delay/{i%3 + 1}' for i in range(10)]
    
    start = time.time()
    
    async with aiohttp.ClientSession() as session:
        results = await asyncio.gather(*[
            api_call_with_rate_limit(session, ep, semaphore)
            for ep in endpoints
        ])
    
    elapsed = time.time() - start
    print(f"\n⏱️  Время: {elapsed:.2f}с")
    print(f"📊 Выполнено запросов: {len(results)}")


# ===================================================================================
# ПРИМЕР 6: КОМБИНИРОВАННЫЙ - HTTP + ФАЙЛЫ + ОБРАБОТКА
# ===================================================================================

async def download_and_save(session, url, filename):
    """
    Загружаем данные из интернета и сохраняем в файл
    ДВЕ I/O операции: HTTP + файл
    """
    print(f"⬇️  Загружаю {url}...")
    
    # I/O операция 1: HTTP запрос
    async with session.get(url) as response:
        data = await response.text()
    
    print(f"💾 Сохраняю в {filename}...")
    
    # I/O операция 2: запись в файл
    async with aiofiles.open(filename, 'w') as f:
        await f.write(data)
    
    print(f"✅ Готово: {filename}")
    return filename


async def demo_download_and_save():
    """
    Загружаем несколько URL и сохраняем КОНКУРЕНТНО
    """
    print("\n" + "="*80)
    print("ПРИМЕР 6: ЗАГРУЗКА И СОХРАНЕНИЕ")
    print("="*80 + "\n")
    
    tasks = [
        ('http://httpbin.org/html', '/tmp/page1.html'),
        ('http://httpbin.org/robots.txt', '/tmp/robots.txt'),
        ('http://example.com', '/tmp/example.html'),
    ]
    
    start = time.time()
    
    async with aiohttp.ClientSession() as session:
        results = await asyncio.gather(*[
            download_and_save(session, url, filename)
            for url, filename in tasks
        ])
    
    elapsed = time.time() - start
    print(f"\n⏱️  Время: {elapsed:.2f}с")
    print(f"📊 Сохранено файлов: {len(results)}")


# ===================================================================================
# ГЛАВНАЯ ФУНКЦИЯ
# ===================================================================================

async def main():
    """
    Запускаем все примеры
    """
    print("\n" + "="*80)
    print("  РЕАЛЬНЫЕ ПРИМЕРЫ ASYNCIO БЕЗ asyncio.sleep()")
    print("="*80)
    
    # Примеры с реальными HTTP запросами
    try:
        await demo_real_http_requests()
    except Exception as e:
        print(f"⚠️  Ошибка в HTTP примере: {e}")
    
    # Примеры с файлами
    try:
        await demo_real_file_operations()
    except Exception as e:
        print(f"⚠️  Ошибка в файловом примере: {e}")
    
    # Симуляция БД
    await demo_database_queries()
    
    # Веб-скрейпинг
    try:
        await demo_web_scraping()
    except Exception as e:
        print(f"⚠️  Ошибка в скрейпинге: {e}")
    
    # API с ограничением
    try:
        await demo_rate_limited_api()
    except Exception as e:
        print(f"⚠️  Ошибка в API примере: {e}")
    
    # Загрузка и сохранение
    try:
        await demo_download_and_save()
    except Exception as e:
        print(f"⚠️  Ошибка в загрузке: {e}")
    
    print("\n" + "="*80)
    print("  КЛЮЧЕВОЙ МОМЕНТ:")
    print("  Конкурентность работает при ЛЮБЫХ I/O операциях:")
    print("  • HTTP запросы (await response.text())")
    print("  • Файлы (await file.read())")
    print("  • БД (await conn.execute())")
    print("  • WebSockets (await ws.recv())")
    print("  • Любые операции с 'await', которые ЖДУТ внешних ресурсов")
    print("="*80 + "\n")


if __name__ == "__main__":
    # Для запуска нужны библиотеки:
    # pip install aiohttp aiofiles
    
    asyncio.run(main())


"""
УСТАНОВКА ЗАВИСИМОСТЕЙ:
========================

pip install aiohttp aiofiles

РЕАЛЬНЫЕ БИБЛИОТЕКИ ДЛЯ ASYNCIO:
=================================

🌐 HTTP/API:
   - aiohttp - HTTP клиент/сервер
   - httpx - современная альтернатива aiohttp

📁 Файлы:
   - aiofiles - асинхронная работа с файлами

🗄️ Базы данных:
   - asyncpg - PostgreSQL
   - motor - MongoDB
   - aiosqlite - SQLite
   - aiomysql - MySQL

🔌 WebSockets:
   - websockets - WebSocket клиент/сервер

📨 Очереди:
   - aio-pika - RabbitMQ
   - aioredis - Redis

ВСЕ ЭТИ БИБЛИОТЕКИ ДАЮТ КОНКУРЕНТНОСТЬ БЕЗ asyncio.sleep()!
"""
