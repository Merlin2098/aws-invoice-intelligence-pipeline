# Infrastructure

This directory is the executable Terraform entrypoint for the AWS MVP document
pipeline. It is the only environment and uses the focused modules under
`infra/modules/`. State is stored in `infra/terraform.tfstate`.

This stack used to live in `infra/envs/dev`; historical plans under `docs/` and
`specs/` may still mention that path.

## What it provisions

- Artifact bucket for Lambda packages
- Data lake bucket with canonical prefixes:
  - `raw/`
  - `bronze/textract-json/`
  - `silver/valid/`
  - `silver/rejected/`
  - `gold/documents/`
  - `errors/`
- Raw-dispatch Lambda triggered by S3 uploads
- Validate-input Lambda used by Step Functions
- Process-document Lambda that calls Textract and writes bronze/silver outputs
- Publish-metrics Lambda for CloudWatch metrics
- Step Functions state machine with logging
- Textract and Bedrock IAM policies attached to the processing role

## Trigger flow

1. Upload a document to `s3://<data-lake-bucket>/raw/run_id=<run_id>/<file>`
2. S3 invokes the raw-dispatch Lambda
3. The dispatcher starts the Step Functions state machine
4. Step Functions validates input, processes the document with Textract, writes
   bronze and silver outputs, and publishes metrics

For the full end-to-end checklist (Lambda packaging, artifact upload order,
and frontend deploy) see
[docs/deployment_guide.md](../docs/deployment_guide.md). For safely
tearing the environment down, see
[docs/destruction_guide.md](../docs/destruction_guide.md).

## Suggested workflow

```powershell
.\.venv\Scripts\python.exe scripts\package.py --package-manager uv
terraform -chdir=infra init -backend=false
terraform -chdir=infra validate
terraform -chdir=infra plan -var-file=terraform.tfvars.example
```

After packaging, upload the generated bundle to the artifact bucket key
defined by `lambda_package_s3_key` before running `terraform apply`.

Example upload once the artifact bucket exists:

```powershell
aws s3 cp artifacts/lambda/control_plane_bundle.zip s3://<artifact-bucket>/artifacts/lambda/control_plane_bundle.zip
```

Copy `backend.tf.example` to `backend.tf` to keep Terraform state in a local,
gitignored `terraform.tfstate`. Back that file up: it is the only copy.

Do not run `terraform apply` without explicit approval.
