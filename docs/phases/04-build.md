<!-- Generated from docs/workflow.html. Tick the deliverables in your PR when this phase closes. -->
# Phase 04 — Build, Modelling & Experimentation

*Phase 04 · Build — maximum domain divergence*

Log everything. Start with the dumbest baseline. Build complexity only when simpler approaches fail. Register the champion model before Phase 5.

## Steps

> Build in one branch per phase per experiment. Use the eval harness built in Phase 3 to score every experiment — not intuition. The champion model is the one with the best validated metric on the validation set. Never evaluate on the test set during this phase.

**Universal build steps**

1. **Log every experiment from the first one** — Every training run, prompt test, or architecture experiment gets logged: code commit hash, data version, hyperparameters, all metrics, training time, model size. No exceptions. Name experiments descriptively: "lgbm-v1-no-leakage-fix" not "experiment_47".
   - *Why:* The best model is often experiment #12. Without tracking you cannot reproduce it, compare it, or explain it to stakeholders.

2. **Start with the naive baseline — always** — For ML: DummyClassifier first. For CV: pre-trained model with no fine-tuning (zero-shot). For Gen AI: simplest possible prompt with no examples. Score it against the eval harness. This is experiment #1. Every subsequent experiment must beat it or be discarded.
   - *Why:* Starting with complexity means you'll never know if the complexity was necessary. The baseline sets the floor every experiment must beat.

3. **Optimise for business-aligned metrics only** — Use the business metric from Phase 1 as the primary optimisation target. If accuracy alone doesn't capture business value (e.g. false negatives cost 10× more than false positives), build a custom loss or decision threshold. Never optimise for a metric stakeholders can't explain.
   - *Why:* Optimising the wrong metric is the most common way to build a technically impressive model that fails in production.

4. **Register the champion model with all artifacts** — When a model/prompt beats the current best on the validation set, register it immediately: model weights, preprocessing config, feature list, eval scores, experiment metadata, training data version. The champion is what moves to Phase 5 — not "the latest version".
   - *Why:* Without a registered champion, Phase 5 testing is done on an ambiguous target. "Which version did we test?" is a question that should never arise.

## Domain Split

#### COMPUTER VISION — Training Strategy

- **Fine-tune pretrained backbone** — Load COCO/ImageNet pretrained weights. Freeze backbone initially, train classifier/head for 10 epochs. Unfreeze top backbone layers. Full fine-tune at lower LR (1e-4 to 1e-5). Use cosine annealing LR schedule. Monitor val loss for early stopping.
- **Training with augmentation + mixed precision** — Use the Albumentations pipeline from Phase 3. Train with torch.cuda.amp (FP16 mixed precision) — 2× memory reduction, 1.5–2× speed. Gradient clipping (max_norm=1.0) for stability. Log: loss/epoch, mAP/epoch, GPU utilisation.
- **Per-class performance analysis** — After each major experiment: plot confusion matrix, compute precision/recall per class. Classes with F1 <0.6: investigate — insufficient training data, annotation errors, or inherently ambiguous class definition. Fix the root cause, not the metric.
- **Test-Time Augmentation (TTA)** — At inference: run predictions on N augmented versions of each image (flip, scale, rotate), then ensemble results. Typically +1–3% mAP for free. Only worthwhile if latency budget allows — profile first.
- **ONNX export + latency benchmark** — Export champion to ONNX immediately after selection. Benchmark: original PyTorch vs ONNX vs TensorRT on target hardware. Compare accuracy (should be identical) and latency. This is the model that goes to Phase 5 testing.

## Mistakes

- **Skipping the naive baseline [all domains]** — Teams jump to XGBoost or fine-tuning without establishing a floor. Fix: experiment #1 is always the simplest possible approach. Every subsequent experiment must beat it. This creates discipline and prevents premature complexity.
- **Evaluating on the test set during experimentation [all domains]** — Once the test set is "peeked" at, it can no longer serve as an honest final evaluation. Fix: the test set is touched exactly once — in Phase 6 final evaluation. All experimentation uses the validation set only.
- **Training from scratch when fine-tuning would work [CV]** — Training from scratch needs 100K+ images and months of compute. Most teams don't have this. Fix: always start with a pretrained backbone. From-scratch training requires explicit justification with data volume to support it.

## Claude Code

**CV — TRAINING SCRIPT + ONNX EXPORT + LATENCY BENCHMARK**

```text
# Share: task type, backbone choice, target latency, GPU type

Build src/models/train.py — complete CV training pipeline:

1. MODEL SETUP
   - Load pretrained backbone (ultralytics or timm)
   - Freeze backbone layers initially
   - Configure training: AdamW, cosine LR schedule, mixed precision

2. TRAINING LOOP
   - Phase 1 (10 epochs): head only (backbone frozen), LR=1e-3
   - Phase 2 (full fine-tune): all layers, LR=1e-4 to 1e-5
   - EarlyStopping: monitor val_mAP, patience=10
   - W&B logging: loss, mAP@0.5, mAP@0.5:0.95, per-class F1 per epoch

3. POST-TRAINING ANALYSIS
   - Per-class confusion matrix on val set
   - Visualise 20 worst predictions with ground truth overlay
   - Flag classes with F1 < 0.6 for investigation

4. ONNX EXPORT + BENCHMARK
   - Export to runs/champion/model.onnx
   - Benchmark: 100 inference runs on val set
   - Report: PyTorch vs ONNX latency (p50, p95, p99), accuracy delta
   - If TensorRT: export and benchmark separately

5. W&B LOGGING
   - Config: all hyperparameters + backbone + data version
   - Artifacts: model.onnx, confusion_matrix.png, training_curves.png
```

## Deliverables

- [ ] 📊 Experiment Log (all experiments tracked)
- [ ] 🏆 Champion Model/Prompt Registered
- [ ] 📈 Validation Metrics (val set only, test set untouched)
- [ ] 📋 Experiment Summary Report
- [ ] 🔵 CV: Training Curves + Per-Class Analysis
- [ ] 🔵 CV: ONNX Export + Latency Benchmark Report
