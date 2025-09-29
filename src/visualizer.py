import svgwrite
import os
from typing import List, Dict
from layout import LayoutManager

class GOSTVisualizer:
    def __init__(self, width=1600, height=1200):
        self.dwg = None
        self.width = width
        self.height = height
        self.layout_manager = LayoutManager()
        self.element_positions = {}
    
    def create_svg(self, elements: List[Dict], connections: List, filename: str):
        """Создание SVG файла с блок-схемой по ГОСТ"""
        
        os.makedirs(os.path.dirname(filename), exist_ok=True)
        self.dwg = svgwrite.Drawing(filename, size=(self.width, self.height))
        
        self._add_title("Блок-схема программы")
        
        # Рассчитываем layout
        self.element_positions = self.layout_manager.calculate_layout(elements)
        
        # Рендерим все элементы
        for element in elements:
            self._render_element(element)
        
        # Соединяем элементы стрелками с учетом ветвлений
        self._connect_elements_with_branches(elements, connections)
        
        self.dwg.save()
        print(f"Блок-схема сохранена в {filename}")
    
    def _add_title(self, title: str):
        """Добавление заголовка"""
        self.dwg.add(self.dwg.text(
            title, 
            insert=(self.width/2, 40),
            text_anchor="middle",
            font_size="20px",
            font_weight="bold"
        ))
    
    def _render_element(self, element: Dict):
        """Рендеринг элемента по ГОСТ"""
        elem_type = element['type']
        label = element['label']
        elem_id = element['id']
        
        if elem_id not in self.element_positions:
            return
            
        x, y = self.element_positions[elem_id]
        element_width = self.layout_manager.element_width
        element_height = self.layout_manager.element_height
        
        if elem_type == 'process':
            self._draw_rectangle(x, y, label, element_width, element_height)
        elif elem_type == 'decision':
            self._draw_diamond(x, y, label, element_width, element_height)
        elif elem_type in ['loop_while', 'loop_for']:
            self._draw_hexagon(x, y, label, element_width, element_height)
        elif elem_type == 'function':
            self._draw_rounded_rectangle(x, y, label, element_width, element_height)
        else:
            self._draw_rectangle(x, y, label, element_width, element_height)
    
    def _draw_rectangle(self, x: int, y: int, label: str, width: int, height: int):
        """Прямоугольник - процесс по ГОСТ"""
        rect = self.dwg.rect(
            insert=(x, y),
            size=(width, height),
            fill='white',
            stroke='black',
            stroke_width=2
        )
        self.dwg.add(rect)
        self._add_text(x, y, width, height, label)
    
    def _draw_diamond(self, x: int, y: int, label: str, width: int, height: int):
        """Ромб - решение по ГОСТ"""
        center_x = x + width / 2
        center_y = y + height / 2
        
        diamond = self.dwg.polygon([
            (center_x, y),
            (x + width, center_y),
            (center_x, y + height),
            (x, center_y)
        ], fill='white', stroke='black', stroke_width=2)
        self.dwg.add(diamond)
        self._add_text(x, y, width, height, label)
    
    def _draw_hexagon(self, x: int, y: int, label: str, width: int, height: int):
        """Шестиугольник - цикл по ГОСТ"""
        points = [
            (x + 30, y),
            (x + width - 30, y),
            (x + width, y + height/2),
            (x + width - 30, y + height),
            (x + 30, y + height),
            (x, y + height/2)
        ]
        
        hexagon = self.dwg.polygon(points, fill='white', stroke='black', stroke_width=2)
        self.dwg.add(hexagon)
        self._add_text(x, y, width, height, label)
    
    def _draw_rounded_rectangle(self, x: int, y: int, label: str, width: int, height: int):
        """Скругленный прямоугольник - функция по ГОСТ"""
        rect = self.dwg.rect(
            insert=(x, y),
            size=(width, height),
            fill='white',
            stroke='black',
            stroke_width=2,
            rx=15,
            ry=15
        )
        self.dwg.add(rect)
        self._add_text(x, y, width, height, label)
    
    def _add_text(self, x: int, y: int, width: int, height: int, text: str):
        """Добавление текста"""
        # Упрощенный текст без переноса
        self.dwg.add(self.dwg.text(
            text,
            insert=(x + 10, y + height/2 + 5),
            font_size='11px',
            font_family='Arial'
        ))
    
    def _connect_elements_with_branches(self, elements: List[Dict], connections: List):
        """Соединение элементов с учетом ветвлений"""
        element_dict = {elem['id']: elem for elem in elements}
        
        # Сначала обрабатываем специальные связи (if/else)
        for source_id, target_id, branch_type in connections:
            if source_id in self.element_positions and target_id in self.element_positions:
                self._draw_branch_connection(source_id, target_id, branch_type)
        
        # Затем обычные последовательные связи (только для элементов с общим родителем)
        for i in range(len(elements) - 1):
            current_id = elements[i]['id']
            next_id = elements[i + 1]['id']
            
            # Пропускаем если связь уже нарисована через ветвления
            connection_exists = any(
                conn[0] == current_id and conn[1] == next_id 
                for conn in connections
            )
            if connection_exists:
                continue
                
            # Соединяем только если у элементов общий родитель
            current_parent = elements[i].get('parent_id')
            next_parent = elements[i + 1].get('parent_id')
            
            if (current_id in self.element_positions and 
                next_id in self.element_positions and
                current_parent == next_parent):
                
                self._draw_sequential_connection(current_id, next_id)
    
    def _draw_branch_connection(self, source_id: str, target_id: str, branch_type: str):
        """Рисование ветвления (if/else)"""
        start_x, start_y = self.element_positions[source_id]
        end_x, end_y = self.element_positions[target_id]
        
        width = self.layout_manager.element_width
        height = self.layout_manager.element_height
        
        # Для решений - стрелки выходят с боков
        if branch_type == 'yes':  # Ветка "Да" - справа
            start_connector = (start_x + width, start_y + height/2)
            end_connector = (end_x, end_y + height/2)
            
            # Рисуем ломаную линию
            mid_x = start_connector[0] + 50
            points = [
                start_connector,
                (mid_x, start_connector[1]),  # горизонтально вправо
                (mid_x, end_connector[1]),    # вертикально вниз/вверх
                end_connector                 # горизонтально влево
            ]
            
            line = self.dwg.polyline(points, fill='none', stroke='black', stroke_width=2)
            self.dwg.add(line)
            
            # Подпись "Да"
            self.dwg.add(self.dwg.text(
                "Да",
                insert=(start_connector[0] + 10, start_connector[1] - 5),
                font_size='10px',
                font_family='Arial'
            ))
            
            self._draw_arrowhead(end_connector[0], end_connector[1], 'left')
            
        elif branch_type == 'no':  # Ветка "Нет" - слева
            start_connector = (start_x, start_y + height/2)
            end_connector = (end_x + width, end_y + height/2)
            
            # Рисуем ломаную линию
            mid_x = start_connector[0] - 50
            points = [
                start_connector,
                (mid_x, start_connector[1]),  # горизонтально влево
                (mid_x, end_connector[1]),    # вертикально вниз/вверх
                end_connector                 # горизонтально вправо
            ]
            
            line = self.dwg.polyline(points, fill='none', stroke='black', stroke_width=2)
            self.dwg.add(line)
            
            # Подпись "Нет"
            self.dwg.add(self.dwg.text(
                "Нет",
                insert=(start_connector[0] - 25, start_connector[1] - 5),
                font_size='10px',
                font_family='Arial'
            ))
            
            self._draw_arrowhead(end_connector[0], end_connector[1], 'right')
    
    def _draw_sequential_connection(self, source_id: str, target_id: str):
        """Рисование последовательного соединения"""
        start_x, start_y = self.element_positions[source_id]
        end_x, end_y = self.element_positions[target_id]
        
        width = self.layout_manager.element_width
        height = self.layout_manager.element_height
        
        start_connector = (start_x + width/2, start_y + height)
        end_connector = (end_x + width/2, end_y)
        
        arrow = self.dwg.line(
            start=start_connector,
            end=end_connector,
            stroke='black',
            stroke_width=2
        )
        self.dwg.add(arrow)
        self._draw_arrowhead(end_connector[0], end_connector[1], 'down')
    
    def _draw_arrowhead(self, x: int, y: int, direction: str):
        """Рисование наконечника стрелки"""
        if direction == 'down':
            points = [(x, y), (x-5, y-10), (x+5, y-10)]
        elif direction == 'left':
            points = [(x, y), (x+10, y-5), (x+10, y+5)]
        elif direction == 'right':
            points = [(x, y), (x-10, y-5), (x-10, y+5)]
        else:  # down by default
            points = [(x, y), (x-5, y-10), (x+5, y-10)]
            
        arrow = self.dwg.polygon(points, fill='black')
        self.dwg.add(arrow)