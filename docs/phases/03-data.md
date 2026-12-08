<!-- Generated from docs/workflow.html. Tick the deliverables in your PR when this phase closes. -->
# Phase 03 — Data Preparation, EDA & Validation

*Phase 03 · Data — domain divergence begins here*

Build the foundation your model stands on. Bad data cannot be fixed by a better algorithm. Critical: build the eval harness in THIS phase — not Phase 6.

## Steps

> Critical rule: Build your evaluation harness and golden eval set in this phase — before any modelling. Teams that build eval in Phase 6 produce biased results because they've already seen the data. Evals built here are clean, independent, and trustworthy.

**Universal data steps**

1. **Build and stress-test the ingestion pipeline on full data** — End-to-end: source → raw storage → processed → model-ready. Test on a sample first, then on the full dataset. Measure: total load time, error rate, data completeness, row counts per source. Set up automated daily/weekly pipeline runs before Phase 4 begins.
   - *Why:* A pipeline that "works on my laptop" failing on full data is discovered in Phase 7. Run the full pipeline in Phase 3 — fail fast while changes are cheap.

2. **Define and implement the split strategy — then lock the test set** — Separate train / validation / test sets. The test set is locked immediately after creation — never touched until final Phase 6 evaluation. Prevent leakage: time-series data must split on time (never random). Stratify on the target variable for classification tasks. Document: split ratios, date boundaries, stratification logic.
   - *Why:* Data leakage produces metrics that look great in development and collapse in production. The split strategy is the first line of defense against this.

3. **Write the data validation suite** — Using Pandera, Great Expectations, or custom assertions: validate schema, types, null rates, value ranges, referential integrity. Run validation automatically in the ingestion pipeline. Fail loudly with actionable error messages on violations. Log all violations to a data quality dashboard.
   - *Why:* Silent data quality issues are the hardest production bugs to diagnose. Explicit validation converts them into loud, actionable errors caught at the ingestion boundary.

4. **Build the evaluation harness — the most critical step in this phase** — Create src/evals/eval.py that scores every model/prompt against the locked test set. For ML/CV: load test set → run model → compute all metrics → generate HTML report. For Gen AI: load golden Q&A pairs → run full pipeline → compute RAGAS + LLM-judge + BERTScore → output report. Run it now with a naive baseline — confirm it works before Phase 4 starts.
   - *Why:* Eval built before modelling is honest. Eval built after modelling may have been unconsciously shaped by what the model learned to do well.

5. **Write the data quality and lineage report** — Document: every data source (system, owner, access method, SLA), quality issues found (nulls, outliers, duplicates, inconsistencies), cleaning decisions made (imputation choices, rows removed and why), assumptions made, open questions with owners. This is the permanent audit trail for the dataset version used in this project.
   - *Why:* 6 months later: "where does this feature come from?" Without lineage documentation, nobody knows — including the engineer who built it.

## Domain Split

#### COMPUTER VISION — Dataset Audit

- **Image quality audit** — Resolution histogram (flag below target training size), blur detection via Laplacian variance (flag <100), overexposure scan (mean pixel >240), JPEG corruption check. Remove or quarantine low-quality images before annotation begins.
- **Class distribution and imbalance analysis** — Count images AND instances per class. If most populated class is >10× least: plan oversampling rare class, synthetic augmentation (diffusion models), or tiered confidence thresholds per class in post-processing.
- **Annotation QA — inter-annotator agreement** — IoU between annotators on shared 200-image test set. Cohen's κ target ≥0.75. Below 0.6: label definitions are ambiguous — hold a calibration session before labelling the rest. Conflicting annotations need an adjudication process with a tie-breaker annotator.
- **Augmentation pipeline design** — Albumentations: HorizontalFlip(0.5), RandomCrop (train only), ColorJitter, GaussianNoise, Normalize(μ,σ computed from dataset). Visualise 5 augmented samples per class before training. Never skip visual QA of augmentations — subtle errors compound during training.
- **Stratified split by class AND source** — Ensure all classes appear in train/val/test. If images come from multiple cameras/locations/acquisition dates, stratify by source too. Prevents model from learning camera characteristics instead of the actual task.

## Mistakes

- **Building eval set AFTER modelling [all domains]** — You've unconsciously built toward the eval data. Results look better than reality will be. Fix: eval set is built and locked in Phase 3. It is never modified or expanded after this point.
- **Skipping annotation QA [CV]** — Poor annotation is a hard ceiling on model performance that cannot be overcome with better architecture. Fix: inter-annotator agreement on 5% of annotations before labelling the rest. κ <0.6 → calibration session required.

## Claude Code

**CV — DATASET AUDIT + ANNOTATION QA + AUGMENTATIONS**

```text
# Share: dataset folder structure, task type (detection/classification/segmentation)

1. DATASET AUDITOR (src/data/audit.py)
   - Scan all images: resolution distribution, aspect ratios
   - Blur score (Laplacian variance) — flag < 100
   - Overexposure (mean pixel > 240), underexposure (< 15)
   - Missing annotations, class distribution + imbalance ratio

2. ANNOTATION QA (src/data/annotation_qa.py)
   - IoU between annotators on shared 200-image calibration set
   - Flag: boxes with area < 32px, boxes outside image bounds
   - Visualise 20 random samples with annotations, save to docs/

3. AUGMENTATION PIPELINE (src/data/augmentation.py — Albumentations)
   - Train: HorizontalFlip(0.5), RandomCrop, ColorJitter, GaussNoise, Normalize
   - Val/test: Resize + Normalize only (NO augmentation on val/test)
   - Compute dataset mean/std, save to configs/preprocessing.yaml
   - Visualise 5 augmented samples per class, save grid to docs/

4. SPLIT SCRIPT (src/data/split.py)
   - Stratified by class + by source/camera if multiple sources
   - 70% train / 15% val / 15% test
   - Output: YOLO format or COCO JSON annotation files per split

5. DATASET REPORT (docs/dataset_report.md)
   Images per split, instances per class, QA findings, imbalance analysis
```

## Deliverables

- [ ] 🔄 Ingestion Pipeline (full-data tested)
- [ ] ✂️ Train/Val/Test Split (test set LOCKED)
- [ ] 🛡️ Data Validation Suite (running in pipeline)
- [ ] 📊 Data Quality & Lineage Report
- [ ] 🧪 Eval Harness (built, baseline run confirmed)
- [ ] 🔵 CV: Image Quality Audit Report
- [ ] 🔵 CV: Annotation QA (κ score reported)
- [ ] 🔵 CV: Augmentation Pipeline (visually QA'd)
