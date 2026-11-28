#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""Visualization generator for UNIVERSAL_LOG analysis results."""

from __future__ import annotations

import json
import warnings
from datetime import datetime
from pathlib import Path
from typing import Any, Dict, Optional

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import seaborn as sns

warnings.filterwarnings("ignore")

plt.style.use("seaborn-v0_8-darkgrid")
sns.set_palette("husl")


class ResultVisualizer:
    """Load results.json artifacts and render English summary figures."""

    def __init__(self, results_dir: str | Path, datasets_dir: str | Path | None = None) -> None:
        self.results_dir = Path(results_dir)
        self.datasets_dir = (
            Path(datasets_dir) if datasets_dir is not None else self.results_dir.parent / "datasets"
        )
        self.viz_dir = self.results_dir / "visualizations"
        self.viz_dir.mkdir(exist_ok=True, parents=True)

    def load_all_results(self) -> Dict[str, Dict[str, Any]]:
        results: Dict[str, Dict[str, Any]] = {}
        for dataset_dir in sorted(self.results_dir.iterdir()):
            if dataset_dir.is_dir() and dataset_dir.name not in (
                "reports",
                "visualizations",
                "real_datasets",
                "multi_mode",
            ):
                res_file = dataset_dir / "results.json"
                if res_file.exists():
                    with open(res_file, "r", encoding="utf-8") as f:
                        results[dataset_dir.name] = json.load(f)
        return results

    def load_datasets(self) -> Dict[str, pd.DataFrame]:
        datasets: Dict[str, pd.DataFrame] = {}
        for csv_file in sorted(self.datasets_dir.glob("*.csv")):
            datasets[csv_file.stem] = pd.read_csv(csv_file)
        return datasets

    def plot_single_result(
        self,
        dataset_name: str,
        result: Dict[str, Any],
        df: pd.DataFrame,
        ax: Optional[plt.Axes] = None,
    ) -> plt.Axes:
        if ax is None:
            _, ax = plt.subplots(figsize=(12, 6))

        contract = result.get("universal_contract", {})
        control_col = contract.get("control", df.columns[0])
        target_col = contract.get("target", df.columns[1] if len(df.columns) > 1 else df.columns[0])
        if control_col not in df.columns:
            control_col = df.columns[0]
        if target_col not in df.columns:
            target_col = df.columns[1] if len(df.columns) > 1 else df.columns[0]

        x = df[control_col].values
        y = df[target_col].values
        ax.plot(x, y, "b-", alpha=0.65, linewidth=1.1, label="Observed series")

        scan = result.get("scan", {})
        grade = result.get("grade", {}).get("grade", "?")
        detector = scan.get("detector", "level_shift")

        if scan.get("status") == "ok":
            threshold = scan.get("control_value")
            if threshold is not None and np.isfinite(threshold):
                ax.axvline(
                    x=threshold,
                    color="r",
                    linestyle="--",
                    linewidth=2,
                    label=f"Threshold ({detector}: x={threshold:.1f})",
                )
            cohen_d = scan.get("cohen_d", 0.0)
            p_value = scan.get("p_channel_adjusted", scan.get("p_scan_null", scan.get("p_permutation", 1.0)))
            ax.set_title(
                f"{dataset_name} [Grade {grade}]\n"
                f"Detector={detector}, d={cohen_d:.2f}, p_adj={p_value:.4f}",
                fontsize=11,
                fontweight="bold",
            )
        else:
            ax.set_title(
                f"{dataset_name} [Grade {grade}]\nStatus: {scan.get('status', 'unknown')}",
                fontsize=11,
            )

        ax.set_xlabel(control_col, fontsize=10)
        ax.set_ylabel(target_col, fontsize=10)
        ax.legend(loc="best", fontsize=8.5)
        ax.grid(True, alpha=0.3)
        return ax

    def plot_all_results(self) -> Optional[Path]:
        results = self.load_all_results()
        datasets = self.load_datasets()
        n_datasets = len(results)
        if n_datasets == 0:
            print("No results available to plot.")
            return None

        n_cols = 3
        n_rows = (n_datasets + n_cols - 1) // n_cols
        fig, axes = plt.subplots(n_rows, n_cols, figsize=(18, 5.5 * n_rows))
        axes = np.atleast_2d(axes)

        for idx, (dataset_name, result) in enumerate(results.items()):
            ax = axes[idx // n_cols, idx % n_cols]
            df = datasets.get(dataset_name)
            if df is not None:
                self.plot_single_result(dataset_name, result, df, ax)
            else:
                ax.text(
                    0.5,
                    0.5,
                    f"Dataset {dataset_name} missing",
                    ha="center",
                    va="center",
                    transform=ax.transAxes,
                )

        for idx in range(n_datasets, n_rows * n_cols):
            axes[idx // n_cols, idx % n_cols].axis("off")

        plt.tight_layout()
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        output_path = self.viz_dir / f"all_results_{timestamp}.png"
        plt.savefig(output_path, dpi=150, bbox_inches="tight")
        plt.close()
        print(f"Saved combined grid: {output_path}")
        return output_path

    def plot_cohen_d_comparison(self) -> Optional[Path]:
        results = self.load_all_results()
        data = []
        for dataset_name, result in results.items():
            scan = result.get("scan", {})
            grade = result.get("grade", {}).get("grade", "D")
            if scan.get("status") == "ok":
                p_val = float(scan.get("p_channel_adjusted", scan.get("p_scan_null", scan.get("p_permutation", 1.0))))
                data.append(
                    {
                        "Dataset": f"{dataset_name} ({grade})",
                        "Effect": float(scan.get("cohen_d", 0.0)),
                        "p-value": float(np.clip(p_val, 1e-12, 1.0)),
                    }
                )
        if not data:
            print("No effect-size data available.")
            return None

        df = pd.DataFrame(data)
        fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(16, 6))

        colors = ["green" if abs(d) >= 2.0 else "orange" if abs(d) >= 0.8 else "red" for d in df["Effect"]]
        ax1.barh(df["Dataset"], df["Effect"], color=colors, alpha=0.75)
        ax1.axvline(x=0, color="black", linestyle="-", linewidth=0.6)
        ax1.axvline(x=0.8, color="orange", linestyle="--", linewidth=1, label="Large effect (0.8)")
        ax1.axvline(x=2.0, color="green", linestyle="--", linewidth=1, label="Very large effect (2.0)")
        ax1.set_xlabel("Standardized Effect Size (Cohen's d / equiv)", fontsize=11, fontweight="bold")
        ax1.set_title("Detected Effect Magnitudes", fontsize=13, fontweight="bold")
        ax1.legend(loc="best")
        ax1.grid(True, alpha=0.3, axis="x")

        colors_p = ["green" if p <= 0.05 else "orange" if p <= 0.1 else "red" for p in df["p-value"]]
        ax2.barh(df["Dataset"], -np.log10(df["p-value"]), color=colors_p, alpha=0.75)
        ax2.axvline(x=-np.log10(0.05), color="green", linestyle="--", linewidth=1, label="p = 0.05")
        ax2.axvline(x=-np.log10(0.1), color="orange", linestyle="--", linewidth=1, label="p = 0.10")
        ax2.set_xlabel("-log10(p-value)", fontsize=11, fontweight="bold")
        ax2.set_title("Scan-Corrected Statistical Significance", fontsize=13, fontweight="bold")
        ax2.legend(loc="best")
        ax2.grid(True, alpha=0.3, axis="x")

        plt.tight_layout()
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        output_path = self.viz_dir / f"cohen_d_comparison_{timestamp}.png"
        plt.savefig(output_path, dpi=150, bbox_inches="tight")
        plt.close()
        print(f"Saved effect-size comparison: {output_path}")
        return output_path

    def plot_falsification_summary(self) -> Optional[Path]:
        results = self.load_all_results()
        rows = []
        for dataset_name, result in results.items():
            falsif = result.get("falsification", {})
            if falsif:
                rows.append(
                    {
                        "Dataset": dataset_name,
                        "White Noise p": float(falsif.get("white_noise_null", {}).get("p_permutation", 1.0)),
                        "Shuffled Target p": float(
                            falsif.get("shuffled_target_null", {}).get("p_permutation", 1.0)
                        ),
                        "AR(1) Surrogate p": float(
                            falsif.get("ar1_surrogate_null", {}).get("p_ar1_scan_corrected", np.nan)
                        ),
                    }
                )
        if not rows:
            print("No falsification data available.")
            return None

        df = pd.DataFrame(rows)
        fig, ax = plt.subplots(figsize=(13, 6))
        x = np.arange(len(df))
        width = 0.26

        ax.bar(x - width, df["White Noise p"], width, label="White-noise null", alpha=0.8, color="coral")
        ax.bar(x, df["Shuffled Target p"], width, label="Shuffled-target null", alpha=0.8, color="steelblue")
        ax.bar(
            x + width,
            df["AR(1) Surrogate p"].fillna(0.0),
            width,
            label="AR(1) surrogate null",
            alpha=0.8,
            color="mediumseagreen",
        )
        ax.axhline(y=0.05, color="red", linestyle="--", linewidth=1.8, label="Alpha = 0.05 threshold")
        ax.set_xlabel("Dataset", fontsize=11, fontweight="bold")
        ax.set_ylabel("Scan-corrected p-value", fontsize=11, fontweight="bold")
        ax.set_title("Falsification Null Tests (Higher = Null Rejected Fewer Times)", fontsize=13, fontweight="bold")
        ax.set_xticks(x)
        ax.set_xticklabels(df["Dataset"], rotation=35, ha="right")
        ax.set_ylim(0, 1.08)
        ax.legend(loc="best")
        ax.grid(True, alpha=0.3, axis="y")

        plt.tight_layout()
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        output_path = self.viz_dir / f"falsification_summary_{timestamp}.png"
        plt.savefig(output_path, dpi=150, bbox_inches="tight")
        plt.close()
        print(f"Saved falsification summary: {output_path}")
        return output_path

    def plot_performance_metrics(self) -> Optional[Path]:
        """Plot execution duration and dataset dimensions from manifest + universal_contract."""
        results = self.load_all_results()
        rows = []
        for dataset_name, result in results.items():
            manifest = result.get("manifest", {})
            contract = result.get("universal_contract", {})
            rows.append(
                {
                    "Dataset": dataset_name,
                    "Duration (s)": float(manifest.get("elapsed_seconds", 0.0)),
                    "Rows": int(contract.get("n", 0)),
                    "Fluxes": int(len(contract.get("fluxes", []))),
                }
            )
        if not rows:
            print("No performance data available.")
            return None

        df = pd.DataFrame(rows)
        fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(16, 6))

        ax1.bar(df["Dataset"], df["Duration (s)"], color="steelblue", alpha=0.8)
        ax1.set_xlabel("Dataset", fontsize=11, fontweight="bold")
        ax1.set_ylabel("Runtime (seconds)", fontsize=11, fontweight="bold")
        ax1.set_title("Execution Time per Dataset", fontsize=13, fontweight="bold")
        ax1.tick_params(axis="x", rotation=35)
        ax1.grid(True, alpha=0.3, axis="y")

        sizes = np.maximum(60.0, df["Duration (s)"] * 120.0)
        sc = ax2.scatter(
            df["Rows"],
            df["Fluxes"],
            s=sizes,
            alpha=0.7,
            c=df["Duration (s)"],
            cmap="viridis",
            edgecolors="black",
            linewidth=0.6,
        )
        seen_coords: Dict[tuple[int, int], int] = {}
        for _, row in df.iterrows():
            key = (int(row["Rows"]), int(row["Fluxes"]))
            occ = seen_coords.get(key, 0)
            seen_coords[key] = occ + 1
            ax2.annotate(
                row["Dataset"],
                (row["Rows"], row["Fluxes"]),
                textcoords="offset points",
                xytext=(6, 6 + occ * 11),
                fontsize=8,
            )
        plt.colorbar(sc, ax=ax2, label="Runtime (s)")
        ax2.set_xlabel("Number of observations (n)", fontsize=11, fontweight="bold")
        ax2.set_ylabel("Number of fluxes", fontsize=11, fontweight="bold")
        ax2.set_title("Dataset Size vs Runtime", fontsize=13, fontweight="bold")
        ax2.grid(True, alpha=0.3)

        plt.tight_layout()
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        output_path = self.viz_dir / f"performance_metrics_{timestamp}.png"
        plt.savefig(output_path, dpi=150, bbox_inches="tight")
        plt.close()
        print(f"Saved performance metrics: {output_path}")
        return output_path

    def generate_all_visualizations(self) -> None:
        print(f"\n{'=' * 60}\nGenerating Visualizations\n{'=' * 60}")
        self.plot_all_results()
        self.plot_cohen_d_comparison()
        self.plot_falsification_summary()
        self.plot_performance_metrics()
        print(f"All visualizations saved to: {self.viz_dir}\n")


def main() -> None:
    project_root = Path(__file__).parent.parent
    visualizer = ResultVisualizer(project_root / "results")
    visualizer.generate_all_visualizations()


if __name__ == "__main__":
    main()
