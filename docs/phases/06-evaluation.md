<!-- Generated from docs/workflow.html. Tick the deliverables in your PR when this phase closes. -->
# Phase 06 — Final Evaluation & Production Gate

*Phase 06 · Evaluation ★ — the gate before production*

Evaluate the champion on the locked test set exactly once. Every metric below documents whether the system meets the bar defined in Phase 1. Failing here means back to Phase 4 — not a deployment waiver.

## Steps

> One-time rule: The test set is evaluated exactly once in this phase. If results don't meet the bar, return to Phase 4 — you do not get to adjust the test set, cherry-pick a better model, or lower the threshold retroactively. Any of those actions invalidate the evaluation.

**Evaluation process steps**

1. **Run the evaluation harness on the locked test set** — Use src/evals/eval.py built in Phase 3. Load the registered champion from Phase 4. Run against test set. Compute all metrics — automated and human. Do not modify the eval code for this run. Log everything: code commit, data version, model version, timestamp, all metric values.
   - *Why:* Reproducibility matters. If you need to re-run this evaluation 6 months later, you must get the same numbers from the same inputs.

2. **Compare against Phase 1 thresholds** — For each metric: actual score vs threshold from Phase 1 Use Case Brief. Create a table: metric, threshold, actual, status (Pass/Fail). Every threshold must Pass. One Fail = return to Phase 4 with a diagnosis of why it failed.
   - *Why:* Thresholds were defined before data was seen. They represent real business requirements. They cannot be negotiated retroactively based on what the model achieved.

3. **Conduct human evaluation sessions** — Domain experts review a random sample of model outputs: 50–200 records for ML/CV, 100–300 outputs for Gen AI. Use Label Studio or Argilla for structured review. Score: correctness, quality, business appropriateness. Compute inter-annotator agreement among reviewers.
   - *Why:* Automated metrics can pass while human reviewers find the outputs unusable. Both must pass for production sign-off.

4. **Business impact validation** — Run the model on a retrospective dataset (real historical data with known outcomes). Simulate the business impact: how many additional cases would have been caught? What is the false positive cost? What is the net ROI? Present to the business owner for validation.
   - *Why:* Proving business impact with real historical data is far more compelling than abstract metrics. It also reveals whether the Phase 1 KPIs were realistic.

5. **Final go/no-go for production** — All automated metrics: Pass. Human evaluation scores: Pass. Business impact validated. Model Card reviewed. Testing sign-off from Phase 5 confirmed. Stakeholder sign-off collected. Deploy to staging first — not directly to production. Document the decision with names and date.
   - *Why:* The final go/no-go with named approvers creates accountability. If a production incident occurs, the accountability trail exists.

## Metric Tables


**🤖 Automated Metrics**

- **mAP@0.5 and mAP@0.5:0.95 (detection)** — Mean Average Precision. @0.5 = IoU threshold 0.5 (lenient). @0.5:0.95 = COCO standard, IoU 0.5 to 0.95 in 0.05 steps (strict). Report both. *mAP@0.5 ≥0.75 (production). mAP@0.5:0.95 ≥0.50 (COCO standard). Adjust per domain.*
- **Top-1 / Top-5 Accuracy (classification)** — Top-1: correct class is #1 prediction. Top-5: correct class in top 5 predictions. For medical or safety applications, Top-1 is binding. For UX recommendations, Top-5 is often sufficient. *Top-1 ≥0.90 for high-stakes. Top-5 ≥0.98 for recommendation systems.*
- **Precision@Recall / F1 per class** — Precision at target recall point (set from business cost model). F1 per class identifies which classes are weak — overall F1 can mask poor per-class performance. *Precision ≥0.85 at Recall=0.80. Per-class F1 minimum ≥0.70. Classes below → investigate.*
- **mIoU (segmentation)** — Mean Intersection over Union across all classes. Pixel-level accuracy for semantic segmentation. Per-class IoU reported separately. *mIoU ≥0.75 for production segmentation. Per-class IoU minimum ≥0.65.*
- **Inference Latency FPS / ms** — Frames per second (real-time use cases) or ms per image (batch). Measured on actual deployment hardware, not development machine. Report: p50, p95, p99. *Must meet TRD SLA. Real-time video: ≥30 FPS. Interactive: <200ms. Batch: throughput target.*
- **Model Size + FLOPs** — MB for edge deployment constraint. FLOPs (floating point operations) per inference for efficiency comparison. Measure ONNX/TensorRT export, not PyTorch training checkpoint. *Must fit within deployment target. Edge: <50MB typical. Cloud: typically unconstrained.*

**👤 Human Review Metrics**

- **Visual Failure Review** — Domain experts review all failure categories: false positives (what triggers the model incorrectly) and false negatives (what the model misses). Classify by root cause. Prioritise top-3 failure categories for documentation. *All failure categories classified. Top-3 root causes documented with example images.*
- **Edge Case Coverage** — Verify that all 5+ edge case categories tested in Phase 5 are documented in the Model Card. For each: what the model does, whether it's acceptable, any mitigation in place. *≥5 edge case types documented. Behaviour defined for all.*
- **Annotation Quality Agreement** — Compare model predictions against independently re-annotated subset of test data (not the original annotations). Measures whether model is learning the true underlying task or annotator-specific patterns. *Cohen's κ ≥0.75 between model predictions and independent re-annotation.*
- **Operational Readiness Review** — End-users (who will actually use the system daily) test the integration in a staging environment. Rate: usability, trustworthiness, decision support quality. *User acceptance score ≥4/5 average. Required before production deployment approval.*

## Production Gate

> Production gate checklist: All items below must be checked before deployment to production. Any unchecked item requires written justification and named approval from the business owner and technical lead.

**Universal gate — all domains**

- [ ] All automated metrics meet or exceed Phase 1 thresholds on the locked test set
- [ ] Human evaluation completed with ≥100 samples reviewed by domain experts
- [ ] Business impact validated on retrospective historical data
- [ ] Phase 5 test suite passing (unit, integration, load, safety)
- [ ] Model Card written and reviewed by business owner and compliance
- [ ] Staging deployment tested — not deploying directly to production

**CV-specific gate**

- [ ] Per-class F1 ≥0.70 minimum — no class with F1 <0.70 without documented justification
- [ ] Latency validated on production hardware: p99 within TRD SLA

## Claude Code

**CV — FINAL EVALUATION ON LOCKED TEST SET**

```text
# Share: champion model export, test set path, metric thresholds, target hardware

Build src/evals/final_eval.py:
1. Load the champion ONNX/TensorRT export and the locked test set
2. Metrics for the task: mAP@0.5, mAP@0.5:0.95, Top-1, mIoU, per-class precision/recall/F1
3. Latency p50/p95/p99 on the target hardware, model size
4. Failure gallery: worst false positives and false negatives per class
5. docs/evaluation_report.html with metric | threshold | actual | Pass/Fail
```

## Deliverables

- [ ] 📊 Evaluation Report HTML (all metrics)
- [ ] 📋 Gate Checklist (all items checked)
- [ ] 👤 Human Evaluation Results
- [ ] 💼 Business Impact Validation
- [ ] ✅ Production Go/No-Go (named sign-off)
- [ ] 🔵 CV: Per-Class Metrics (all ≥0.70)
- [ ] 🔵 CV: Production Hardware Latency Validation
