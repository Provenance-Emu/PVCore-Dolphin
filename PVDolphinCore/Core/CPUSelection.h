// CPU option numbers belong to the wrapper. Dolphin's CPUCore uses different values.
#pragma once

#include <type_traits>

namespace PVDolphin
{
using Query = bool (*)(void);

inline bool HostAuthorized(Query acquired, bool needsNativeEntitlement, Query entitled)
{
    return acquired && acquired() && (!needsNativeEntitlement || (entitled && entitled()));
}

// An older source checkout may predate the IR enum. Do not pass an unknown
// raw value, which some cores normalize to the native JIT.
template <typename CPU, typename = void>
struct IRCore
{
    static constexpr CPU value = CPU::CachedInterpreter;
};

template <typename CPU>
struct IRCore<CPU, std::void_t<decltype(CPU::CachedInterpreterIR)>>
{
    static constexpr CPU value = CPU::CachedInterpreterIR;
};

enum class Engine { Interpreter, Cached, Native, IR };

constexpr Engine SelectEngine(int option, bool nativeAvailable, bool authorized)
{
    switch (option)
    {
    case 0:
        return Engine::Interpreter;
    case 1:
        return Engine::Cached;
    case 2:
        return nativeAvailable && authorized ? Engine::Native : Engine::Cached;
    case 3:
        return Engine::IR;
    default:
        return Engine::Cached;
    }
}
}  // namespace PVDolphin
