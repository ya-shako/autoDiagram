from typing import List, Dict, Tuple

class LayoutManager:  
    def __init__(self):
        self.positions = {}
        self.start_x = 100
        self.start_y = 100
        self.element_width = 200
        self.element_height = 60
        self.vertical_spacing = 100

    def calculate_layout(self, elements: List[Dict]) -> Dict[str, Tuple[int, int]]:
        """Простая вертикальная компоновка"""
        self.positions = {}
        
        x = self.start_x
        y = self.start_y
        
        for element in elements:
            element_id = element['id']
            self.positions[element_id] = (x, y)
            y += self.element_height + self.vertical_spacing
        
        return self.positions