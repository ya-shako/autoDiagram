import xml.etree.ElementTree as ET
from typing import List, Dict

class DrawIOExporter:
    def __init__(self):
        self.cell_id = 2  # Начинаем с 2, т.к. 0 и 1 уже заняты
        self.edge_id = 1000  # Отдельная нумерация для стрелок
    
    def export(self, elements: List[Dict], filename: str):
        """Экспорт в формат .drawio"""
        # Создаем корневой элемент
        root = ET.Element("mxfile")
        root.set("host", "autoDiagram")
        root.set("modified", "true")
        root.set("version", "16.5.6")
        
        diagram = ET.SubElement(root, "diagram")
        diagram.set("id", "autoDiagram")
        diagram.set("name", "Блок-схема")
        
        mxgraph = ET.SubElement(diagram, "mxGraphModel")
        mxgraph.set("dx", "1000")
        mxgraph.set("dy", "1000")
        mxgraph.set("grid", "1")
        mxgraph.set("gridSize", "10")
        
        root_elem = ET.SubElement(mxgraph, "root")
        
        # Background cell (required)
        bg_cell = ET.SubElement(root_elem, "mxCell")
        bg_cell.set("id", "0")
        
        # Layer cell (required)
        layer_cell = ET.SubElement(root_elem, "mxCell")
        layer_cell.set("id", "1")
        layer_cell.set("parent", "0")
        
        # Добавляем элементы как отдельные ячейки
        x, y = 100, 100
        width, height = 160, 60
        
        previous_cell_id = None
        
        for element in elements:
            current_cell_id = str(self.cell_id)
            
            # Создаем ячейку для элемента
            cell = ET.SubElement(root_elem, "mxCell")
            cell.set("id", current_cell_id)
            cell.set("value", element['label'])
            cell.set("style", self._get_style(element['type']))
            cell.set("vertex", "1")
            cell.set("parent", "1")
            
            # Geometry для ячейки
            geometry = ET.SubElement(cell, "mxGeometry")
            geometry.set("x", str(x))
            geometry.set("y", str(y))
            geometry.set("width", str(width))
            geometry.set("height", str(height))
            geometry.set("as", "geometry")
            
            # Соединяем с предыдущим элементом (кроме первого)
            if previous_cell_id is not None:
                current_edge_id = str(self.edge_id)
                
                edge = ET.SubElement(root_elem, "mxCell")
                edge.set("id", current_edge_id)
                edge.set("edge", "1")
                edge.set("parent", "1")
                edge.set("source", previous_cell_id)
                edge.set("target", current_cell_id)
                edge.set("style", "edgeStyle=orthogonalEdgeStyle;rounded=0;html=1;")
                
                edge_geometry = ET.SubElement(edge, "mxGeometry")
                edge_geometry.set("relative", "1")
                edge_geometry.set("as", "geometry")
                
                self.edge_id += 1
            
            previous_cell_id = current_cell_id
            self.cell_id += 1
            y += height + 50
        
        # Сохраняем файл
        tree = ET.ElementTree(root)
        tree.write(filename, encoding='utf-8', xml_declaration=True)
        
        print(f"Draw.io файл сохранен: {filename}")
    
    def _get_style(self, elem_type: str) -> str:
        """Возвращает стиль для типа элемента"""
        base_style = "whiteSpace=wrap;html=1;fillColor=#ffffff;strokeColor=#000000;strokeWidth=2;"
        
        styles = {
            'process': f"rounded=0;{base_style}",
            'decision': f"shape=rhombus;perimeter=rhombusPerimeter;{base_style}",
            'loop_while': f"shape=hexagon;perimeter=hexagonPerimeter;{base_style}",
            'loop_for': f"shape=hexagon;perimeter=hexagonPerimeter;{base_style}",
            'function': f"rounded=15;{base_style}"
        }
        return styles.get(elem_type, styles['process'])