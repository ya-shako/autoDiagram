from visualizer import GOSTVisualizer

def test_simple():
    """Простой тест с ручными данными"""
    test_elements = [
        {'id': '1', 'type': 'process', 'label': 'numbers = [1, 2, 3, 4, 5]'},
        {'id': '2', 'type': 'process', 'label': 'sum = 0'},
        {'id': '3', 'type': 'loop_for', 'label': 'for num in numbers'},
        {'id': '4', 'type': 'decision', 'label': 'num % 2 == 0'},
        {'id': '5', 'type': 'process', 'label': 'sum += num'},
        {'id': '6', 'type': 'process', 'label': 'continue'},
        {'id': '7', 'type': 'process', 'label': 'print(sum)'},
    ]
    
    visualizer = GOSTVisualizer()
    visualizer.create_svg(test_elements, "debug_flowchart.svg")
    print("Тестовая блок-схема создана!")

if __name__ == "__main__":
    test_simple()