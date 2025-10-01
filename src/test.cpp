
#include <iostream>

class MyClass {
public:
    int value;
    void print() {
        std::cout << "Value: " << value << std::endl;
    }
};

int main() {
    MyClass obj;
    obj.value = 42;
    obj.print();
    return 0;
}
