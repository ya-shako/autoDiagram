from clang.cindex import Index, CursorKind
from typing import List, Dict, Any, Optional
from dataclasses import dataclass

@dataclass
class FlowNode:
    type: str  # 'process', 'decision', 'loop', 'start', 'end', 'function_call'
    label: str
    children: List['FlowNode']
    height: int
    condition: Optional[str] = None

class FlowchartParser:
    def __init__(self):
        self.index = Index.create()
        self.current_height = 0
    
    def parse_code(self, code: str) -> Dict[str, FlowNode]:
        """Парсит код и возвращает словарь деревьев {function_signature: FlowNode}"""
        with open("temp_parse.cpp", "w") as f:
            f.write(code)
        
        tu = self.index.parse("temp_parse.cpp", args=['-std=c++17'])
        functions = {}
        
        for cursor in tu.cursor.get_children():
            if (cursor.location.file and 
                cursor.location.file.name == "temp_parse.cpp" and
                cursor.kind in [CursorKind.FUNCTION_DECL, CursorKind.CXX_METHOD]):
                
                func_name = self._get_function_signature(cursor)
                self.current_height = 0
                root_node = self._build_flow_tree(cursor)
                functions[func_name] = root_node
        
        return functions
    
    def _get_function_signature(self, cursor) -> str:
        """Генерирует полное имя функции/метода"""
        # Ищем класс для методов
        class_name = ""
        parent = cursor.semantic_parent
        if parent and parent.kind in [CursorKind.CLASS_DECL, CursorKind.STRUCT_DECL]:
            class_name = parent.spelling + "::"
        
        return_type = cursor.result_type.spelling if cursor.result_type else "void"
        name = cursor.spelling or "unknown"
        
        # Получаем параметры
        params = []
        for child in cursor.get_children():
            if child.kind == CursorKind.PARM_DECL:
                param_type = child.type.spelling
                param_name = child.spelling or ""
                params.append(f"{param_type} {param_name}")
        
        return f"{class_name}{name}({', '.join(params)})"
    
    def _build_flow_tree(self, cursor) -> FlowNode:
        """Строит дерево блоков для функции"""
        # Начальный узел функции
        func_node = FlowNode(
            type="start",
            label=f"Start: {cursor.spelling}",
            children=[],
            height=self.current_height
        )
        self.current_height += 1
        
        # Обрабатываем тело функции
        current_parent = func_node
        
        for child in cursor.get_children():
            if child.kind == CursorKind.COMPOUND_STMT:
                # Обрабатываем все statement'ы внутри тела функции
                for stmt in child.get_children():
                    node = self._process_statement(stmt, current_parent)
                    if node:
                        current_parent.children.append(node)
                        current_parent = self._get_last_node(node)
        
        # Добавляем конечный узел (если нет return)
        if not any(node.type == "end" for node in self._flatten_tree(func_node)):
            end_node = FlowNode(type="end", label="End", children=[], height=self.current_height)
            current_parent.children.append(end_node)
        
        return func_node
    
    def _process_statement(self, cursor, parent_node) -> Optional[FlowNode]:
        """Обрабатывает отдельный statement и возвращает узел"""
        if cursor.kind == CursorKind.DECL_STMT:
            return self._process_declaration(cursor)
        elif cursor.kind == CursorKind.IF_STMT:
            return self._process_if_statement(cursor)
        elif cursor.kind in [CursorKind.FOR_STMT, CursorKind.WHILE_STMT, CursorKind.DO_STMT]:
            return self._process_loop(cursor)
        elif cursor.kind == CursorKind.RETURN_STMT:
            return self._process_return(cursor)
        elif cursor.kind == CursorKind.CALL_EXPR:
            return self._process_function_call(cursor)
        elif cursor.kind == CursorKind.BINARY_OPERATOR:
            return self._process_expression(cursor)
        return None
    
    def _process_declaration(self, cursor) -> FlowNode:
        """Обрабатывает объявление переменной"""
        decl_text = self._get_cursor_text(cursor)
        return FlowNode(
            type="process",
            label=decl_text,
            children=[],
            height=self.current_height
        )
    
    def _process_if_statement(self, cursor) -> FlowNode:
        """Обрабатывает if statement"""
        condition = self._get_condition_text(cursor)
        
        # Узел условия
        if_node = FlowNode(
            type="decision",
            label=f"if ({condition})",
            children=[],
            height=self.current_height,
            condition=condition
        )
        self.current_height += 1
        
        # Обрабатываем then блок
        then_block = None
        else_block = None
        
        children = list(cursor.get_children())
        if children:
            # Первый ребенок - условие, второй - then блок
            if len(children) > 1:
                then_child = self._process_statement(children[1], if_node)
                if then_child:
                    if_node.children.append(then_child)
            
            # Обрабатываем else блок если есть
            if len(children) > 2:
                else_child = self._process_statement(children[2], if_node)
                if else_child:
                    if_node.children.append(else_child)
            else:
                # Добавляем пустой else блок для симметрии
                empty_else = FlowNode(
                    type="process", 
                    label="// empty else", 
                    children=[], 
                    height=self.current_height
                )
                if_node.children.append(empty_else)
        
        return if_node
    
    def _process_loop(self, cursor) -> FlowNode:
        """Обрабатывает циклы (for, while, do-while)"""
        loop_type = "loop"
        condition = self._get_condition_text(cursor)
        
        if cursor.kind == CursorKind.FOR_STMT:
            label = f"for ({condition})"
        elif cursor.kind == CursorKind.WHILE_STMT:
            label = f"while ({condition})"
        else:  # DO_STMT
            label = f"do-while ({condition})"
        
        loop_node = FlowNode(
            type=loop_type,
            label=label,
            children=[],
            height=self.current_height,
            condition=condition
        )
        self.current_height += 1
        
        # Обрабатываем тело цикла
        children = list(cursor.get_children())
        if len(children) > 1:  # Первый ребенок - условие/инициализация
            body = self._process_statement(children[1], loop_node)
            if body:
                loop_node.children.append(body)
        
        return loop_node
    
    def _process_return(self, cursor) -> FlowNode:
        """Обрабатывает return statement"""
        return_text = self._get_cursor_text(cursor)
        return FlowNode(
            type="end",
            label=return_text,
            children=[],
            height=self.current_height
        )
    
    def _process_function_call(self, cursor) -> FlowNode:
        """Обрабатывает вызов функции"""
        call_text = self._get_cursor_text(cursor)
        return FlowNode(
            type="function_call",
            label=call_text,
            children=[],
            height=self.current_height
        )
    
    def _process_expression(self, cursor) -> FlowNode:
        """Обрабатывает выражения"""
        expr_text = self._get_cursor_text(cursor)
        return FlowNode(
            type="process",
            label=expr_text,
            children=[],
            height=self.current_height
        )
    
    def _get_condition_text(self, cursor) -> str:
        """Извлекает текст условия"""
        try:
            return self._get_cursor_text(list(cursor.get_children())[0])
        except:
            return "condition"
    
    def _get_cursor_text(self, cursor) -> str:
        """Получает текст курсора из исходного кода"""
        try:
            start = cursor.extent.start
            end = cursor.extent.end
            with open("temp_parse.cpp", "r") as f:
                lines = f.readlines()
                if start.line <= len(lines) and end.line <= len(lines):
                    if start.line == end.line:
                        return lines[start.line-1][start.column-1:end.column-1].strip()
                    else:
                        # Для многострочных конструкций
                        result = []
                        for i in range(start.line-1, end.line):
                            if i == start.line-1:
                                result.append(lines[i][start.column-1:].strip())
                            elif i == end.line-1:
                                result.append(lines[i][:end.column-1].strip())
                            else:
                                result.append(lines[i].strip())
                        return ' '.join(result)
        except:
            pass
        return cursor.spelling or "unknown"
    
    def _get_last_node(self, node: FlowNode) -> FlowNode:
        """Находит последний узел в цепочке для соединения"""
        if not node.children:
            return node
        return self._get_last_node(node.children[-1])
    
    def _flatten_tree(self, node: FlowNode) -> List[FlowNode]:
        """Преобразует дерево в плоский список для поиска"""
        result = [node]
        for child in node.children:
            result.extend(self._flatten_tree(child))
        return result