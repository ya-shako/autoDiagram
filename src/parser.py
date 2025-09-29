import ast
import svgwrite

class CodeParser:
    def __init__(self):
        self.elements = []
        self.node_counter = 0
        self.connections = []  # Храним связи между элементами
    
    def parse(self, code):
        """Основной метод парсинга кода"""
        try:
            tree = ast.parse(code)
            self.elements = []
            self.connections = []
            self.node_counter = 0
            self._walk_tree(tree)
            return self.elements
        except SyntaxError as e:
            print(f"Ошибка синтаксиса: {e}")
            return []
    
    def _walk_tree(self, node, parent_id=None):
        """Рекурсивный обход AST дерева"""
        current_id = self._get_next_id()
        
        if isinstance(node, ast.Module):
            # Корневой узел - обрабатываем детей
            for child in node.body:
                self._walk_tree(child, parent_id)
            return None
            
        elif isinstance(node, ast.FunctionDef):
            # Функция
            self.elements.append({
                'id': current_id,
                'type': 'function',
                'label': f'Функция: {node.name}',
                'parent_id': parent_id,
                'node': node
            })
            for child in node.body:
                self._walk_tree(child, current_id)
            return current_id
                
        elif isinstance(node, ast.If):
            # Условие if
            condition = ast.unparse(node.test)
            self.elements.append({
                'id': current_id,
                'type': 'decision',
                'label': f'Условие: {condition}',
                'parent_id': parent_id,
                'node': node
            })
            
            # Обрабатываем ветку THEN (Да)
            if node.body:
                first_then_element = None
                for child in node.body:
                    child_id = self._walk_tree(child, current_id)
                    if child_id and first_then_element is None:
                        first_then_element = child_id
                
                if first_then_element:
                    self.connections.append((current_id, first_then_element, 'yes'))
                else:
                    # Создаем пустой элемент для ветки then
                    empty_then_id = self._get_next_id()
                    self.elements.append({
                        'id': empty_then_id,
                        'type': 'process',
                        'label': '...',
                        'parent_id': current_id,
                        'node': node
                    })
                    self.connections.append((current_id, empty_then_id, 'yes'))
            
            # Обрабатываем ветку ELSE (Нет)
            if node.orelse:
                first_else_element = None
                for child in node.orelse:
                    child_id = self._walk_tree(child, current_id)
                    if child_id and first_else_element is None:
                        first_else_element = child_id
                
                if first_else_element:
                    self.connections.append((current_id, first_else_element, 'no'))
            else:
                # Создаем пустой элемент для ветки else
                empty_else_id = self._get_next_id()
                self.elements.append({
                    'id': empty_else_id,
                    'type': 'process',
                    'label': '...',
                    'parent_id': current_id,
                    'node': node
                })
                self.connections.append((current_id, empty_else_id, 'no'))
            
            return current_id
                
        elif isinstance(node, ast.While):
            # Цикл while
            condition = ast.unparse(node.test)
            self.elements.append({
                'id': current_id,
                'type': 'loop_while',
                'label': f'Цикл while: {condition}',
                'parent_id': parent_id,
                'node': node
            })
            
            for child in node.body:
                self._walk_tree(child, current_id)
            
            return current_id
                
        elif isinstance(node, ast.For):
            # Цикл for
            target = ast.unparse(node.target)
            iterable = ast.unparse(node.iter)
            self.elements.append({
                'id': current_id,
                'type': 'loop_for',
                'label': f'Цикл for: {target} in {iterable}',
                'parent_id': parent_id,
                'node': node
            })
            
            for child in node.body:
                self._walk_tree(child, current_id)
            
            return current_id
                
        elif isinstance(node, ast.Assign):
            # Присваивание
            target = ast.unparse(node.targets[0])
            value = ast.unparse(node.value)
            self.elements.append({
                'id': current_id,
                'type': 'process',
                'label': f'{target} = {value}',
                'parent_id': parent_id,
                'node': node
            })
            return current_id
            
        elif isinstance(node, ast.AugAssign):
            # Составное присваивание (+=, -= и т.д.)
            target = ast.unparse(node.target)
            op = self._get_operator(node.op)
            value = ast.unparse(node.value)
            self.elements.append({
                'id': current_id,
                'type': 'process',
                'label': f'{target} {op}= {value}',
                'parent_id': parent_id,
                'node': node
            })
            return current_id
            
        elif isinstance(node, ast.Expr) and isinstance(node.value, ast.Call):
            # Вызов функции
            call = ast.unparse(node.value)
            self.elements.append({
                'id': current_id,
                'type': 'process',
                'label': f'Вызов: {call}',
                'parent_id': parent_id,
                'node': node
            })
            return current_id
            
        elif isinstance(node, ast.Return):
            # Возврат значения
            value = ast.unparse(node.value) if node.value else ""
            self.elements.append({
                'id': current_id,
                'type': 'process',
                'label': f'return {value}',
                'parent_id': parent_id,
                'node': node
            })
            return current_id
            
        elif isinstance(node, ast.Continue):
            # Continue
            self.elements.append({
                'id': current_id,
                'type': 'process',
                'label': 'continue',
                'parent_id': parent_id,
                'node': node
            })
            return current_id
            
        elif isinstance(node, ast.Break):
            # Break
            self.elements.append({
                'id': current_id,
                'type': 'process',
                'label': 'break',
                'parent_id': parent_id,
                'node': node
            })
            return current_id
            
        elif isinstance(node, ast.Pass):
            # Pass
            self.elements.append({
                'id': current_id,
                'type': 'process',
                'label': 'pass',
                'parent_id': parent_id,
                'node': node
            })
            return current_id
        
        else:
            # Для неподдерживаемых узлов возвращаем None
            return None
    
    def _get_operator(self, op_node):
        """Получение текстового представления оператора"""
        operators = {
            ast.Add: '+',
            ast.Sub: '-', 
            ast.Mult: '*',
            ast.Div: '/',
            ast.Mod: '%',
            ast.Pow: '**'
        }
        return operators.get(type(op_node), '?')
    
    def get_connections(self):
        """Возвращает связи между элементами"""
        return self.connections
    
    def _get_next_id(self):
        """Генератор уникальных ID"""
        self.node_counter += 1
        return f"node_{self.node_counter}"
    
    def clear(self):
        """Очистка данных парсера"""
        self.elements = []
        self.connections = []
        self.node_counter = 0


def test_parser():
    """Тестирование парсера"""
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
    connections = parser.get_connections()
    
    print("Найденные элементы:")
    for elem in elements:
        print(f" - [{elem['type']}] {elem['label']}")
    
    print("\nСвязи:")
    for conn in connections:
        print(f" - {conn[0]} -> {conn[1]} ({conn[2]})")
    
    return elements, connections


if __name__ == "__main__":
    test_parser()