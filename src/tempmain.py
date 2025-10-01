def test_flowchart_parser():
    cpp_code = """
class Calculator {
public:
    int add(int a, int b) {
        int result = a + b;
        if (result > 100) {
            return result;
        } else {
            result += 10;
        }
        return result;
    }
};

int main() {
    Calculator calc;
    int x = calc.add(5, 10);
    return 0;
}
"""

    parser = FlowchartParser()
    functions = parser.parse_code(cpp_code)
    
    print("📊 ДЕРЕВЬЯ ФУНКЦИЙ:")
    for func_name, root_node in functions.items():
        print(f"\n🔹 {func_name}:")
        _print_flow_tree(root_node)

def _print_flow_tree(node: FlowNode, indent=0):
    """Рекурсивно выводит дерево блоков"""
    prefix = "  " * indent
    children_info = f" → {len(node.children)} children" if node.children else ""
    print(f"{prefix}{node.type:12} [h:{node.height}] {node.label}{children_info}")
    
    for child in node.children:
        _print_flow_tree(child, indent + 1)

if __name__ == "__main__":
    test_flowchart_parser()