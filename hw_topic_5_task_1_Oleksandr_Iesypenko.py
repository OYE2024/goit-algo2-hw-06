import math
import hashlib

class BloomFilter:
    def __init__(self, n, p):
        """
        n: очікувана кількість елементів
        p: бажана ймовірність false positive (0.01)
        """
        # Розрахунок оптимального розміру бітового масиву (m)
        self.size = int(-(n * math.log(p)) / (math.log(2) ** 2))
        
        # Розрахунок оптимальної кількості хеш-функцій (k)
        self.hash_count = int((self.size / n) * math.log(2))
        
        # Бітовий масив (використовуємо велике число як масив бітів для економії пам'яті)
        self.bit_array = 0

    def _get_hashes(self, item):
        """Генерує k різних індексів для одного елемента"""
        hashes = []
        for i in range(self.hash_count):
            # Використовуємо сіль (salt) для створення різних хешів з одного рядка
            hash_res = hashlib.sha256(f"{i}{item}".encode()).hexdigest()
            index = int(hash_res, 16) % self.size
            hashes.append(index)
        return hashes

    def add(self, item):
        """Додає елемент до фільтра"""
        if not isinstance(item, str) or not item:
            return
        
        for index in self._get_hashes(item):
            self.bit_array |= (1 << index)

    def check(self, item):
        """Перевіряє наявність елемента у фільтрі"""
        if not isinstance(item, str) or not item:
            return False
        
        for index in self._get_hashes(item):
            if not (self.bit_array & (1 << index)):
                return False  # Точно немає
        return True  # Можливо є

def check_password_uniqueness(filter_instance, new_passwords):
    results = []
    for pwd in new_passwords:
        # Перевірка на коректність типу даних
        if not isinstance(pwd, str) or pwd.strip() == "":
            results.append((pwd, "Invalid password"))
            continue
            
        if filter_instance.check(pwd):
            results.append((pwd, "Already used (possibly)"))
        else:
            # Якщо пароль унікальний, додаємо його у фільтр для майбутніх перевірок
            filter_instance.add(pwd)
            results.append((pwd, "Unique"))
    return results

# Приклад використання
if __name__ == "__main__":
    # Очікуємо 1000 паролів з точністю 1% (не використовую num_hashes явно)
    bloom = BloomFilter(n=1000, p=0.01)
    
    # Початкова база (симулюємо існуючи паролі)
    existing_passwords = ["password123", "admin123", "qwerty123"]
    for p in existing_passwords:
        bloom.add(p)
    
    # Перевірка нових паролів
    new_passwords_to_check = ["password123", "newpassword", "admin123", "guest"]

    results = check_password_uniqueness(bloom, new_passwords_to_check)

    for pwd, status in results:
        print(f"Password: '{pwd}' -> Status: {status}")