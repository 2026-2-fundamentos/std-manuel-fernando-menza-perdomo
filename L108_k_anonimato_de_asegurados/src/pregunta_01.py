def pregunta_01():
  import json
  from pathlib import Path

  import pandas as pd
  source = Path("data") / "insurance.csv.gz"
  df = pd.read_csv(source, compression="gzip")

  original_quasi_identifiers = [
        "age",
        "sex",
        "bmi",
        "children",
        "region",
    ]
  original_class_sizes = df.groupby(
        original_quasi_identifiers, dropna=False
    ).size()

  df["age_group"] = pd.cut(
        df["age"],
        bins=[18, 30, 40, 50, 65],
        labels=["18-29", "30-39", "40-49", "50-64"],
        right=False,
    ).astype(str)
  df["bmi_group"] = pd.cut(
        df["bmi"],
        bins=[float("-inf"), 18.5, 25, 30, float("inf")],
        labels=["bajo peso", "normal", "sobrepeso", "obesidad"],
        right=False,
    ).astype(str)
  df["children_group"] = pd.cut(
        df["children"],
        bins=[-1, 0, 2, float("inf")],
        labels=["0", "1-2", "3+"],
        right=True,
    ).astype(str)

  scheme_columns = {
        "with_children": [
            "age_group",
            "sex",
            "bmi_group",
            "children_group",
            "region",
        ],
        "without_children": ["age_group", "sex", "bmi_group", "region"],
    }

  scheme_metrics = {}
  published_masks = {}
  for scheme_name, quasi_identifiers in scheme_columns.items():
        class_sizes = df.groupby(quasi_identifiers, dropna=False).size()
        row_class_sizes = df.groupby(
            quasi_identifiers, dropna=False
        )["age"].transform("size")
        published_mask = row_class_sizes >= 5
        published = df.loc[published_mask]

        published_diversity = published.groupby(
            quasi_identifiers, dropna=False
        )["smoker"].nunique()
        classes_without_diversity = published_diversity[
            published_diversity == 1
        ].index
        if len(classes_without_diversity):
            diversity_index = pd.MultiIndex.from_frame(
                published[quasi_identifiers]
            )
            records_without_diversity = int(
                diversity_index.isin(classes_without_diversity).sum()
            )
        else:
            records_without_diversity = 0

        scheme_metrics[scheme_name] = {
            "quasi_identifiers": quasi_identifiers,
            "equivalence_classes": int(len(class_sizes)),
            "k_before_suppression": int(class_sizes.min()),
            "suppressed_records": int((~published_mask).sum()),
            "published_records": int(published_mask.sum()),
            "published_classes": int((class_sizes >= 5).sum()),
            "classes_without_smoker_diversity": int(
                len(classes_without_diversity)
            ),
            "records_without_smoker_diversity": records_without_diversity,
        }
        published_masks[scheme_name] = published_mask

  selected_scheme = min(
        scheme_metrics,
        key=lambda name: scheme_metrics[name]["suppressed_records"],
    )
  selected_quasi_identifiers = scheme_columns[selected_scheme]
  published = df.loc[
        published_masks[selected_scheme],
        selected_quasi_identifiers + ["smoker", "charges"],
    ].copy()

  report = {
        "original_k": int(original_class_sizes.min()),
        "original_unique_records": int((original_class_sizes == 1).sum()),
        "schemes": scheme_metrics,
        "selected_scheme": selected_scheme,
        "mean_charges_original": float(df["charges"].mean()),
        "mean_charges_published": float(published["charges"].mean()),
        "smoker_rate_original": float(df["smoker"].eq("yes").mean()),
        "smoker_rate_published": float(published["smoker"].eq("yes").mean()),
    }

  submission_dir = Path("submission")
  submission_dir.mkdir(parents=True, exist_ok=True)
  (submission_dir / "privacy_report.json").write_text(
      json.dumps(report, indent=2, ensure_ascii=False),
      encoding="utf-8",
    )
  published.to_csv(
        submission_dir / "insurance_published.csv",
        index=False,
    )

  return report
    