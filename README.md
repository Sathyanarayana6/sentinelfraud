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

## Security controls demonstrated so far
- Dedicated IAM user (no root for daily work)
- S3 encryption at rest + all public access blocked
- $20 budget guardrail with alerts

## Tech
AWS (S3, IAM, Bedrock, SageMaker planned) · Python 3.12 · scikit-learn · Terraform (planned)