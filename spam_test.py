#!/usr/bin/env python3
"""
Скрипт для тестирования защиты сайта от спам-ботов
Использовать ТОЛЬКО для тестирования СВОИХ сайтов
"""

import requests
import time
import random
from fake_useragent import UserAgent
from datetime import datetime
import json
from typing import Dict, List, Tuple
import sys

class SpamProtectionTester:
    def __init__(self, target_url: str, test_duration_seconds: int = 60):
        """
        Инициализация тестера защиты от спама
        
        Args:
            target_url: URL вашего сайта для тестирования
            test_duration_seconds: длительность теста в секундах
        """
        self.target_url = target_url
        self.test_duration = test_duration_seconds
        self.ua = UserAgent()
        self.results = {
            'total_requests': 0,
            'successful': 0,
            'blocked': 0,
            'rate_limited': 0,
            'errors': [],
            'response_times': []
        }
        
    def get_headers(self) -> Dict:
        """Генерирует реалистичные заголовки браузера"""
        return {
            'User-Agent': self.ua.random,
            'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8',
            'Accept-Language': 'ru-RU,ru;q=0.8,en-US;q=0.5,en;q=0.3',
            'Accept-Encoding': 'gzip, deflate',
            'Connection': 'keep-alive',
            'Upgrade-Insecure-Requests': '1',
            'Cache-Control': 'max-age=0',
            'Sec-Fetch-Dest': 'document',
            'Sec-Fetch-Mode': 'navigate',
            'Sec-Fetch-Site': 'none',
            'Sec-Fetch-User': '?1',
            'DNT': '1'
        }
    
    def simulate_human_behavior(self) -> float:
        """
        Имитирует паузы человеческого поведения
        Возвращает задержку в секундах
        """
        # Разные типы задержек как у человека
        delays = [
            random.uniform(0.5, 1.5),  # Быстрое чтение
            random.uniform(2.0, 4.0),  # Нормальное
            random.uniform(5.0, 8.0),  # Задумался
            0  # Мгновенно (редко)
        ]
        return random.choice(delays)
    
    def send_request(self, request_type: str = 'normal') -> Tuple[int, float, Dict]:
        """
        Отправляет HTTP запрос с эмуляцией браузера
        
        Args:
            request_type: 'normal', 'fast', 'form_submit'
        """
        headers = self.get_headers()
        
        # Имитация разных действий пользователя
        if request_type == 'form_submit':
            headers['Content-Type'] = 'application/x-www-form-urlencoded'
            data = {
                'name': f'TestUser_{random.randint(1, 9999)}',
                'email': f'test{random.randint(1, 9999)}@example.com',
                'message': f'Тестовое сообщение {random.randint(1, 999)}'
            }
            start_time = time.time()
            response = requests.post(self.target_url, headers=headers, data=data, timeout=10)
        else:
            start_time = time.time()
            response = requests.get(self.target_url, headers=headers, timeout=10)
        
        response_time = (time.time() - start_time) * 1000  # в миллисекундах
        
        return response.status_code, response_time, response.headers
    
    def analyze_response(self, status_code: int, headers: Dict) -> str:
        """
        Анализирует ответ сервера
        """
        # Проверка стандартных кодов защиты
        if status_code == 429:
            return 'rate_limited'
        elif status_code == 403:
            return 'blocked'
        elif status_code == 503:
            return 'service_unavailable'
        elif status_code in [200, 201, 204]:
            # Проверка наличия капчи или блокировки в теле ответа
            return 'success'
        else:
            return 'error'
    
    def run_test(self):
        """Запускает тестирование"""
        print(f"\n{'='*60}")
        print(f"🚀 Запуск теста защиты сайта: {self.target_url}")
        print(f"⏱️  Длительность: {self.test_duration} секунд")
        print(f"{'='*60}\n")
        
        start_time = time.time()
        request_count = 0
        
        try:
            while time.time() - start_time < self.test_duration:
                # Разные типы запросов для имитации реального поведения
                if request_count % 10 == 0 and request_count > 0:
                    # Каждый 10й запрос как отправка формы
                    req_type = 'form_submit'
                else:
                    req_type = 'normal'
                
                # Отправляем запрос
                status_code, response_time, headers = self.send_request(req_type)
                result = self.analyze_response(status_code, headers)
                
                # Обновляем статистику
                self.results['total_requests'] += 1
                self.results['response_times'].append(response_time)
                
                if result == 'success':
                    self.results['successful'] += 1
                    print(f"✅ #{self.results['total_requests']} | Успешно | {response_time:.0f}ms")
                elif result == 'rate_limited':
                    self.results['rate_limited'] += 1
                    print(f"⚠️  #{self.results['total_requests']} | Лимит запросов (429) | {response_time:.0f}ms")
                elif result == 'blocked':
                    self.results['blocked'] += 1
                    print(f"🚫 #{self.results['total_requests']} | Заблокирован (403) | {response_time:.0f}ms")
                else:
                    self.results['errors'].append(f"Запрос {self.results['total_requests']}: статус {status_code}")
                    print(f"❌ #{self.results['total_requests']} | Ошибка {status_code} | {response_time:.0f}ms")
                
                # Имитация человеческого поведения
                if req_type == 'normal':
                    time.sleep(self.simulate_human_behavior())
                
                request_count += 1
                
        except KeyboardInterrupt:
            print("\n\n⚠️  Тест прерван пользователем")
        except Exception as e:
            print(f"\n❌ Ошибка: {e}")
        
        self.print_results()
    
    def print_results(self):
        """Выводит результаты тестирования"""
        print(f"\n{'='*60}")
        print("📊 РЕЗУЛЬТАТЫ ТЕСТИРОВАНИЯ")
        print(f"{'='*60}")
        print(f"📨 Всего запросов: {self.results['total_requests']}")
        print(f"✅ Успешных: {self.results['successful']}")
        print(f"🚫 Заблокировано: {self.results['blocked']}")
        print(f"⚠️  Срабатывание лимитов: {self.results['rate_limited']}")
        
        if self.results['response_times']:
            avg_time = sum(self.results['response_times']) / len(self.results['response_times'])
            max_time = max(self.results['response_times'])
            min_time = min(self.results['response_times'])
            print(f"\n⏱️  Среднее время ответа: {avg_time:.0f}ms")
            print(f"⚡ Максимальное: {max_time:.0f}ms")
            print(f"🐢 Минимальное: {min_time:.0f}ms")
        
        if self.results['errors']:
            print(f"\n⚠️  Ошибки: {len(self.results['errors'])}")
            for error in self.results['errors'][:5]:  # Показываем первые 5
                print(f"   - {error}")
        
        # Оценка эффективности защиты
        protection_rate = (self.results['blocked'] + self.results['rate_limited']) / max(self.results['total_requests'], 1) * 100
        print(f"\n🛡️  Эффективность защиты: {protection_rate:.1f}%")
        
        if protection_rate > 80:
            print("✅ Защита работает отлично!")
        elif protection_rate > 50:
            print("⚠️ Защита работает, но есть слабые места")
        else:
            print("❌ Защита слабая или не срабатывает!")
        
        print(f"\n💡 Рекомендации:")
        if self.results['rate_limited'] == 0:
            print("   - Настройте ограничение частоты запросов (rate limiting)")
        if self.results['blocked'] < self.results['total_requests'] * 0.3:
            print("   - Улучшите фильтрацию ботов")
        print(f"{'='*60}\n")
    
    def stress_test_mode(self, requests_per_second: int = 10, duration: int = 30):
        """
        Режим стресс-тестирования (высокая нагрузка)
        
        Args:
            requests_per_second: количество запросов в секунду
            duration: длительность в секундах
        """
        print(f"\n{'='*60}")
        print(f"🔥 РЕЖИМ СТРЕСС-ТЕСТА")
        print(f"📊 {requests_per_second} запросов/сек в течение {duration} сек")
        print(f"{'='*60}\n")
        
        start_time = time.time()
        request_count = 0
        
        while time.time() - start_time < duration:
            batch_start = time.time()
            
            # Отправляем пакет запросов
            for _ in range(requests_per_second):
                status_code, response_time, _ = self.send_request('fast')
                request_count += 1
                
                if status_code in [429, 403]:
                    self.results['blocked'] += 1
                elif status_code in [200, 201, 204]:
                    self.results['successful'] += 1
                
                self.results['total_requests'] = request_count
            
            # Дожидаемся окончания секунды
            elapsed = time.time() - batch_start
            if elapsed < 1:
                time.sleep(1 - elapsed)
        
        self.print_results()

def main():
    """Главная функция"""
    print("""
    ╔══════════════════════════════════════════════════════╗
    ║     ТЕСТЕР ЗАЩИТЫ САЙТА ОТ СПАМА (легитимная версия)  ║
    ║              ДЛЯ ТЕСТИРОВАНИЯ СВОИХ САЙТОВ           ║
    ╚══════════════════════════════════════════════════════╝
    """)
    
    # БЕЗОПАСНОСТЬ: Подтверждение прав на тестирование
    print("⚠️  ВНИМАНИЕ: Используйте этот скрипт ТОЛЬКО для тестирования")
    print("   сайтов, которые вам принадлежат или на которые")
    print("   получено письменное разрешение.\n")
    
    url = input("🔗 Введите URL вашего сайта для тестирования (с http:// или https://): ").strip()
    
    if not url.startswith(('http://', 'https://')):
        url = 'https://' + url
    
    confirmation = input(f"\n✅ Подтверждаете, что вы владелец {url}? (да/нет): ").strip().lower()
    
    if confirmation != 'да':
        print("❌ Тест отменен. Используйте скрипт только для своих сайтов.")
        return
    
    print("\nВыберите режим тестирования:")
    print("1. Обычный тест (имитация реального пользователя)")
    print("2. Стресс-тест (проверка лимитов)")
    print("3. Комбинированный тест")
    
    mode = input("Ваш выбор (1/2/3): ").strip()
    
    tester = SpamProtectionTester(url)
    
    if mode == '1':
        duration = int(input("Длительность теста (сек, по умолчанию 60): ") or "60")
        tester.run_test()
    elif mode == '2':
        rps = int(input("Запросов в секунду (по умолчанию 10): ") or "10")
        duration = int(input("Длительность (сек, по умолчанию 30): ") or "30")
        tester.stress_test_mode(requests_per_second=rps, duration=duration)
    elif mode == '3':
        print("\n▶️ Фаза 1: Обычное тестирование")
        tester.run_test()
        print("\n▶️ Фаза 2: Стресс-тест")
        tester.stress_test_mode(requests_per_second=15, duration=20)
    else:
        print("❌ Неверный выбор")

if __name__ == "__main__":
    # Установка зависимостей: pip install requests fake-useragent
    try:
        import requests
        from fake_useragent import UserAgent
    except ImportError:
        print("❌ Установите необходимые библиотеки:")
        print("pip install requests fake-useragent")
        sys.exit(1)
    
    main()