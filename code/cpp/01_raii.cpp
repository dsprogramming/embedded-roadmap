// RAII: ресурс живе рівно стільки, скільки об'єкт
#include <cstdio>
#include <memory>
#include <stdexcept>

class Port {
public:
    explicit Port(int number) : number_(number) { std::printf("open %d\n", number_); }
    ~Port() { std::printf("close %d\n", number_); }

    Port(const Port &) = delete;              // копіювати порт не можна
    Port &operator=(const Port &) = delete;

    void send(const char *text) const { std::printf("port %d: %s\n", number_, text); }

private:
    int number_;
};

void early_return(bool fail) {
    Port port(1);
    if (fail) return;                         // деструктор усе одно спрацює
    port.send("not printed when fail");
}

int main() {
    early_return(true);

    {
        auto owner = std::make_unique<Port>(2);
        owner->send("hello");
        auto new_owner = std::move(owner);    // власник змінився
        std::printf("old owner is %s\n", owner ? "valid" : "empty");
    }                                         // тут порт 2 закрито

    auto a = std::make_shared<Port>(3);
    {
        auto b = a;
        std::printf("owners: %ld\n", a.use_count());
    }
    std::printf("owners: %ld\n", a.use_count());

    std::weak_ptr<Port> weak = a;
    a.reset();                                // останній власник зник
    std::printf("weak is %s\n", weak.lock() ? "alive" : "expired");
    return 0;
}
