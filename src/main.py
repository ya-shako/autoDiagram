from parser import CodeParser
from visualizer import GOSTVisualizer
from drawio_exporter import DrawIOExporter

def main():
    print("=== autoDiagram ===")
    
    code = """
numbers = [1, 2, 3, 4, 5]
sum = 0

for num in numbers:
    if num % 2 == 0:
        sum += num
    else:
        continue

print(f"Сумма четных: {sum}")
"""
    
    # Парсинг
    parser = CodeParser()
    elements = parser.parse(code)
    connections = parser.get_connections()  # Получаем связи
    
    print(f"Найдено {len(elements)} элементов:")
    for elem in elements:
        print(f"  [{elem['type']}] {elem['label']}")
    
    print(f"Связи: {connections}")
    
    # SVG экспорт
    if elements:
        visualizer = GOSTVisualizer()
        # Передаем connections как именованный аргумент
        visualizer.create_svg(elements, connections, "output/flowchart.svg")
        print("SVG блок-схема создана!")
        
        # Draw.io экспорт
        drawio_exporter = DrawIOExporter()
        drawio_exporter.export(elements, "output/flowchart.drawio")
        print("Draw.io файл создан!")
        
    else:
        print("Не удалось распарсить код")

if __name__ == "__main__":
    main()