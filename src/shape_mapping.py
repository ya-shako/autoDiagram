"""
Конфигурация фигур блок-схем по ГОСТ
Пользователь может изменять эти настройки под свои нужды
"""

# Соответствие типов элементов фигурам ГОСТ
SHAPE_CONFIG = {
    'process': {
        'shape': 'rectangle',
        'label': 'Процесс',
        'width': 160,
        'height': 60,
        'style': {
            'fill': '#ffffff',
            'stroke': '#000000',
            'stroke_width': 2,
            'rounded': 0
        }
    },
    'decision': {
        'shape': 'diamond',
        'label': 'Решение',
        'width': 140,
        'height': 140,
        'style': {
            'fill': '#ffffff',
            'stroke': '#000000',
            'stroke_width': 2
        }
    },
    'loop_while': {
        'shape': 'hexagon',
        'label': 'Цикл While',
        'width': 160,
        'height': 80,
        'style': {
            'fill': '#ffffff',
            'stroke': '#000000',
            'stroke_width': 2
        }
    },
    'loop_for': {
        'shape': 'hexagon', 
        'label': 'Цикл For',
        'width': 160,
        'height': 80,
        'style': {
            'fill': '#ffffff',
            'stroke': '#000000',
            'stroke_width': 2
        }
    },
    'function': {
        'shape': 'rounded_rectangle',
        'label': 'Функция',
        'width': 180,
        'height': 60,
        'style': {
            'fill': '#ffffff',
            'stroke': '#000000',
            'stroke_width': 2,
            'rounded': 15
        }
    },
    'input_output': {
        'shape': 'parallelogram',
        'label': 'Ввод/Вывод',
        'width': 160,
        'height': 60,
        'style': {
            'fill': '#ffffff',
            'stroke': '#000000',
            'stroke_width': 2
        }
    },
    'terminal': {
        'shape': 'ellipse',
        'label': 'Начало/Конец',
        'width': 120,
        'height': 60,
        'style': {
            'fill': '#ffffff',
            'stroke': '#000000',
            'stroke_width': 2
        }
    }
}

# Настройки стрелок
ARROW_CONFIG = {
    'stroke': '#000000',
    'stroke_width': 2,
    'arrow_size': 10,
    'styles': {
        'sequential': 'edgeStyle=orthogonalEdgeStyle;rounded=0;html=1;',
        'branch': 'edgeStyle=orthogonalEdgeStyle;rounded=0;html=1;'
    }
}

# Настройки компоновки
LAYOUT_CONFIG = {
    'start_x': 100,
    'start_y': 100,
    'vertical_spacing': 80,
    'horizontal_spacing': 100,
    'branch_spacing': 150
}

# Настройки текста
TEXT_CONFIG = {
    'font_family': 'Arial',
    'font_size': 11,
    'color': '#000000',
    'max_length': 30  # Максимальная длина текста в блоке
}

def get_shape_config(element_type):
    """Получить конфигурацию для типа элемента"""
    return SHAPE_CONFIG.get(element_type, SHAPE_CONFIG['process'])

def update_shape_config(element_type, new_config):
    """Обновить конфигурацию для типа элемента"""
    if element_type in SHAPE_CONFIG:
        SHAPE_CONFIG[element_type].update(new_config)
    else:
        SHAPE_CONFIG[element_type] = new_config

def save_config_to_file(filename='shape_config.json'):
    """Сохранить конфигурацию в файл"""
    import json
    config = {
        'shapes': SHAPE_CONFIG,
        'arrows': ARROW_CONFIG,
        'layout': LAYOUT_CONFIG,
        'text': TEXT_CONFIG
    }
    with open(filename, 'w', encoding='utf-8') as f:
        json.dump(config, f, indent=2, ensure_ascii=False)

def load_config_from_file(filename='shape_config.json'):
    """Загрузить конфигурацию из файла"""
    import json
    global SHAPE_CONFIG, ARROW_CONFIG, LAYOUT_CONFIG, TEXT_CONFIG
    try:
        with open(filename, 'r', encoding='utf-8') as f:
            config = json.load(f)
            SHAPE_CONFIG = config.get('shapes', SHAPE_CONFIG)
            ARROW_CONFIG = config.get('arrows', ARROW_CONFIG)
            LAYOUT_CONFIG = config.get('layout', LAYOUT_CONFIG)
            TEXT_CONFIG = config.get('text', TEXT_CONFIG)
    except FileNotFoundError:
        print(f"Конфигурационный файл {filename} не найден, используются настройки по умолчанию")