// C++ для мікроконтролера: без купи, розмір відомий на етапі компіляції
#include <array>
#include <cstddef>
#include <cstdint>
#include <cstdio>

template <typename T, std::size_t Capacity>
class RingBuffer {
public:
    bool push(const T &value) {
        if (count_ == Capacity) return false;
        items_[(start_ + count_) % Capacity] = value;
        count_++;
        return true;
    }

    bool pop(T &value) {
        if (count_ == 0) return false;
        value = items_[start_];
        start_ = (start_ + 1) % Capacity;
        count_--;
        return true;
    }

    std::size_t size() const { return count_; }

private:
    std::array<T, Capacity> items_{};
    std::size_t start_ = 0;
    std::size_t count_ = 0;
};

constexpr uint32_t ticks_for_ms(uint32_t clock_hz, uint32_t ms) {
    return clock_hz / 1000 * ms;
}
static_assert(ticks_for_ms(72'000'000, 1) == 72'000, "checked by the compiler");

enum class Mode : uint8_t { Sleep = 0, Measure = 1 };

int main() {
    RingBuffer<int, 3> buffer;
    for (int i = 1; i <= 4; i++) std::printf("push %d: %s\n", i, buffer.push(i) ? "ok" : "full");

    int value;
    while (buffer.pop(value)) std::printf("pop %d\n", value);

    std::printf("mode = %d\n", static_cast<int>(Mode::Measure));
    return 0;
}
