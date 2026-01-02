import time
import json
import re
from datasketch import HyperLogLog

class IPAddressAnalyzer:
    def __init__(self, file_path):
        self.file_path = file_path
        self.ip_list = []

    def load_data(self):
        """
        Завантажує дані з лог-файлу, витягує IP-адреси за допомогою регулярного виразу.
        Ігнорує некоректні рядки.
        """
        # Регулярний вираз для пошуку IPv4
        ip_pattern = re.compile(r'\b(?:[0-9]{1,3}\.){3}[0-9]{1,3}\b')
        
        try:
            with open(self.file_path, 'r', encoding='utf-8') as file:
                for line in file:
                    match = ip_pattern.search(line)
                    if match:
                        self.ip_list.append(match.group())
            print(f"Дані успішно завантажені. Оброблено записів: {len(self.ip_list)}")
        except FileNotFoundError:
            print(f"Помилка: Файл {self.file_path} не знайдено.")
        except Exception as e:
            print(f"Виникла помилка при читанні файлу: {e}")

    def count_exact(self):
        """Точний підрахунок унікальних IP за допомогою set."""
        start_time = time.perf_counter()
        unique_ips = set(self.ip_list)
        count = len(unique_ips)
        end_time = time.perf_counter()
        return float(count), end_time - start_time

    def count_hll(self, p=12):
        """
        Наближений підрахунок за допомогою HyperLogLog.
        p=12 забезпечує точність приблизно 1.6%.
        """
        hll = HyperLogLog(p=p)
        start_time = time.perf_counter()
        for ip in self.ip_list:
            hll.update(ip.encode('utf8'))
        count = hll.count()
        end_time = time.perf_counter()
        return float(count), end_time - start_time

    def run_comparison(self):
        """Запускає обидва методи та виводить порівняльну таблицю."""
        if not self.ip_list:
            print("Список IP порожній. Спочатку завантажте дані.")
            return

        exact_count, exact_time = self.count_exact()
        hll_count, hll_time = self.count_hll()

        print("\nРезультати порівняння:")
        print(f"{'':<25} {'Точний підрахунок':<20} {'HyperLogLog':<20}")
        print(f"{'Унікальні елементи':<25} {exact_count:<20.1f} {hll_count:<20.1f}")
        print(f"{'Час виконання (сек.)':<25} {exact_time:<20.4f} {hll_time:<20.4f}")

if __name__ == "__main__":
    log_file = "/Users/oie/Documents/my_python_repository/homeworks/topic_5_algorithms/lms-stage-access.log"
    
    analyzer = IPAddressAnalyzer(log_file)
    analyzer.load_data()
    analyzer.run_comparison()

#Результати порівняння:
#                          Точний підрахунок    HyperLogLog         
#Унікальні елементи        28.0                 28.1                
#Час виконання (сек.)      0.0004               0.0348        
#На малих даних HyperLogLog працює повільніше через накладні витрати на ініціалізацію та обробку, але на великих наборах даних його переваги стають очевидними.