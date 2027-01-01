```text
invoice_pipeline/
|-- .claude/
|   `-- settings.json
|-- artifacts/
|   `-- lambda/
|-- docs/
|   |-- cloud run/
|   |   |-- aws_pipeline_execution_results.md
|   |   |-- deployment_sequence.md
|   |   |-- lambda_bundle_generation.md
|   |   |-- lambda_code_update_fix.md
|   |   |-- post_bundle_deployment_steps.md
|   |   `-- smoke_test_40_diagnostico.md
|   |-- design/
|   |   `-- DESIGN.md
|   |-- resources/
|   |   |-- architecture.dot
|   |   |-- architecture_diagram.png
|   |   |-- diagram.md
|   |   |-- invoice-pipeline-architecture.html
|   |   `-- overview.md
|   |-- video/
|   |   |-- invoice pipeline_demo.mp4
|   |   `-- invoice pipeline_demo2.mp4
|   |-- windows_setup/
|   |   |-- make_cheatlist.md
|   |   |-- make_install.md
|   |   `-- uv_install.md
|   |-- chat_agent_scope_design.md
|   |-- deployment_guide.md
|   |-- destruction_guide.md
|   |-- implementation_plan.md
|   `-- model_comparison_report.md
|-- frontend/
|   |-- icon/
|   |   |-- asistente-de-robot.png
|   |   `-- attribution.md
|   |-- public/
|   |-- src/
|   |   |-- api/
|   |   |   `-- client.js
|   |   |-- components/
|   |   |   |-- ChatPage.jsx
|   |   |   |-- HistoryPage.jsx
|   |   |   |-- HomePage.jsx
|   |   |   `-- UploadPage.jsx
|   |   |-- hooks/
|   |   |-- App.css
|   |   |-- App.jsx
|   |   |-- index.css
|   |   `-- main.jsx
|   |-- index.html
|   |-- package-lock.json
|   |-- package.json
|   `-- vite.config.js
|-- infra/
|   |-- bootstrap/
|   |   |-- .terraform.lock.hcl
|   |   |-- main.tf
|   |   |-- outputs.tf
|   |   `-- variables.tf
|   |-- env/
|   |-- modules/
|   |   |-- bedrock_permissions/
|   |   |   |-- main.tf
|   |   |   |-- outputs.tf
|   |   |   |-- README.md
|   |   |   `-- variables.tf
|   |   |-- cloudwatch_log_group/
|   |   |   |-- main.tf
|   |   |   |-- outputs.tf
|   |   |   |-- README.md
|   |   |   `-- variables.tf
|   |   |-- iam_role/
|   |   |   |-- main.tf
|   |   |   |-- outputs.tf
|   |   |   |-- README.md
|   |   |   `-- variables.tf
|   |   |-- lambda_function/
|   |   |   |-- main.tf
|   |   |   |-- outputs.tf
|   |   |   |-- README.md
|   |   |   `-- variables.tf
|   |   |-- s3_bucket/
|   |   |   |-- main.tf
|   |   |   |-- outputs.tf
|   |   |   |-- README.md
|   |   |   `-- variables.tf
|   |   |-- sqs_queue/
|   |   |   |-- main.tf
|   |   |   |-- outputs.tf
|   |   |   `-- variables.tf
|   |   |-- step_function/
|   |   |   |-- main.tf
|   |   |   |-- outputs.tf
|   |   |   |-- README.md
|   |   |   `-- variables.tf
|   |   `-- textract_permissions/
|   |       |-- main.tf
|   |       |-- outputs.tf
|   |       |-- README.md
|   |       `-- variables.tf
|   |-- .terraform.lock.hcl
|   |-- analytics.tf
|   |-- backend.tf.example
|   |-- budget.tf
|   |-- chat_api.tf
|   |-- main.tf
|   |-- outputs.tf
|   |-- providers.tf
|   |-- README.md
|   |-- state_machine.asl.json
|   |-- terraform.tfvars.example
|   |-- variables.tf
|   |-- versions.lock.md
|   |-- web_api.tf
|   `-- web_portal.tf
|-- scripts/
|   |-- hooks/
|   |   |-- ai_refresh.py
|   |   `-- sync_dependencies.py
|   |-- quality/
|   |   |-- run_ruff_check.py
|   |   `-- run_ruff_format.py
|   |-- windows/
|   |   |-- run_make.ps1
|   |   |-- setup_env.ps1
|   |   `-- update_venv.ps1
|   |-- generate_treemap.py
|   |-- package.py
|   |-- run_pip_init.py
|   |-- run_uv_sync.py
|   `-- stress_pipeline.py
|-- specs/
|   |-- acceptance/
|   |   `-- aws_mvp_acceptance_criteria.md
|   |-- contracts/
|   |   |-- bronze_textract.schema.yaml
|   |   |-- gold_documents.schema.yaml
|   |   |-- gold_invoice_summary.schema.yaml
|   |   `-- silver_document.schema.yaml
|   |-- metrics/
|   |   `-- pipeline_metrics.yaml
|   |-- product/
|   |   |-- MVP2-definition.md
|   |   |-- SPEC-010-web.md
|   |   |-- SPEC-011-conversational-analythics.md
|   |   |-- SPEC-012-semantic-analythics.md
|   |   `-- SPEC-013-converational-agent.md
|   |-- prompts/
|   |   |-- bedrock_analytics_sql_prompt.md
|   |   |-- bedrock_normalization_prompt.md
|   |   |-- ejecutar_hoy.md
|   |   `-- implementation_plan_spec004_005_006.md
|   |-- quality/
|   |   |-- bronze_to_silver_rules.yaml
|   |   `-- gold_quality_rules.yaml
|   |-- technical/
|   |   |-- SPEC-014-remote-backend.md
|   |   |-- SPEC-015-api-contracts.md
|   |   `-- SPEC-016-automated-gold.md
|   |-- SPEC-004-runtime-iam-validation.md
|   |-- SPEC-005-structured-logging.md
|   |-- SPEC-006-ocr-llm-separation.md
|   |-- SPEC-007-terraform-remote-state.md
|   `-- SPEC-008-analythic-layer.md
|-- src/
|   |-- analytics/
|   |   |-- __init__.py
|   |   |-- athena_client.py
|   |   |-- bedrock_sql.py
|   |   |-- cli.py
|   |   |-- schema_registry.py
|   |   `-- sql_validator.py
|   |-- aws/
|   |   |-- glue_jobs/
|   |   |   |-- __init__.py
|   |   |   |-- consolidate_gold.py
|   |   |   `-- normalize_documents.py
|   |   |-- lambda_handlers/
|   |   |   |-- __init__.py
|   |   |   |-- chat_api.py
|   |   |   `-- control_plane.py
|   |   |-- __init__.py
|   |   |-- bedrock_client.py
|   |   `-- logging_utils.py
|   |-- config/
|   |   |-- __init__.py
|   |   |-- data_contract.yaml
|   |   |-- pipeline.yaml
|   |   `-- pipeline_config.py
|   |-- jobs/
|   |   |-- contracts/
|   |   |   `-- orders_curated.yaml
|   |   |-- sql/
|   |   |   `-- orders_curated.sql
|   |   |-- __init__.py
|   |   |-- example_job.py
|   |   `-- example_job_config.yaml
|   |-- pipeline/
|   |   |-- __init__.py
|   |   |-- aws_runtime.py
|   |   |-- bronze_pipeline.py
|   |   |-- gold_model.py
|   |   |-- llm_ollama.py
|   |   |-- ocr.py
|   |   |-- postprocess.py
|   |   |-- quality.py
|   |   |-- run_context.py
|   |   |-- silver_pipeline.py
|   |   `-- specs.py
|   |-- services/
|   |   |-- __init__.py
|   |   |-- llm_service.py
|   |   `-- ocr_service.py
|   |-- utils/
|   |   |-- __init__.py
|   |   `-- logging.py
|   `-- __init__.py
|-- tests/
|   |-- aws/
|   |   |-- chat_api_smoke.py
|   |   |-- e2e_pipeline_smoke.py
|   |   |-- gold_partition_registration_smoke.py
|   |   |-- pre_ui_smoke_suite.sh
|   |   |-- README.md
|   |   `-- upload_status_api_smoke.py
|   |-- model_comparison/
|   |   |-- cases/
|   |   |-- nlq_cases.json
|   |   |-- parser_cases.json
|   |   |-- README.md
|   |   |-- results_20260910_221156.json
|   |   |-- results_20260910_222503.json
|   |   |-- results_20260910_223658.json
|   |   `-- run_comparison.py
|   |-- terraform/
|   |   |-- step10_cleanup_orphaned_distribution.py
|   |   |-- step1_fmt_validate_init.sh
|   |   |-- step2_plan_apply_output.sh
|   |   |-- step2c_check_lock.sh
|   |   |-- step2d_lookup_remaining_ids.sh
|   |   |-- step3_destroy.sh
|   |   |-- step4_get_portal_url.sh
|   |   |-- step5_check_site_bucket.py
|   |   |-- step6_check_portal_access.py
|   |   |-- step7_test_raw_uploads.py
|   |   |-- step8_browser_upload_repro.py
|   |   `-- step9_test_chat_nlq.py
|   |-- check_terraform_cli_env.sh
|   |-- check_tfstate_bucket.sh
|   `-- README.md
|-- .gitattributes
|-- .pre-commit-config.yaml
|-- .template-profile
|-- AGENTS.md
|-- CLAUDE.md
|-- LICENSE
|-- Makefile
|-- pyproject.toml
|-- README.md
|-- requirements.chat.txt
|-- requirements.lambda.txt
|-- run_pipeline.py
`-- uv.lock
```
