# Deployment Sequence

Complete ordered flow to deploy the invoice pipeline to AWS from PowerShell at the repository root.

## Phase 0 — Local state (one-time, run once per machine)

Terraform state is stored in `infra/terraform.tfstate`. No state bucket
is needed.

```powershell
Copy-Item infra\backend.tf.example infra\backend.tf
```

> **Note:** the state file is gitignored and exists only on this machine. Back it
> up after every apply.

---

## Phase 1 — Normal Deployment

### Step 1 — Load AWS Credentials

```powershell
Get-Content infra\env\.env.credentials | ForEach-Object {
  if ($_ -match "^\s*#" -or $_ -match "^\s*$") { return }
  $name, $value = $_ -split "=", 2
  [Environment]::SetEnvironmentVariable($name.Trim(), $value.Trim(), "Process")
}
```

### Step 2 — Generate the Lambda Bundle

```powershell
make package
```

Verify the artifact was created:

```powershell
Get-Item artifacts\lambda\control_plane_bundle.zip
```

### Step 3 — Initialize Terraform with the local backend

```powershell
terraform -chdir=infra init
```

If this machine was still using the S3 backend, run `init -migrate-state` instead
and answer `yes`. Do not use `init -reconfigure`: it drops the existing state.

### Step 4 — Create the Artifact Bucket First

```powershell
terraform -chdir=infra plan -var-file="terraform.tfvars" -target="module.artifact_bucket" -out="tfplan-artifact"
terraform -chdir=infra apply "tfplan-artifact"
```

### Step 5 — Upload the Bundle to S3

```powershell
$bucket = terraform -chdir=infra output -raw artifact_bucket_name
aws s3 cp artifacts/lambda/control_plane_bundle.zip s3://$bucket/artifacts/lambda/control_plane_bundle.zip
```

### Step 6 — Plan and Apply the Full Stack

```powershell
terraform -chdir=infra plan -var-file="terraform.tfvars" -out="tfplan"
terraform -chdir=infra apply "tfplan"
```

### Step 7 — Inspect Outputs and Trigger the Pipeline

```powershell
terraform -chdir=infra output
```

```powershell
$lake = terraform -chdir=infra output -raw data_lake_bucket_name
aws s3 cp .\data\raw\0000089370.tif s3://$lake/raw/run_id=run-001/0000089370.tif
```

---

## Why this order matters

The Lambda functions reference a ZIP file that must exist in the artifact bucket
before AWS can create them. Running a full apply without the bucket and the
uploaded ZIP first causes `NoSuchKey` errors. The correct dependency chain is:

1. Local backend is configured (Phase 0)
2. Artifact bucket exists
3. ZIP is uploaded to that bucket
4. Full stack apply creates the Lambda functions
