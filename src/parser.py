import ast

class CodeParser:
    def __init__(self):
        self.elements = {}
        self.node_counter = 0
        self.loop_stack = []  # (loop_start_id, loop_exit_id)
    
    def parse(self, code):
        """Парсинг кода в древовидную структуру"""
        try:
            tree = ast.parse(code)
            self.elements = {}
            self.node_counter = 0
            self.loop_stack = []
            
            # Создаем корневую ноду (высота 0)
            root_id = self._create_node('terminal', 'Начало программы', height=0)
            
            # Обрабатываем все statements начиная с высоты 1
            last_id = self._process_statements(tree.body, root_id, current_height=1)
            
            # Создаем конечную ноду
            end_height = self._get_max_height() + 1
            end_id = self._create_node('terminal', 'Конец программы', height=end_height)
            
            # Связываем последнюю ноду с концом
            if last_id:
                self.elements[last_id]['children'].append(end_id)
            
            return list(self.elements.values())
            
        except SyntaxError as e:
            print(f"Ошибка синтаксиса: {e}")
            return []
    
    def _create_node(self, node_type, label, children=None, height=0):
        """Создает новую ноду с указанной высотой"""
        node_id = f"node_{self.node_counter}"
        self.node_counter += 1
        
        self.elements[node_id] = {
            'id': node_id,
            'type': node_type,
            'label': label,
            'children': children or [],
            'height': height
        }
        
        return node_id
    
    def _process_statements(self, statements, parent_id, current_height):
        """Обрабатывает последовательность statements"""
        current_node_id = parent_id
        
        for stmt in statements:
            current_node_id = self._process_statement(stmt, current_node_id, current_height)
            current_height += 1  # Каждый следующий statement на 1 уровень ниже
            
        return current_node_id
    
    def _process_statement(self, stmt, parent_id, current_height):
        """Обрабатывает один statement"""
        if isinstance(stmt, ast.If):
            return self._process_if(stmt, parent_id, current_height)
        elif isinstance(stmt, ast.While):
            return self._process_while(stmt, parent_id, current_height)
        elif isinstance(stmt, ast.For):
            return self._process_for(stmt, parent_id, current_height)
        else:
            return self._process_simple_statement(stmt, parent_id, current_height)
    
    def _process_if(self, if_stmt, parent_id, current_height):
        """Обрабатывает условие if (всегда 2 ребенка с ОДИНАКОВОЙ высотой)"""
        # Создаем ноду условия
        condition_label = f"Условие: {ast.unparse(if_stmt.test)}"
        condition_id = self._create_node('decision', condition_label, height=current_height)
        
        # Связываем с родителем
        self.elements[parent_id]['children'].append(condition_id)
        
        # Высота для детей условия (одинаковая для обеих веток!)
        child_height = current_height + 1
        
        # Обрабатываем ветку THEN (первый ребенок)
        then_last_id = None
        if if_stmt.body:
            then_last_id = self._process_statements(if_stmt.body, condition_id, child_height)
        else:
            # Пустая ветка THEN
            then_last_id = self._create_node('process', '...', height=child_height)
            self.elements[condition_id]['children'].append(then_last_id)
        
        # Обрабатываем ветку ELSE (второй ребенок) - ВСЕГДА создаем
        else_last_id = None
        if if_stmt.orelse:
            else_last_id = self._process_statements(if_stmt.orelse, condition_id, child_height)
        else:
            # Пустая ветка ELSE
            else_last_id = self._create_node('process', '...', height=child_height)
            self.elements[condition_id]['children'].append(else_last_id)
        
        # Находим максимальную высоту среди веток для точки объединения
        then_max_height = self._get_branch_max_height(then_last_id)
        else_max_height = self._get_branch_max_height(else_last_id)
        merge_height = max(then_max_height, else_max_height, child_height) + 1
        
        # Создаем точку объединения после условия
        merge_id = self._create_node('process', 'После условия', height=merge_height)
        
        # Связываем концы веток с объединением
        if then_last_id:
            self._link_branch_end(then_last_id, merge_id)
        if else_last_id:
            self._link_branch_end(else_last_id, merge_id)
        
        return merge_id
    
    def _process_while(self, while_stmt, parent_id, current_height):
        """Обрабатывает цикл while (2 ребенка)"""
        # Создаем ноду цикла
        loop_label = f"Цикл while: {ast.unparse(while_stmt.test)}"
        loop_id = self._create_node('loop', loop_label, height=current_height)
        
        # Связываем с родителем
        self.elements[parent_id]['children'].append(loop_id)
        
        # Создаем ноду выхода из цикла (второй ребенок)
        exit_height = current_height + 1
        exit_id = self._create_node('process', 'Выход из цикла', height=exit_height)
        
        # Сохраняем в стек циклов
        self.loop_stack.append((loop_id, exit_id))
        
        # Обрабатываем тело цикла (первый ребенок)
        body_first_id = None
        body_height = current_height + 1
        
        if while_stmt.body:
            body_first_id = self._process_statement(while_stmt.body[0], loop_id, body_height)
            # Обрабатываем оставшиеся statements в теле
            body_last_id = self._process_statements(while_stmt.body[1:], body_first_id, body_height + 1)
            
            # Замыкаем цикл: последний элемент → начало цикла
            last_in_body = body_last_id or body_first_id
            if last_in_body:
                self.elements[last_in_body]['children'].append(loop_id)
        else:
            # Пустое тело - создаем пустую ноду
            body_first_id = self._create_node('process', '...', height=body_height)
            self.elements[body_first_id]['children'].append(loop_id)  # Замыкаем цикл
        
        # Устанавливаем детей цикла: [первый_элемент_тела, выход]
        self.elements[loop_id]['children'] = [body_first_id, exit_id]
        
        # Убираем из стека
        self.loop_stack.pop()
        
        return exit_id
    
    def _process_for(self, for_stmt, parent_id, current_height):
        """Обрабатывает цикл for (2 ребенка)"""
        target = ast.unparse(for_stmt.target)
        iterable = ast.unparse(for_stmt.iter)
        loop_label = f"Цикл for: {target} in {iterable}"
        loop_id = self._create_node('loop', loop_label, height=current_height)
        
        self.elements[parent_id]['children'].append(loop_id)
        
        # Создаем ноду выхода из цикла (второй ребенок)
        exit_height = current_height + 1
        exit_id = self._create_node('process', 'Выход из цикла', height=exit_height)
        
        self.loop_stack.append((loop_id, exit_id))
        
        # Обрабатываем тело цикла (первый ребенок)
        body_first_id = None
        body_height = current_height + 1
        
        if for_stmt.body:
            body_first_id = self._process_statement(for_stmt.body[0], loop_id, body_height)
            # Обрабатываем оставшиеся statements в теле
            body_last_id = self._process_statements(for_stmt.body[1:], body_first_id, body_height + 1)
            
            # Замыкаем цикл
            last_in_body = body_last_id or body_first_id
            if last_in_body:
                self.elements[last_in_body]['children'].append(loop_id)
        else:
            # Пустое тело
            body_first_id = self._create_node('process', '...', height=body_height)
            self.elements[body_first_id]['children'].append(loop_id)
        
        # Устанавливаем детей цикла
        self.elements[loop_id]['children'] = [body_first_id, exit_id]
        
        self.loop_stack.pop()
        
        return exit_id
    
    def _process_simple_statement(self, stmt, parent_id, current_height):
        """Обрабатывает простой statement"""
        if isinstance(stmt, ast.Assign):
            label = f"{ast.unparse(stmt.targets[0])} = {ast.unparse(stmt.value)}"
            node_type = 'process'
        elif isinstance(stmt, ast.Expr) and isinstance(stmt.value, ast.Call):
            label = f"Вызов: {ast.unparse(stmt.value)}"
            node_type = 'process'
        elif isinstance(stmt, ast.AugAssign):
            target = ast.unparse(stmt.target)
            op = self._get_operator(stmt.op)
            value = ast.unparse(stmt.value)
            label = f"{target} {op}= {value}"
            node_type = 'process'
        elif isinstance(stmt, ast.Continue):
            # Continue → начало ближайшего цикла
            if self.loop_stack:
                loop_start_id, _ = self.loop_stack[-1]
                return loop_start_id
            else:
                label = "continue"
                node_type = 'process'
        elif isinstance(stmt, ast.Break):
            # Break → выход из ближайшего цикла
            if self.loop_stack:
                _, exit_id = self.loop_stack[-1]
                return exit_id
            else:
                label = "break"
                node_type = 'process'
        else:
            label = ast.unparse(stmt)
            node_type = 'process'
        
        # Создаем ноду
        node_id = self._create_node(node_type, label, height=current_height)
        
        # Связываем с родителем (если это не циклическая ссылка)
        if parent_id != node_id:
            self.elements[parent_id]['children'].append(node_id)
        
        return node_id
    
    def _get_branch_max_height(self, start_id):
        """Находит максимальную высоту в ветке"""
        if not start_id:
            return 0
        
        max_height = self.elements[start_id]['height']
        visited = set()
        stack = [start_id]
        
        while stack:
            node_id = stack.pop()
            if node_id in visited:
                continue
            visited.add(node_id)
            
            node = self.elements[node_id]
            max_height = max(max_height, node['height'])
            
            # Добавляем детей в стек
            for child_id in node['children']:
                if child_id not in visited:
                    stack.append(child_id)
        
        return max_height
    
    def _link_branch_end(self, start_id, target_id):
        """Связывает конец ветки с целевой нодой"""
        current_id = start_id
        
        while current_id:
            node = self.elements[current_id]
            
            # Если у ноды нет детей, добавляем связь
            if not node['children']:
                node['children'].append(target_id)
                break
            
            # Идем по первому ребенку (основной поток)
            next_id = node['children'][0] if node['children'] else None
            
            # Для условий и циклов обрабатываем всех детей
            if node['type'] in ['decision', 'loop']:
                for child_id in node['children']:
                    self._link_branch_end(child_id, target_id)
                break
            else:
                current_id = next_id
    
    def _get_max_height(self):
        """Находит максимальную высоту среди всех нод"""
        if not self.elements:
            return 0
        return max(node['height'] for node in self.elements.values())
    
    def _get_operator(self, op_node):
        """Возвращает текстовое представление оператора"""
        operators = {
            ast.Add: '+', ast.Sub: '-', ast.Mult: '*', 
            ast.Div: '/', ast.Mod: '%', ast.Pow: '**'
        }
        return operators.get(type(op_node), '?')