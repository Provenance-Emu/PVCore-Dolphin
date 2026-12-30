#include "../../PVDolphinCore/Core/CPUSelection.h"
#include <cassert>
#include <initializer_list>

int main()
{
    using namespace PVDolphin;
    enum class OldCPU { CachedInterpreter = 5 };
    enum class CurrentCPU { CachedInterpreter = 5, CachedInterpreterIR = 6 };
    static_assert(IRCore<OldCPU>::value == OldCPU::CachedInterpreter);
    static_assert(IRCore<CurrentCPU>::value == CurrentCPU::CachedInterpreterIR);

    const Query yes = [] { return true; };
    const Query no = [] { return false; };
    assert(!HostAuthorized(nullptr, false, nullptr));
    assert(!HostAuthorized(no, false, yes));
    assert(HostAuthorized(yes, false, nullptr));
    assert(!HostAuthorized(yes, true, nullptr));
    assert(!HostAuthorized(yes, true, no));
    assert(!HostAuthorized(no, true, yes));
    assert(HostAuthorized(yes, true, yes));

    for (bool supported : {false, true})
    {
        for (bool ready : {false, true})
        {
            assert(SelectEngine(0, supported, ready) == Engine::Interpreter);
            assert(SelectEngine(1, supported, ready) == Engine::Cached);
            assert(SelectEngine(2, supported, ready) == (supported && ready ? Engine::Native : Engine::Cached));
            assert(SelectEngine(3, supported, ready) == Engine::IR);
            assert(SelectEngine(-1, supported, ready) == Engine::Cached);
            assert(SelectEngine(6, supported, ready) == Engine::Cached);
        }
    }
}
