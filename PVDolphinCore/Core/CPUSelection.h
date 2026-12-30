// CPU option numbers belong to the wrapper. Dolphin's CPUCore uses different values.
#pragma once

namespace PVDolphin
{
using Query = bool (*)(void);

inline bool HostAuthorized(Query acquired, bool needsNativeEntitlement, Query entitled)
{
    return acquired && acquired() && (!needsNativeEntitlement || (entitled && entitled()));
}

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
