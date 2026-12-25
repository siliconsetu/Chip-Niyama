// Verilator main for tb_cpu8x with coverage. Writes coverage.dat in the run folder
// (Verilator 5.020's --binary main does not write coverage; this one does on any version).
#include "verilated.h"
#include "verilated_cov.h"
#include "Vtb_cpu8x.h"
#include <memory>
int main(int argc, char** argv) {
    const std::unique_ptr<VerilatedContext> contextp{new VerilatedContext};
    contextp->commandArgs(argc, argv);
    const std::unique_ptr<Vtb_cpu8x> topp{new Vtb_cpu8x{contextp.get()}};
    while (!contextp->gotFinish()) {
        topp->eval();
        if (!topp->eventsPending()) break;
        contextp->time(topp->nextTimeSlot());
    }
    topp->final();
#if VM_COVERAGE
    contextp->coveragep()->write("coverage.dat");
#endif
    return 0;
}
