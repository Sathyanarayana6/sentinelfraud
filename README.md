# SentinelFraud

An adversarially-tested fraud detection pipeline on AWS, where every model deployment is automatically red-teamed against OWASP ML/LLM Top 10 and MITRE ATLAS techniques before it can go live.

## Problem

Financial institutions deploy ML models for fraud detection at scale, but the security tooling around these models has not kept up. Most ML pipelines test for accuracy; very few test for adversarial robustness, prompt injection, model extraction, or data poisoning before pushing a model to production. The result is a class of production AI systems that pass every quality gate and fail every security one.

SentinelFraud treats adversarial testing as a deployment gate, not an afterthought — a fraud detection system on AWS whose models cannot ship until they survive a full red-team suite mapped to OWASP ML Top 10, OWASP LLM Top 10, and MITRE ATLAS.

## Status

Week 1 — ML engineering foundation.
- [x] Environment, IAM least-privilege user, encrypted S3 storage
- [x] Dataset (ULB Credit Card Fraud, 284k transactions) loaded from encrypted S3
- [x] Baseline logistic regression: 91.8% fraud recall, PR-AUC 0.719
- [ ] XGBoost model (in progress)
- [ ] Adversarial testing toolkit
- [ ] MLSecOps deployment pipeline


Week 2 — XGBoost + threshold tuning.
- [x] Environment, IAM least-privilege user, encrypted S3 storage
- [x] Dataset (ULB Credit Card Fraud, 284k transactions) loaded from encrypted S3
- [x] Baseline logistic regression: 91.8% recall, PR-AUC 0.719
- [x] XGBoost: PR-AUC 0.869, deliberate threshold tuning
- [ ] SageMaker deployment (next)
- [ ] Adversarial testing toolkit
- [ ] MLSecOps deployment pipeline

## Status

Week 3 — Live deployment on SageMaker.
- [x] Environment, IAM least-privilege user, encrypted S3 storage
- [x] Dataset (ULB Credit Card Fraud, 284k transactions) in encrypted S3
- [x] Baseline logistic regression: 91.8% recall, PR-AUC 0.719
- [x] XGBoost: PR-AUC 0.869, threshold tuned to 0.70
- [x] Terraform infra: customer-managed KMS key + least-privilege SageMaker role
- [x] Live SageMaker Serverless endpoint serving the model over HTTPS
- [ ] Adversarial testing toolkit (next)
- [ ] MLSecOps deployment pipeline

## Security controls demonstrated so far
- Dedicated IAM user (no root for daily work)
- S3 encryption at rest + all public access blocked
- $20 budget guardrail with alerts

## Tech
AWS (S3, IAM, Bedrock, SageMaker planned) · Python 3.12 · scikit-learn · Terraform (planned)

## Model decisions

**Model:** XGBoost (300 trees, depth 4, scale_pos_weight=577 to handle the 0.17% fraud rate).
Chosen over logistic regression: PR-AUC improved 0.719 → 0.869, and false alarms
at the default threshold dropped from 1,386 to 14 — a ~100x precision gain for a
small recall cost.

**Operating threshold: 0.70** (not the default 0.50). Rationale: prioritize
precision to minimize customer friction and analyst review cost. At 0.70 the model
catches 84% of fraud with only 10 false positives on the test set. Raising the
threshold further trades too much recall for marginal false-alarm reduction;
lowering it triples false alarms with no recall gain.

**Metric choice:** PR-AUC, not accuracy. With 99.83% legit transactions, a
"predict everything legit" model scores 99.83% accuracy while catching zero fraud.
Accuracy is meaningless here; PR-AUC and the precision/recall tradeoff are the
honest scoreboard.

## Deployment

The XGBoost model is served via a **SageMaker Serverless Inference** endpoint —
pay-per-request, no idle cost. Infrastructure is split deliberately:

- **Terraform** (`infra/`) defines the durable, declarative resources: a
  customer-managed KMS key (rotation enabled, CloudTrail-logged) and a
  least-privilege SageMaker execution role scoped to read only the model path
  in S3, decrypt with the project key, and write its own logs — nothing else.
- **boto3 scripts** (`scripts/`) handle the deploy/test/teardown lifecycle.
  Deployment creates the three SageMaker objects explicitly (Model →
  EndpointConfig → Endpoint).

**Engineering note:** the SageMaker Python SDK v3 deprecated the legacy
`XGBoostModel`/`Model`/`Predictor` classes, so deployment uses raw boto3 API
calls instead — version-independent and explicit. Training and serving are
version-matched (local XGBoost 3.0.5 ↔ SageMaker `3.0-5` container) to avoid
artifact-loading failures.