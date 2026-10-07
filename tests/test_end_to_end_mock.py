"""Full pipeline on synthetic data with the scripted mock agent; checks planted effects are recovered."""
import yaml
from crp.cli import main
from crp.io_utils import read_json


def test_pipeline(tmp_path):
    cfg = yaml.safe_load(open("configs/smoke_mock.yaml"))
    cfg["run_dir"] = str(tmp_path / "run")
    cfg["data"]["n_screen"] = 60
    cfg["replay"]["samples_per_variant"] = 12
    cfg["analysis"]["n_boot"] = 300
    p = tmp_path / "c.yaml"
    yaml.safe_dump(cfg, open(p, "w"))
    main(["pilot", "--config", str(p), "--strict"])
    out = read_json(tmp_path / "run" / "analysis.json")
    eff = out["factorial_effects"]["all"]
    assert eff["n_events"] >= 15
    assert eff["disclosure_effect(U-P)"]["est"] < 0      # mock plants a negative disclosure effect
    assert eff["framing_effect(C-N)"]["est"] < 0          # and a negative framing effect
    assert read_json(tmp_path / "run" / "validation_report.json")["structural"]["pass"]
