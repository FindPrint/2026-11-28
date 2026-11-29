#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""Automated integration test runner for UNIVERSAL_LOG across all benchmark datasets."""

from __future__ import annotations

import json
import subprocess
import sys
import traceback
from datetime import datetime
from pathlib import Path
from typing import Any, Dict, List

import pandas as pd


class TestRunner:
    """Execute UNIVERSAL_LOG CLI on every CSV dataset and aggregate reports."""

    def __init__(self, project_root: str | Path) -> None:
        self.project_root = Path(project_root)
        self.datasets_dir = self.project_root / "datasets"
        self.results_dir = self.project_root / "results"
        self.results: List[Dict[str, Any]] = []

    def load_metadata(self) -> Dict[str, Any]:
        metadata_path = self.datasets_dir / "datasets_metadata.json"
        if metadata_path.exists():
            with open(metadata_path, "r", encoding="utf-8") as f:
                return json.load(f)
        return {}

    def get_datasets(self) -> List[Path]:
        return sorted(self.datasets_dir.glob("*.csv"))

    def run_analysis(self, dataset_path: Path, mode: str = "fast") -> Dict[str, Any]:
        output_dir = self.results_dir / dataset_path.stem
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

        print(f"\n{'=' * 60}")
        print(f"Analyzing {dataset_path.name} (mode={mode})")
        print(f"{'=' * 60}")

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
                "stdout": proc.stdout,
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
                "stdout": "",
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
                "stdout": "",
                "stderr": f"{exc}\n{traceback.format_exc()}",
                "result_json": None,
                "output_dir": str(output_dir),
            }

    def run_all_tests(self, modes: List[str] | None = None) -> List[Dict[str, Any]]:
        if modes is None:
            modes = ["fast"]
        datasets = self.get_datasets()
        metadata = self.load_metadata()

        print(f"\n{'=' * 60}")
        print("UNIVERSAL_LOG Integration Test Suite")
        print(f"{'=' * 60}")
        print(f"Datasets found: {len(datasets)}")
        print(f"Modes: {modes}")
        print(f"{'=' * 60}\n")

        for dataset in datasets:
            for mode in modes:
                result = self.run_analysis(dataset, mode)
                result["metadata"] = metadata.get(dataset.name, {})
                self.results.append(result)
                status = "PASS" if result["success"] else "FAIL"
                grade = (result["result_json"] or {}).get("grade", {}).get("grade", "N/A")
                print(
                    f"[{status}] {dataset.name} ({mode}) - {result['duration']:.2f}s - Grade={grade}"
                )
                if not result["success"]:
                    print(f"  Error: {result['stderr'][:250]}")

        return self.results

    def generate_report(self) -> tuple[Path, Path, Path] | None:
        if not self.results:
            print("No results to report.")
            return None

        report_dir = self.results_dir / "reports"
        report_dir.mkdir(exist_ok=True, parents=True)
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")

        compact_results = []
        for r in self.results:
            res = r.get("result_json") or {}
            compact_results.append(
                {
                    "dataset": r["dataset"],
                    "mode": r["mode"],
                    "success": r["success"],
                    "duration": r["duration"],
                    "returncode": r["returncode"],
                    "metadata": r.get("metadata", {}),
                    "grade": res.get("grade"),
                    "scan": res.get("scan"),
                    "walk_forward": res.get("walk_forward"),
                    "output_dir": r["output_dir"],
                }
            )

        json_report = {
            "timestamp": timestamp,
            "total_tests": len(self.results),
            "successful": sum(1 for r in self.results if r["success"]),
            "failed": sum(1 for r in self.results if not r["success"]),
            "total_duration": sum(r["duration"] for r in self.results),
            "results": compact_results,
        }

        json_path = report_dir / f"test_report_{timestamp}.json"
        with open(json_path, "w", encoding="utf-8") as f:
            json.dump(json_report, f, indent=2)

        txt_path = report_dir / f"test_report_{timestamp}.txt"
        with open(txt_path, "w", encoding="utf-8") as f:
            f.write("=" * 70 + "\n")
            f.write("UNIVERSAL_LOG Integration Test Report\n")
            f.write("=" * 70 + "\n\n")
            f.write(f"Date: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n")
            f.write(f"Total tests: {len(self.results)}\n")
            f.write(f"Passed: {json_report['successful']}\n")
            f.write(f"Failed: {json_report['failed']}\n")
            f.write(f"Total duration: {json_report['total_duration']:.2f}s\n\n")
            f.write("-" * 70 + "\nResults by dataset:\n" + "-" * 70 + "\n\n")

            for result in self.results:
                status = "PASS" if result["success"] else "FAIL"
                f.write(f"[{status}] {result['dataset']} ({result['mode']})\n")
                f.write(f"  Duration: {result['duration']:.2f}s\n")
                f.write(f"  Description: {result['metadata'].get('description', 'N/A')}\n")
                res = result.get("result_json") or {}
                scan = res.get("scan", {})
                grade = res.get("grade", {})
                if grade:
                    f.write(f"  Grade: {grade.get('grade')} ({grade.get('verdict')})\n")
                if scan:
                    f.write(f"  Detector: {scan.get('detector', 'level_shift')}\n")
                    f.write(f"  Threshold: {scan.get('control_value', 'N/A')}\n")
                    f.write(f"  Effect (Cohen-d): {scan.get('cohen_d', 'N/A')}\n")
                    f.write(f"  p-value: {scan.get('p_permutation', 'N/A')}\n")
                if not result["success"]:
                    f.write(f"  Error: {result['stderr'][:300]}\n")
                f.write("\n")

        summary_data = []
        for result in self.results:
            res = result.get("result_json") or {}
            scan = res.get("scan", {})
            grade = res.get("grade", {})
            summary_data.append(
                {
                    "dataset": result["dataset"],
                    "mode": result["mode"],
                    "success": result["success"],
                    "duration": result["duration"],
                    "grade": grade.get("grade", ""),
                    "detector": scan.get("detector", ""),
                    "threshold": scan.get("control_value", ""),
                    "cohen_d": scan.get("cohen_d", ""),
                    "null_model": scan.get("null_model", ""),
                    "p_screen": scan.get("p_screen", ""),
                    "p_refined": scan.get("p_refined", ""),
                    "p_raw": scan.get("p_channel_raw", scan.get("p_scan_null", "")),
                    "p_adjusted": scan.get("p_channel_adjusted", ""),
                    "description": result["metadata"].get("description", ""),
                }
            )

        df_summary = pd.DataFrame(summary_data)
        csv_path = report_dir / f"test_summary_{timestamp}.csv"
        df_summary.to_csv(csv_path, index=False)

        print(f"\nReports written:\n  JSON: {json_path}\n  TXT:  {txt_path}\n  CSV:  {csv_path}")
        print(
            f"Summary: {json_report['successful']}/{len(self.results)} passed "
            f"in {json_report['total_duration']:.2f}s"
        )
        return json_path, txt_path, csv_path


def _check_synthetic_sanity(results: List[Dict[str, Any]]) -> List[str]:
    """Verify minimum expected grades on canonical labeled synthetic datasets."""
    errors: List[str] = []
    by_name = {r["dataset"]: r for r in results}
    if "demo_step.csv" in by_name and by_name["demo_step.csv"]["success"]:
        g = (by_name["demo_step.csv"].get("result_json") or {}).get("grade", {}).get("grade")
        if g not in ("A", "B"):
            errors.append(f"demo_step.csv expected Grade A/B, got {g!r}")
    if "null_data.csv" in by_name and by_name["null_data.csv"]["success"]:
        g = (by_name["null_data.csv"].get("result_json") or {}).get("grade", {}).get("grade")
        if g != "D":
            errors.append(f"null_data.csv expected Grade D, got {g!r}")
    return errors


def main(project_root: Path | None = None) -> int:
    root = Path(project_root) if project_root is not None else Path(__file__).parent.parent
    runner = TestRunner(root)
    runner.run_all_tests(modes=["fast"])
    if not runner.results:
        print("FAIL: No datasets found in integration corpus.", file=sys.stderr)
        return 1
    runner.generate_report()
    n_failed = sum(1 for r in runner.results if not r["success"])
    sanity_errors = _check_synthetic_sanity(runner.results)
    for err in sanity_errors:
        print(f"FAIL [sanity]: {err}", file=sys.stderr)
    if n_failed > 0 or sanity_errors:
        print(
            f"FAIL: Integration suite failed ({n_failed} execution failure(s), "
            f"{len(sanity_errors)} sanity assertion failure(s)).",
            file=sys.stderr,
        )
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
