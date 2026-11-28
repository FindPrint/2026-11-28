#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""Multi-mode benchmark runner (fast, robust, full) for UNIVERSAL_LOG."""

from __future__ import annotations

import json
import subprocess
import sys
import traceback
from datetime import datetime
from pathlib import Path
from typing import Any, Dict, List

import pandas as pd


class MultiModeTestRunner:
    """Compare threshold detection stability and runtime across execution modes."""

    def __init__(self, project_root: str | Path) -> None:
        self.project_root = Path(project_root)
        self.datasets_dir = self.project_root / "datasets"
        self.results_dir = self.project_root / "results"
        self.results: List[Dict[str, Any]] = []

    def get_datasets(self) -> List[Path]:
        return sorted(self.datasets_dir.glob("*.csv"))

    def load_metadata(self) -> Dict[str, Any]:
        metadata_path = self.datasets_dir / "datasets_metadata.json"
        if metadata_path.exists():
            with open(metadata_path, "r", encoding="utf-8") as f:
                return json.load(f)
        return {}

    def run_analysis(self, dataset_path: Path, mode: str = "fast") -> Dict[str, Any]:
        output_dir = self.results_dir / "multi_mode" / f"{dataset_path.stem}_{mode}"
        output_dir.mkdir(exist_ok=True, parents=True)

        cmd = [
            sys.executable,
            "-m",
            "universal_log",
            "--input",
            str(dataset_path),
            "--mode",
            mode,
            "--output",
            str(output_dir),
        ]

        print(f"\nAnalyzing {dataset_path.name} (mode={mode})")
        start_time = datetime.now()
        try:
            proc = subprocess.run(
                cmd,
                cwd=str(self.project_root),
                capture_output=True,
                text=True,
                timeout=300,
            )
            duration = (datetime.now() - start_time).total_seconds()
            results_file = output_dir / "results.json"
            result_json = None
            if results_file.exists():
                with open(results_file, "r", encoding="utf-8") as f:
                    result_json = json.load(f)
            success = proc.returncode == 0 and result_json is not None

            return {
                "dataset": dataset_path.name,
                "mode": mode,
                "success": success,
                "duration": duration,
                "returncode": proc.returncode,
                "stderr": proc.stderr,
                "result_json": result_json,
                "output_dir": str(output_dir),
            }
        except subprocess.TimeoutExpired:
            duration = (datetime.now() - start_time).total_seconds()
            return {
                "dataset": dataset_path.name,
                "mode": mode,
                "success": False,
                "duration": duration,
                "returncode": -1,
                "stderr": "Timeout after 300 seconds",
                "result_json": None,
                "output_dir": str(output_dir),
            }
        except Exception as exc:
            duration = (datetime.now() - start_time).total_seconds()
            return {
                "dataset": dataset_path.name,
                "mode": mode,
                "success": False,
                "duration": duration,
                "returncode": -1,
                "stderr": f"{exc}\n{traceback.format_exc()}",
                "result_json": None,
                "output_dir": str(output_dir),
            }

    def run_all_tests(self, modes: List[str] | None = None) -> List[Dict[str, Any]]:
        if modes is None:
            modes = ["fast", "robust"]
        datasets = self.get_datasets()
        metadata = self.load_metadata()

        for dataset in datasets:
            for mode in modes:
                result = self.run_analysis(dataset, mode)
                result["metadata"] = metadata.get(dataset.name, {})
                self.results.append(result)
                status = "PASS" if result["success"] else "FAIL"
                print(f"[{status}] {dataset.name} ({mode}) - {result['duration']:.2f}s")
        return self.results

    def generate_report(self) -> tuple[Path, Path, Path] | None:
        if not self.results:
            print("No results to report.")
            return None

        report_dir = self.results_dir / "reports"
        report_dir.mkdir(exist_ok=True, parents=True)
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")

        modes_tested = sorted({r["mode"] for r in self.results})
        compact = [
            {
                "dataset": r["dataset"],
                "mode": r["mode"],
                "success": r["success"],
                "duration": r["duration"],
                "grade": (r.get("result_json") or {}).get("grade", {}).get("grade"),
                "scan": (r.get("result_json") or {}).get("scan"),
            }
            for r in self.results
        ]
        json_report = {
            "timestamp": timestamp,
            "total_tests": len(self.results),
            "successful": sum(1 for r in self.results if r["success"]),
            "failed": sum(1 for r in self.results if not r["success"]),
            "total_duration": sum(r["duration"] for r in self.results),
            "modes_tested": modes_tested,
            "results": compact,
        }

        json_path = report_dir / f"multi_mode_report_{timestamp}.json"
        with open(json_path, "w", encoding="utf-8") as f:
            json.dump(json_report, f, indent=2)

        txt_path = report_dir / f"multi_mode_report_{timestamp}.txt"
        with open(txt_path, "w", encoding="utf-8") as f:
            f.write("=" * 70 + "\n")
            f.write("UNIVERSAL_LOG Multi-Mode Comparison Report\n")
            f.write("=" * 70 + "\n\n")
            f.write(f"Modes: {', '.join(modes_tested)}\n")
            f.write(f"Passed: {json_report['successful']}/{len(self.results)}\n")
            f.write(f"Duration: {json_report['total_duration']:.2f}s\n\n")

            for dataset in sorted({r["dataset"] for r in self.results}):
                f.write(f"\n{dataset}:\n")
                for result in [r for r in self.results if r["dataset"] == dataset]:
                    status = "PASS" if result["success"] else "FAIL"
                    line = f"  [{status}] mode={result['mode']}: {result['duration']:.2f}s"
                    res = result.get("result_json") or {}
                    scan = res.get("scan", {})
                    grade = res.get("grade", {}).get("grade", "N/A")
                    d_val = scan.get("cohen_d")
                    d_str = f"{d_val:.2f}" if isinstance(d_val, (int, float)) else "N/A"
                    thr_val = scan.get("control_value", "N/A")
                    line += f" | Grade={grade} | Threshold={thr_val} | Cohen-d={d_str}"
                    f.write(line + "\n")

        summary_data = []
        for result in self.results:
            res = result.get("result_json") or {}
            scan = res.get("scan", {})
            summary_data.append(
                {
                    "dataset": result["dataset"],
                    "mode": result["mode"],
                    "success": result["success"],
                    "duration": result["duration"],
                    "grade": res.get("grade", {}).get("grade", ""),
                    "threshold": scan.get("control_value", None),
                    "cohen_d": scan.get("cohen_d", None),
                    "p_value": scan.get("p_permutation", None),
                }
            )
        df_summary = pd.DataFrame(summary_data)
        csv_path = report_dir / f"multi_mode_summary_{timestamp}.csv"
        df_summary.to_csv(csv_path, index=False)

        if len(modes_tested) > 1:
            pivot_df = df_summary.pivot(
                index="dataset",
                columns="mode",
                values=["grade", "cohen_d", "threshold", "p_value"],
            )
            pivot_df.to_csv(report_dir / f"multi_mode_comparison_{timestamp}.csv")

        print(f"Multi-mode reports saved to {report_dir}")
        return json_path, txt_path, csv_path


def main() -> None:
    project_root = Path(__file__).parent.parent
    runner = MultiModeTestRunner(project_root)
    runner.run_all_tests(modes=["fast", "robust"])
    runner.generate_report()


if __name__ == "__main__":
    main()
