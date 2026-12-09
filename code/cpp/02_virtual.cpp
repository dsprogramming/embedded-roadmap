// Інтерфейс датчика: аналог protocol у Swift
#include <cstdio>
#include <memory>
#include <vector>

class Sensor {
public:
    virtual ~Sensor() = default;              // обов'язково для базового класу
    virtual const char *name() const = 0;     // = 0: нащадок мусить реалізувати
    virtual float read() = 0;
};

class Thermometer : public Sensor {
public:
    const char *name() const override { return "temperature"; }
    float read() override { return 24.5f; }
};

class Battery : public Sensor {
public:
    const char *name() const override { return "battery"; }
    float read() override { return 3.7f; }
};

int main() {
    std::vector<std::unique_ptr<Sensor>> sensors;
    sensors.push_back(std::make_unique<Thermometer>());
    sensors.push_back(std::make_unique<Battery>());

    for (const auto &sensor : sensors) {
        std::printf("%s: %.1f\n", sensor->name(), sensor->read());
    }
    return 0;
}
