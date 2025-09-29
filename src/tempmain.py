# temp_main.py
from parser import CodeParser

def test_parser():
    print("=== Тест нового парсера ===\n")
    
    test_code = """
numbers = [1, 2, 3, 4, 5]
sum = 0

for num in numbers:
    if num % 2 == 0:
        sum += num
    else:
        continue

print(f"Сумма четных: {sum}")
"""
    
    parser = CodeParser()
    elements = parser.parse(test_code)
    
    print(f"Найдено {len(elements)} элементов:\n")
    
    for elem in elements:
        print(elem)
        # print(f"ID: {elem['id']}")
        # print(f"Тип: {elem['type']}")
        # print(f"Метка: {elem['label']}")
        # print(f"Дети: {elem['children']}")
        # print(f"Тип ветки: {elem['branch_type']}")
        # print("-" * 50)

if __name__ == "__main__":
    test_parser()