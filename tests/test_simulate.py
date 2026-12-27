"""End-to-end tests of the one-call API with a fake PHITS that writes real-format outputs,
plus parser tests on PHITS's own sample outputs when a PHITS installation is present."""
import os
from pathlib import Path

import numpy as np
import pytest

import phitskit as pk

FAKE = Path(__file__).parent / "fake_phits"


@pytest.fixture
def fake_phits(tmp_path, monkeypatch):
    monkeypatch.setenv("PHITSPATH", str(FAKE))
    monkeypatch.chdir(tmp_path)
    return tmp_path


def test_simulate_water_full(fake_phits):
    r = pk.simulate_water(pk.proton_beam(150), lateral=True, let=True, verbose=False)
    assert r.source == "phits" and not r.cached
    assert r.input_file.name == "run.inp" and r.folder.parent.name == "phitskit_runs"
    assert abs(r.metrics.r80 - 15.64) < 0.1
    assert r.dose[-1] == pytest.approx(1.2345e-101)          # Fortran E-less exponent
    assert r.dose_gy is not None and np.all(r.dose_gy >= 0)
    assert r.lateral_dose.shape == (40, 60)
    assert np.all(np.diff(r.lateral_r) > 0) and np.all(np.diff(r.lateral_z) > 0)
    k = np.argmin(abs(r.lateral_z - 5))
    assert np.argmax(r.lateral_dose[:, k]) == 0               # peak on the axis
    assert r.lateral_err is not None
    assert len(r.let_z) == 300 and r.let_d[150] > r.let_d[10]
    df = r.to_dataframe()
    assert {"z_cm", "dose", "rel_err_%", "dose_Gy_per_source"} <= set(df.columns)


def test_cache_and_rerun(fake_phits):
    a = pk.simulate_water(pk.proton_beam(120), verbose=False)
    b = pk.simulate_water(pk.proton_beam(120), verbose=False)
    assert b.cached and b.folder == a.folder and np.allclose(a.dose, b.dose)
    c = pk.simulate_water(pk.proton_beam(120), histories=10_000, verbose=False)
    assert not c.cached and c.folder != a.folder            # other settings, other folder
    d = pk.simulate_water(pk.proton_beam(120), rerun=True, verbose=False)
    assert not d.cached and d.folder == a.folder


def test_phits_error_is_reported(fake_phits):
    with pytest.raises(pk.phits_run_error, match="s-type = 99"):
        pk.simulate_water(pk.proton_beam(150), title="FAIL on purpose", verbose=False)


def test_model_backend_without_phits(tmp_path, monkeypatch):
    monkeypatch.setenv("PHITSPATH", str(tmp_path / "nowhere"))
    monkeypatch.setattr(pk.simulate, "find_phits_path",
                        lambda p=None: (_ for _ in ()).throw(FileNotFoundError("no PHITS")))
    with pytest.warns(UserWarning, match="Bortfeld"):
        r = pk.simulate_water(pk.proton_beam(150), verbose=False)
    assert r.source == "model" and r.dose_gy is None
    with pytest.raises(FileNotFoundError):
        pk.simulate_water(pk.proton_beam(150), backend="phits", verbose=False)


def test_simulate_sobp(fake_phits):
    s = pk.simulate_sobp(10, 15, library_histories=10_000, check_histories=10_000, verbose=False)
    assert s.check is not None and s.check.source == "phits"
    assert s.plan.metrics["flatness"] < 0.02
    assert s.metrics["flatness"] < 0.03
    assert 14.9 < s.metrics["distal_90"] < 15.4
    again = pk.simulate_sobp(10, 15, library_histories=10_000, check_histories=10_000, verbose=False)
    assert again.check.cached
    assert len(s.table()) == int((s.plan.weights > 0).sum())


# ---------------------------------------------------------------- PHITS's own sample outputs
def _phits_root():
    try:
        return pk.find_phits_path()
    except FileNotFoundError:
        return None


_ROOT = _phits_root()
_PT = None if _ROOT is None else _ROOT / "recommendation" / "ParticleTherapy"
needs_samples = pytest.mark.skipif(_PT is None or not (_PT / "dose.out").exists(),
                                   reason="PHITS recommendation/ParticleTherapy outputs not found")


@needs_samples
def test_real_phits_depth_dose():
    z, d, e = pk.read_depth_dose(_PT / "dose.out")
    assert len(z) == 100 and np.all(d > 0) and np.all(e >= 0)
    t = pk.read_tally(_PT / "dose.out")
    assert t.tables[0].xlabel.startswith("z") and t.tables[0].page["r_range"] == (0.0, 1.0)


@needs_samples
def test_real_phits_let_samepage_z():
    zl, zu, L, S = pk.read_let_spectra(_PT / "let-distribution.out")
    assert len(zl) == S.shape[0] and np.all(zu > zl) and S.shape[1] == len(L)
    letd = pk.dose_averaged_let(L, S)
    assert np.nanmax(letd) > np.nanmin(letd)


def test_run_phits_progress_bar(tmp_path, monkeypatch, capsys):
    """run_phits shows a progress bar from PHITS's 'bat[ n] ncas = ...' console lines."""
    from pathlib import Path

    import phitskit as pk
    from phitskit.phits_io import _run_plan

    fake = Path(__file__).parent / "fake_phits"
    monkeypatch.setenv("PHITSPATH", str(fake))
    monkeypatch.delenv("PHITSKIT_PROGRESS", raising=False)
    import sys
    monkeypatch.setitem(sys.modules, "tqdm.auto", None)        # the built-in text bar
    inp = tmp_path / "p.inp"
    inp.write_text("[ Title ]\nprogress test\n\n[ Parameters ]\n maxcas = 250\n maxbch = 4\n"
                   " file(22) = mybatch.out\n\n[ End ]\n")
    assert _run_plan(inp) == (250, 4, "mybatch.out")
    proc = pk.run_phits(inp)
    assert proc.returncode == 0
    assert "bat[     4] ncas =" in proc.stdout             # console output kept
    err = capsys.readouterr().err
    assert "PHITS p.inp" in err and "100.0%" in err and "1,000/1,000 histories" in err
    pk.run_phits(inp, progress=False)                       # no bar
    assert capsys.readouterr().err == ""
    monkeypatch.setenv("PHITSKIT_PROGRESS", "0")
    pk.run_phits(inp)
    assert capsys.readouterr().err == ""


def test_run_phits_progress_bar_tqdm_has_total(tmp_path, monkeypatch, capsys):
    """With tqdm the bar shows done/total and a percentage, not '1.20M/?'."""
    from pathlib import Path

    pytest.importorskip("tqdm")
    import phitskit as pk

    monkeypatch.setenv("PHITSPATH", str(Path(__file__).parent / "fake_phits"))
    monkeypatch.delenv("PHITSKIT_PROGRESS", raising=False)
    inp = tmp_path / "t.inp"
    inp.write_text("[ Title ]\ntqdm test\n\n[ Parameters ]\n maxcas = 250\n maxbch = 4\n\n[ End ]\n")
    pk.run_phits(inp)
    err = capsys.readouterr().err
    assert "1.00k/1.00k" in err and "100%" in err and "/?" not in err


@pytest.mark.parametrize("tqdm", [True, False])
def test_progress_bar_clock_status_and_early_stop(monkeypatch, capsys, tqdm):
    """Between batches the bar still moves; PHITS stopping early is said, not hidden."""
    import sys

    from phitskit import phits_io

    if tqdm:
        pytest.importorskip("tqdm")
    else:
        monkeypatch.setitem(sys.modules, "tqdm.auto", None)
    monkeypatch.setattr(phits_io, "_is_live", lambda stream: True)
    monkeypatch.setattr(phits_io._ProgressBar, "TICK", 0.0)
    bar = phits_io._ProgressBar(1000, "x", 20)
    bar.tick()
    assert "initializing" in capsys.readouterr().err
    bar.start()
    bar.tick()
    assert "batch 1 of 20 running" in capsys.readouterr().err
    bar.update(200, 4)
    bar.tick()
    assert "batch 5 of 20 running" in capsys.readouterr().err
    bar.close(True)
    err = capsys.readouterr().err
    assert "finished early after batch 4 of 20" in err and "100" in err
    monkeypatch.setattr(phits_io, "_is_live", lambda stream: False)       # a log file
    bar = phits_io._ProgressBar(1000, "x", 20)
    capsys.readouterr()
    bar.tick()
    assert capsys.readouterr().err == ""
    bar.close(False)


def test_progress_bar_moves_between_batches(monkeypatch, capsys):
    """The bar goes on at the mean batch speed, but not past the running batch."""
    import sys

    from phitskit import phits_io

    now = [0.0]
    monkeypatch.setattr(phits_io.time, "time", lambda: now[0])
    monkeypatch.setitem(sys.modules, "tqdm.auto", None)
    monkeypatch.setattr(phits_io, "_is_live", lambda stream: True)
    bar = phits_io._ProgressBar(1000, "x", 10)
    now[0] = 30.0                                  # reading the geometry does not count
    bar.start()
    assert bar.shown == 0
    now[0] = 40.0
    bar.update(100, 1)
    assert bar.shown == 100
    now[0] = 45.0
    capsys.readouterr()
    bar.tick()
    assert bar._t_start == 30.0
    assert bar.shown == 150 and "150/1,000" in capsys.readouterr().err
    now[0] = 46.0
    bar._draw()                                    # 16 s for 16 %, without the 30 s of loading
    assert "16.0%" in (err := capsys.readouterr().err) and "ETA 1m24s" in err
    now[0] = 500.0
    assert bar.shown == 195
    bar.close(False)                               # stopped: only what PHITS reported
    assert bar.n == 100


def _alive(pid):
    import os
    try:
        os.kill(pid, 0)
    except OSError:
        return False
    try:                                         # a zombie counts as gone
        with open(f"/proc/{pid}/stat") as f:
            return f.read().split(")")[-1].split()[0] != "Z"
    except OSError:
        return True


def _hang_input(tmp_path):
    inp = tmp_path / "h.inp"
    inp.write_text("[ Title ]\nHANG test\n\n[ Parameters ]\n maxcas = 10\n maxbch = 100\n\n[ End ]\n")
    return inp


@pytest.mark.skipif(os.name == "nt", reason="POSIX process groups")
@pytest.mark.parametrize("progress,presses", [(True, 1), (False, 1), (True, 4)])
def test_run_phits_interrupt_kills_process_tree(tmp_path, monkeypatch, progress, presses):
    """Interrupt kernel / Ctrl+C stops PHITS and its worker processes, then re-raises."""
    import _thread
    import signal
    import threading
    import time
    from pathlib import Path

    import phitskit as pk

    # interrupt_main() only raises KeyboardInterrupt while Python handles SIGINT. A test
    # run started in the background (nohup, '&', CI runners, agent shells) inherits SIGINT
    # as ignored, so restore the handler Jupyter and an interactive Python have.
    saved = signal.getsignal(signal.SIGINT)
    signal.signal(signal.SIGINT, signal.default_int_handler)
    monkeypatch.setenv("PHITSPATH", str(Path(__file__).parent / "fake_phits"))
    inp = _hang_input(tmp_path)
    pids_file = tmp_path / "hang_pids.txt"

    def interrupt():
        t_end = time.time() + 20
        while not pids_file.exists() and time.time() < t_end:
            time.sleep(0.05)
        time.sleep(0.3)
        for _ in range(presses):                 # an impatient user presses it again
            _thread.interrupt_main()             # what Jupyter's "Interrupt kernel" does
            time.sleep(0.1)

    presser = threading.Thread(target=interrupt, daemon=True)
    presser.start()
    t0 = time.time()
    try:
        with pytest.raises(KeyboardInterrupt):
            try:
                pk.run_phits(inp, progress=progress, timeout=60)   # fail fast, never hang
            finally:                             # a press after the run has ended would stop pytest itself
                signal.signal(signal.SIGINT, signal.SIG_IGN)
        took = time.time() - t0
        presser.join(30)
    finally:
        signal.signal(signal.SIGINT, saved)
    assert took < 20
    pids = [int(p) for p in pids_file.read_text().split()]
    assert len(pids) == 3
    time.sleep(0.2)
    assert not any(_alive(p) for p in pids), "PHITS or a worker process survived"


@pytest.mark.skipif(os.name == "nt", reason="POSIX process groups")
def test_run_phits_timeout_kills_process_tree(tmp_path, monkeypatch):
    import subprocess
    import time
    from pathlib import Path

    import phitskit as pk

    monkeypatch.setenv("PHITSPATH", str(Path(__file__).parent / "fake_phits"))
    inp = _hang_input(tmp_path)
    with pytest.raises(subprocess.TimeoutExpired):
        pk.run_phits(inp, timeout=3, progress=False)
    pids = [int(p) for p in (tmp_path / "hang_pids.txt").read_text().split()]
    time.sleep(0.2)
    assert not any(_alive(p) for p in pids)


def test_run_plan_reads_generated_inputs(tmp_path):
    """The bar's total comes from maxcas x maxbch in inputs phitskit writes."""
    import phitskit as pk
    from phitskit.phits_io import _run_plan

    inp = pk.write_bsa_input(tmp_path / "bsa.inp", pk.load_bsa("kansai"), maxcas=120000, maxbch=25)
    maxcas, maxbch, _ = _run_plan(inp)
    assert (maxcas, maxbch) == (120000, 25)


def test_with_threads():
    from phitskit.phits_io import with_threads

    t = "[ Title ]\nx\n"
    assert with_threads(t, 1) == t and with_threads(t, None) == t
    assert with_threads(t, 8) == "$OMP = 8\n" + t
    assert with_threads("$OMP = 8\n" + t, 0) == "$OMP = 0\n" + t
    assert with_threads("$OMP = 8\n" + t, 1) == t
    with pytest.raises(ValueError):
        with_threads(t, -2)
