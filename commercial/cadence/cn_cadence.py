"""Cadence versions of the ./cn labs (Phase B) for Xcelium, Genus,
Conformal LEC, Innovus, Tempus and Pegasus on SKY130. What has run on a real installation: commercial/README.md.

Switch with:  ./cn flow cadence      (back with: ./cn flow open)
Results go to results/<id>/<lab>c_m<n>.json in the same format as the open-source flow, so the
results deck shows each Cadence lab next to its open-source twin.

Environment (set once per server in commercial/cadence/cadence_env.sh, sourced from ~/.bashrc):
  CN_SKY130_REF     .../sky130A/libs.ref/sky130_fd_sc_hd
  CN_QRC_TECH       qrcTechFile from the SKY130 Cadence kit (optional: Innovus RC otherwise)
  CN_STREAMOUT_MAP  GDS layer map for streamOut (needed for Pegasus DRC/LVS)
  CN_PEGASUS_DRC    command template for DRC, with {gds} {top} {out}
  CN_PEGASUS_LVS    command template for LVS, with {gds} {top} {netlist} {out}
"""
import glob, os, re, shutil, sys

CDS = os.path.dirname(os.path.abspath(__file__))
TOOLS = {"xrun": "xrun -version", "imc": "imc -version", "genus": "genus -version",
         "lec": "lec -version", "innovus": "innovus -version", "tempus": "tempus -version",
         "pegasus": "pegasus -version", "simvision": "which simvision"}


def _env(cn, name, need=True):
    v = os.environ.get(name, "")
    if need and not v:
        sys.exit(f"{name} is not set. Source commercial/cadence/cadence_env.sh (see commercial/README.md).")
    return v


def _ref(cn):
    ref = os.environ.get("CN_SKY130_REF")
    if not ref:
        lib = cn.find_lib()
        if lib:
            ref = os.path.dirname(os.path.dirname(lib))
    if not ref or not os.path.isdir(ref):
        sys.exit("SKY130 sky130_fd_sc_hd not found: set CN_SKY130_REF (commercial/README.md).")
    return ref


def _work(cn, name):
    d = os.path.join(cn.ROOT, ".cn", "cds", cn.my_id(), name)   # per user, so a shared server is safe
    os.makedirs(d, exist_ok=True)
    return d


def _count(pat, text):
    return len(re.findall(pat, text, re.M))


# ------------------------------------------------------------------ front end
def xrun(cn, m, files, top="tb_cpu8x", extra="", tag="sim"):
    w = _work(cn, f"{tag}_m{m}")
    cmd = (f"xrun -64bit -sv -timescale 1ns/1ps -define MUL_IMPL={m} -top {top} -xmlibdirname {w}/xcelium.d "
           f"-l {w}/xrun.log {extra} {files}")
    return cn.sh(cmd, cwd=cn.DES)


def lab01(cn, args):
    cn.say("Lab 1 (Cadence): tool versions, then the CPU8 regression in Xcelium (MUL_IMPL=0)")
    vals = {k: cn.tool_version(c) if not c.startswith("which") else ("present" if shutil.which(k) else "missing")
            for k, c in TOOLS.items()}
    for k in vals:   # on PATH but no version line we can read: still usable
        if vals[k] == "missing" and shutil.which(k):
            vals[k] = "present"
    vals["sky130"] = "found" if os.environ.get("CN_SKY130_REF") or cn.find_lib() else "missing"
    for k, v in vals.items():
        print(f"   {k:<10} {v}")
    rc, out = xrun(cn, 0, cn.SIM_FILES)
    r = cn.results_line(out)
    vals.update({"tests": r.get("tests", "?"), "fails_xcelium": r.get("fails", "?"),
                 "cycles_fib14": r.get("cycles_fib14", "?")})
    cn.record("lab01c", vals)


def lab04(cn, args):
    m = cn.choice(args)
    cn.say(f"Lab 4 (Cadence): HAL lint, then Xcelium simulation, MUL_IMPL={m}")
    w = _work(cn, f"hal_m{m}")
    # Lint the synthesisable core only: the RAM model alone gave 257 *E,CBPAHI and 257 *W,FFWNSR at the lab (30 Dec)
    rc, out = cn.sh(f"xrun -hal -sv -define MUL_IMPL={m} -top cpu8x_core -xmlibdirname {w}/xcelium.d -l {w}/hal.log "
                    "rtl/cpu8x_core.v", cwd=cn.DES)
    log = open(f"{w}/hal.log").read() if os.path.exists(f"{w}/hal.log") else out
    rc, out = xrun(cn, m, cn.SIM_FILES)
    r = cn.results_line(out)
    cn.record("lab04c", {"lint_warnings": _count(r"\*W,", log), "lint_errors": _count(r"\*[EF],", log),
                         "tests": r.get("tests", "?"), "fails": r.get("fails", "?"),
                         "cycles_mul_15x17": r.get("cycles_mul_15x17", "?"), "cycles_fib14": r.get("cycles_fib14", "?")},
              mul_impl=m, note=f"HAL log: {os.path.relpath(w, cn.ROOT)}/hal.log")


def lab05(cn, args):
    m = cn.choice(args)
    cn.say(f"Lab 5 (Cadence): Xcelium regression with coverage, MUL_IMPL={m}; report in IMC")
    w = _work(cn, f"cov_m{m}")
    for d in ("cov_work", "xcelium.d"):   # a reused snapshot writes no new coverage model: IMC then finds no data (lab, 30 Dec)
        shutil.rmtree(f"{w}/{d}", ignore_errors=True)
    rc, out = xrun(cn, m, cn.SIM_FILES, extra=f"-coverage all -covdut cpu8x_core -covworkdir {w}/cov_work "
                                               f"-covscope cn -covtest m{m} -covoverwrite", tag="cov")
    r = cn.results_line(out)
    tcl = open(os.path.join(CDS, "imc_report.tcl")).read().replace("@RUN@", f"{w}/cov_work/cn/m{m}") \
        .replace("@OUT@", f"{w}/imc_summary.rpt")
    open(f"{w}/imc_report.tcl", "w").write(tcl)
    # Use the IMC that ships with this xrun: an IMC from another release can't read the model (DBERR, lab 30 Dec)
    x = shutil.which("xrun") or "xrun"
    near = [os.path.join(os.path.dirname(p), "imc") for p in (x, os.path.realpath(x))]
    imc = next((p for p in near if os.path.exists(p)), "imc")
    cn.sh(f"{imc} -version; {imc} -exec {w}/imc_report.tcl", cwd=w)   # -exec already runs in batch; -batch with it is refused (lab, 30 Dec)
    rpt = open(f"{w}/imc_summary.rpt").read() if os.path.exists(f"{w}/imc_summary.rpt") else ""
    pct = re.findall(r"cpu8x_core\S*\s+([\d.]+)%", rpt)
    if not pct:
        print("   No IMC summary. If IMC printed DBERR/INVDT, it is older than xrun and can't read the model")
        print("   (lab, 30 Dec: imc 15.20 with xrun 20.09). Ask the admin for the IMC of the same release as Xcelium.")
    print(f"   IMC summary: {os.path.relpath(w, cn.ROOT)}/imc_summary.rpt   GUI: imc -load {w}/cov_work/cn/m{m}")
    cn.record("lab05c", {"tests": r.get("tests", "?"), "fails": r.get("fails", "?"), "mul_tests": r.get("mul_tests", "?"),
                         "func_bins_hit": r.get("func_bins_hit", "?"),
                         "block_coverage_pct": pct[0] if pct else "no IMC report"}, mul_impl=m)


def _sva(cn, m, core, tag):
    sva = os.path.join(cn.DES, "sva", "cpu8x_sva.sv")
    files = f"tb/tb_cpu8x.v rtl/cpu8x_top.v rtl/ram256.v {core} {sva}"
    rc, out = xrun(cn, m, files, extra="-assert", tag=tag)
    fired = sorted(set(n.split(".")[-1] for n in re.findall(r"Assertion\s+(\S+)\s+has failed", out)))
    return ("ALL TESTS PASSED" in out and not fired), fired


def lab06(cn, args):
    m = cn.choice(args)
    cn.say(f"Lab 6 (Cadence): SVA assertions in Xcelium. Your design (MUL_IMPL={m}), then the suspect")
    sva = os.path.join(cn.DES, "sva", "cpu8x_sva.sv")
    n = len(re.findall(r"^\s*\w+\s*:\s*assert property", open(sva).read(), re.M))
    ok, fired = _sva(cn, m, "rtl/cpu8x_core.v", "sva")
    suspect = os.path.join(cn.ROOT, "labs", "lab06_sva", "suspect", "cpu8x_core_suspect.v")
    sok, sfired = _sva(cn, 1, suspect, "sva_suspect")
    cn.record("lab06c", {"assertions_in_file": n, "own_design_clean": "yes" if ok else f"no ({','.join(fired) or 'tests failed'})",
                         "suspect_caught": "yes: " + ",".join(sfired) if sfired else "no"}, mul_impl=m)


# ------------------------------------------------------------------ Lab 3 with Genus
def area_delay(cn, verilog, lib):
    """Genus version of cn.synth_area_delay: (area_um2, logic_delay_ns, flops, cells)."""
    w = _work(cn, "lab03")
    tag = os.path.join(w, os.path.splitext(os.path.basename(verilog))[0])
    env = dict(os.environ, CN_LIB=lib, CN_VERILOG=verilog, CN_OUT=tag)
    _sh_env(cn, f"genus -batch -files {CDS}/genus_ppa.tcl -log {tag}_genus", env, w)
    rd = lambda ext: open(f"{tag}.{ext}.rpt").read() if os.path.exists(f"{tag}.{ext}.rpt") else ""
    row = re.search(r"^\s*cpu8x_core\s+(\d+)\s+([\d.]+)", rd("area"), re.M)
    seq = re.search(r"^\s*sequential\s+(\d+)", rd("gates"), re.M)
    dp = re.findall(r"Data Path:-\s*([\d.]+)", rd("timing"))
    if not row or not dp:
        sys.exit(f"Genus did not report area or delay: see {tag}_genus.log*")
    return float(row.group(2)), float(dp[-1]) / 1000.0, int(seq.group(1)) if seq else 0, int(row.group(1))


# ------------------------------------------------------------------ back end
def _prep(cn, m, period):
    run = _work(cn, f"pd_m{m}_p{str(period).replace('.', 'p')}")
    sdc = open(os.path.join(cn.ROOT, "pd", "constraints", "cpu8x_core.sdc")).read()
    sdc = sdc.replace("$::env(CLOCK_PERIOD)", str(period))
    open(os.path.join(run, "cpu8x_core.sdc"), "w").write(sdc)
    env = dict(os.environ, CN_RUN=run, CN_MUL_IMPL=str(m), CN_RTL=cn.rtl_core(), CN_SKY130_REF=_ref(cn), CN_CDS=CDS)
    return run, env


def _sh_env(cn, cmd, env, cwd):
    old = dict(os.environ); os.environ.update(env)
    try:
        return cn.sh(cmd, cwd=cwd)
    finally:
        os.environ.clear(); os.environ.update(old)


def _kv(path):
    d = {}
    if os.path.exists(path):
        for line in open(path):
            if "=" in line:
                k, v = line.strip().split("=", 1)
                try:
                    d[k] = round(float(v), 4)
                except ValueError:
                    d[k] = v
    return d


def _synth(cn, m, period):
    run, env = _prep(cn, m, period)
    rc, out = _sh_env(cn, f"genus -batch -files {CDS}/genus_synth.tcl -log {run}/genus", env, run)
    vals = {"clock_ns": period, "synth_ok": "yes" if os.path.exists(f"{run}/synth/cpu8x_core.vg") else f"no (rc {rc})"}
    area = open(f"{run}/synth/area.rpt").read() if os.path.exists(f"{run}/synth/area.rpt") else ""
    row = re.search(r"^\s*cpu8x_core\s+(\d+)\s+([\d.]+)", area, re.M)
    if row:
        vals["cells"], vals["cell_area_um2"] = int(row.group(1)), float(row.group(2))
    tim = open(f"{run}/synth/timing.rpt").read() if os.path.exists(f"{run}/synth/timing.rpt") else ""
    s = re.findall(r"(?:Timing slack|Slack)\s*:?=?\s*(-?[\d.]+)\s*(ps|ns)?", tim)
    if s:
        v, u = s[-1]; vals["setup_wns_ns"] = round(float(v) / (1000 if u != "ns" else 1), 4)
    return run, env, vals


def lab07(cn, args, period):
    m = cn.choice(args)
    cn.say(f"lab07 (Cadence): Genus synthesis, Conformal LEC. MUL_IMPL={m}, clock {period} ns")
    run, env, vals = _synth(cn, m, period)
    os.makedirs(f"{run}/lec", exist_ok=True)
    do = open(os.path.join(CDS, "lec.do")).read().replace("@RUN@", run).replace("@M@", str(m)) \
        .replace("@RTL@", cn.rtl_core()).replace("@LIB@", f"{env['CN_SKY130_REF']}/lib/sky130_fd_sc_hd__tt_025C_1v80.lib")
    open(f"{run}/lec/lec.do", "w").write(do)
    cn.sh(f"lec -xl -nogui -dofile {run}/lec/lec.do", cwd=run)
    summ = open(f"{run}/lec/compare_summary.rpt").read() if os.path.exists(f"{run}/lec/compare_summary.rpt") else ""
    eq = re.search(r"^\s*Equivalent\s.*?(\d+)\s*$", summ, re.M)
    ne = re.search(r"^\s*Non-equivalent\s.*?(\d+)\s*$", summ, re.M)
    vals["lec_equivalent_points"] = int(eq.group(1)) if eq else "?"
    # Conformal leaves the Non-equivalent row out when there are none
    vals["lec_nonequivalent"] = int(ne.group(1)) if ne else (0 if eq else "?")
    print(f"   Reports: {os.path.relpath(run, cn.ROOT)}/synth and /lec")
    cn.record("lab07c", vals, mul_impl=m)


def _pnr(cn, lab, args, period, stage):
    m = cn.choice(args)
    util = "0.5"
    for a in args:
        if a.startswith("--util="):
            util = a.split("=", 1)[1]
    cn.say(f"{lab} (Cadence): Genus, then Innovus to {stage.upper()}. MUL_IMPL={m}, clock {period} ns")
    run, env, syn = _synth(cn, m, period)
    env.update(CN_STAGE=stage, CN_UTIL=util)
    rc, out = _sh_env(cn, f"innovus -no_gui -batch -files {CDS}/innovus_pnr.tcl -log {run}/innovus_{stage}", env, run)
    out_dir = f"{run}/pnr_{stage}"
    vals = {"clock_ns": period, "flow_ok": "yes" if os.path.exists(f"{out_dir}/metrics.txt") else f"no (rc {rc})"}
    vals.update(_kv(f"{out_dir}/metrics.txt"))
    skew = open(f"{out_dir}/skew.rpt").read() if os.path.exists(f"{out_dir}/skew.rpt") else ""
    # Skew Group Summary rows: "<corner>:<check>.<late|early>  <group>  <ID target>  <min ID>  <max ID> ...";
    # skew = max ID - min ID, worst over the rows (the old regex read "01" from the report's file path)
    sk = [float(b) - float(a) for a, b in
          re.findall(r"^\S+:\S+\.(?:late|early)\s+\S+\s+\S+\s+(-?[\d.]+)\s+(-?[\d.]+)", skew, re.M)]
    if sk:
        vals["clock_skew_ns"] = round(max(sk), 4)
    return m, run, env, out_dir, vals


def lab08(cn, args, period):
    m, run, env, out_dir, vals = _pnr(cn, "lab08", args, period, "cts")
    print(f"   Reports: {os.path.relpath(out_dir, cn.ROOT)}   GUI: innovus, then restoreDesign {out_dir}/cpu8x_core_cts.enc.dat cpu8x_core")
    cn.record("lab08c", vals, mul_impl=m)


def lab09(cn, args, period, lab="lab09c"):
    m, run, env, out_dir, vals = _pnr(cn, "lab09", args, period, "route")
    drc = open(f"{out_dir}/verify_drc.rpt").read() if os.path.exists(f"{out_dir}/verify_drc.rpt") else ""
    t = re.search(r"Total Violations\s*:\s*(\d+)", drc)
    vals["route_drc"] = int(t.group(1)) if t else (0 if "No DRC violations" in drc else "?")
    if os.path.exists(f"{out_dir}/cpu8x_core.spef"):
        if os.path.exists(f"{out_dir}/tempus.txt"):
            os.remove(f"{out_dir}/tempus.txt")
        _sh_env(cn, f"tempus -batch -files {CDS}/tempus_sta.tcl -log {run}/tempus", env, run)
        t = _kv(f"{out_dir}/tempus.txt")
        vals.update(t)
        vals["tempus_ok"] = "yes" if t.get("signoff_setup_wns_ns", "") != "" else f"no: see {os.path.relpath(run, cn.ROOT)}/tempus.log"
    gds = f"{out_dir}/cpu8x_core.gds"
    for key, var in (("pegasus_drc", "CN_PEGASUS_DRC"), ("lvs_errors", "CN_PEGASUS_LVS")):
        tmpl = os.environ.get(var)
        if not tmpl or not os.path.exists(gds):
            vals[key] = "not run"; continue
        rdir = f"{out_dir}/{key}"; os.makedirs(rdir, exist_ok=True)
        rc, out = cn.sh(tmpl.format(gds=gds, top="cpu8x_core", netlist=f"{out_dir}/cpu8x_core_pg.v", out=rdir), cwd=rdir)
        n = re.findall(r"(?:Total (?:DRC )?(?:Results|violations|errors))\D*(\d+)", out, re.I)
        vals[key] = int(n[-1]) if n else ("0" if rc == 0 else f"rc {rc}, see {key}/")
    print(f"   Reports: {os.path.relpath(out_dir, cn.ROOT)}")
    cn.record(lab, vals, mul_impl=m)


LABS = {"lab01": lab01, "lab04": lab04, "lab05": lab05, "lab06": lab06}
PD = {"lab07": lab07, "lab08": lab08, "lab09": lab09,
      "capstone": lambda cn, a, p: lab09(cn, a, p, lab="capstonec")}
