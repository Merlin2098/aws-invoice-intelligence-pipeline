# Invoice Intelligence Pipeline

**Ask questions about your supplier invoices instead of typing them into a spreadsheet.**

Finance teams in small companies receive supplier invoices as PDFs and scans.
Someone has to open each one and copy the supplier, date and total by hand
before anyone can answer "how much did we spend, and with whom?"

With this project they upload the files to a web page, follow their progress,
and ask in plain English. Each answer shows the data and the SQL behind it.

![Three steps in the web app: upload five supplier invoices, follow their status until they are ready, and ask who the top three suppliers are](docs/images/demo.gif)

*Real interface with invented sample data. For recordings of the system running
on AWS, see [Recordings](#recordings).*

## How It Works

| 1. Upload | 2. Follow | 3. Ask |
|---|---|---|
| [![Upload page with five PDF invoices uploaded](docs/images/app-upload.png)](docs/images/app-upload.png) | [![History page showing the status of each invoice](docs/images/app-history.png)](docs/images/app-history.png) | [![Chat page with a question, its answer, a results table and the SQL used](docs/images/app-chat.png)](docs/images/app-chat.png) |
| Drop PDF or TIFF invoices, up to 20 MB each. | See which invoices are being processed, which failed, and which are ready to query. | Ask a question and get a written answer, the matching rows and the SQL that produced them. |

### From an invoice to an answer

The system reads this invoice:

<img src="docs/images/sample-invoice.png" alt="Sample invoice INV-2042 from Bluefield Logistics, dated August 5, 2026, for a total of 4,310.00 US dollars" width="420">

It turns it into a row that can be queried:

| invoice_id | invoice_date | supplier_name | currency | total_amount |
|---|---|---|---|---|
| INV-2042 | 2026-08-05 | Bluefield Logistics | USD | 4310.00 |

With that row and those of four other sample invoices, the user can ask:

> **Who are our top 3 suppliers by total spend?**
>
> Bluefield Logistics is the largest supplier at $8,185.40 across 2 invoices,
> followed by Summit IT Services at $6,950.00 and Harbor Paper Co. at $1,284.50.

Other questions it is built for: "How much did we spend in total?" and "Show me
invoices from the last month."

### Recordings

These show the deployed system on AWS, using scanned invoices from the 1980s
(see [Sample Data](#sample-data)). Some scans are hard to read, so treat the
amounts on screen as test output.

- [Uploading invoices and following their status (MP4, 38 s)](docs/video/invoice%20pipeline_demo.mp4)
- [Asking questions in the chat (MP4, 99 s)](docs/video/invoice%20pipeline_demo2.mp4)

## Project Status

This is a working MVP, not a hosted product. The full cycle, from upload to
chat answer, was deployed and validated on AWS in 2026. That environment has
since been removed, so there is no live demo. You can
[deploy it](#getting-started) in your own AWS account.

Read [Limitations](#limitations) before using it with real invoices: among other
things, the web app has no login.

## Architecture

![Invoice Pipeline Architecture](docs/resources/architecture_diagram.png)

1. The browser uploads each file directly to S3 through a presigned URL.
2. SQS queues the file and Step Functions runs the processing steps.
3. Textract reads the document. If the supplier, date or currency is missing,
   Claude Haiku 4.5 on Bedrock completes the fields from the extracted text.
4. The result is checked against quality rules and stored as Parquet.
5. In the chat, Amazon Nova Micro turns the question into SQL. A validator checks
   the SQL, Athena runs it, and the model writes the answer.

The web app is a React + Vite site on S3 and CloudFront, protected by WAF rate
limits. All infrastructure is defined in Terraform.

<details>
<summary>Show technical diagram</summary>

![Technical architecture: the web portal uploads invoices to S3; SQS and Step Functions orchestrate Textract and Bedrock; results land in a layered S3 data lake queried with Athena through a validated chat endpoint](docs/resources/architecture_overview.png)

Generated from
[`architecture_overview.dot`](docs/resources/architecture_overview.dot). For
edge-by-edge detail see [`architecture.dot`](docs/resources/architecture.dot),
and for Mermaid diagrams see [`diagram.md`](docs/resources/diagram.md).

</details>

<details>
<summary>Show API endpoints and data lake layers</summary>

| Endpoint | Purpose |
|---|---|
| `POST /uploads` | Returns a presigned S3 URL for the upload |
| `GET /invoices` | Paginated list of invoices and their status |
| `GET /invoices/{id}/status` | Status of one invoice |
| `POST /chat` | Question → validated SQL → Athena → written answer |

| S3 prefix | Contents |
|---|---|
| `raw/` | Source documents |
| `bronze/textract-json/` | Raw Textract output and extraction metadata |
| `silver/valid/`, `silver/rejected/` | Normalized documents, split by quality and business rules |
| `errors/` | Technical failures |
| `gold/documents/batch_id=<batch_id>/` | Parquet snapshots queried by Athena |
| `gold/manifests/batch_id=<batch_id>/` | Batch manifests, kept outside the table prefix |
| `status/` | Status of each document: `Uploaded → Processing → Consolidating → Completed \| Failed` |

</details>

## Design Decisions

Each decision below was a trade-off made under the constraints of a
single-maintainer, low-budget, fully serverless project.

| Decision | Why | What it costs |
|---|---|---|
| Textract does OCR; the LLM only normalizes text ([SPEC-006](specs/SPEC-006-ocr-llm-separation.md)) | Separates deterministic extraction from probabilistic interpretation; the raw Textract JSON in `bronze/` shows whether a bad field came from reading or from interpretation | Two services to integrate and pay for |
| OCR and LLM run as separate Lambda steps in Step Functions | A Bedrock failure never re-pays for OCR; each step has its own least-privilege IAM role (the OCR role cannot call Bedrock and vice versa) | More Lambdas, roles and Terraform modules |
| SQS buffer with DLQ and an idempotency guard in front of Step Functions | Bounded concurrency for Textract/Bedrock; failed messages are kept, not lost | One more hop; the idempotency `HeadObject` check needs `s3:ListBucket` on the prefix, otherwise S3 returns `403` instead of `404` for missing keys ([AWS docs](https://docs.aws.amazon.com/AmazonS3/latest/API/API_HeadObject.html)) |
| Models chosen by measurement ([report](docs/model_comparison_report.md)) | Neither call uses vision or tools, so cheaper models were viable if accuracy held on the real prompt and validator | A small, hand-labelled evaluation set to maintain |
| LLM-generated SQL always passes an allow-list validator ([code](src/analytics/sql_validator.py)) | Free-text questions become SQL against the lake; the validator, an IAM role that can only read Gold (plus write Athena results) and an Athena per-query scan cutoff (100 MB) bound the blast radius | Rigid: new Gold columns must be registered, and some legitimate questions are refused |

## Accuracy And Cost

Both Bedrock call sites originally used Claude Sonnet 4.5. A small evaluation
harness ([`tests/model_comparison/`](tests/model_comparison/)) ran the
production prompts against hand-labelled cases (September 2026, on-demand list
prices, single run per case):

| Call site | Model | Accuracy | Avg cost / call | Avg latency |
|---|---|---|---|---|
| Invoice normalization (8 invoices × 5 fields) | Claude Sonnet 4.5 | 39/40 fields | $0.004905 | 4,283 ms |
| | **Claude Haiku 4.5** (chosen) | **40/40 fields** | $0.001630 | 1,922 ms |
| | Amazon Nova Lite | 38/40 fields | $0.000061 | 812 ms |
| Question → SQL (8 questions, validator-passing) | Claude Sonnet 4.5 | 8/8 | $0.005061 | 2,161 ms |
| | **Amazon Nova Micro** (chosen) | **8/8** | $0.000052 | 502 ms |

With eight cases per task this shows the cheaper models are not clearly worse
for these prompts; it does not show they are equivalent on production-scale
variety. Methodology, misses and prompt fixes are in the
[full report](docs/model_comparison_report.md).

- **Measured LLM cost:** about USD 1.63 per 1,000 invoices sent to the model and
  USD 0.52 per 10,000 generated SQL queries. Invoices that Textract reads
  completely skip the model; the written chat answer is a second call that is not
  included.
- **Not measured:** total monthly cost. Textract `AnalyzeExpense` is billed per
  page; check current [Textract pricing](https://aws.amazon.com/textract/pricing/)
  before running large batches.
- **Guardrail:** Terraform provisions an AWS Budget of USD 20/month
  ([`budget.tf`](infra/budget.tf)).

## Getting Started

You need Python 3.11+, [`uv`](https://docs.astral.sh/uv/), `make`, Node.js with
npm, Terraform 1.10+ and an AWS account. Deploying creates paid AWS resources.

```powershell
make init       # install dependencies
make lint       # check the code
make package    # build artifacts/lambda/control_plane_bundle.zip
```

Validate the infrastructure without touching AWS:

```powershell
terraform -chdir=infra init -backend=false
terraform -chdir=infra validate
```

To deploy, follow the [deployment guide](docs/deployment_guide.md), and review
the plan before applying it. Terraform state is local and gitignored, so keep
your own backup of `infra/terraform.tfstate`.

To remove everything, read the [destruction guide](docs/destruction_guide.md)
first: `terraform destroy` also deletes all pipeline data, because the buckets
use `force_destroy = true`.

On restricted Windows environments, see
[`docs/windows_setup/`](docs/windows_setup/).

<details>
<summary>Use the deployed pipeline from the command line</summary>

Process a document without the web app:

```powershell
$lake = terraform -chdir=infra output -raw data_lake_bucket_name
aws s3 cp .\data\raw\0000089370.tif s3://$lake/raw/run_id=run-001/0000089370.tif
```

Query the results with the [analytics CLI](src/analytics/):

```powershell
$env:ATHENA_OUTPUT_LOCATION = "s3://$lake/athena-results/"
$env:BEDROCK_MODEL_ID = "amazon.nova-micro-v1:0"

python -m src.analytics.cli repair-partitions
python -m src.analytics.cli sql "SELECT vendor_name, COUNT(document_id) AS docs FROM gold_documents GROUP BY vendor_name"
python -m src.analytics.cli ask "How many accepted invoices per vendor in the latest batch?"
```

Use CloudWatch Logs, the Step Functions execution history and the S3 prefixes to
inspect each step.

</details>

## Repository Structure

```text
docs/               Guides, reports, diagrams, screenshots and recordings
frontend/           React + Vite web app (upload, history, chat)
infra/              Terraform: single environment, local state
infra/modules/      Reusable Terraform modules
scripts/            Packaging, lint and Windows helpers
specs/              Data contracts, quality rules, metrics, prompts and design specs
src/                Python pipeline, Lambda handlers and analytics code
tests/              AWS smoke tests, Terraform checks and model evaluation
```

Design records are in [`specs/`](specs/), including the
[data contracts](specs/contracts/), [quality rules](specs/quality/) and
[metrics](specs/metrics/pipeline_metrics.yaml).

## Limitations

- The web app and API have no user login. Add authentication before using real
  invoices.
- Questions can cover supplier, date, currency and total. Subtotal and tax are
  empty in the queryable data, and line items are not extracted.
- Extracted values can be wrong, especially on poor scans, and there is no
  screen to correct them.
- Rejected or failed documents cannot yet be reprocessed selectively.
- Model evaluation uses 8 hand-labelled cases per task and one run per case.
- The largest load test so far was a 40-document smoke run.
- Single `dev` environment; no staging or production promotion yet.

## Roadmap

- Selective reprocessing for failed or rejected documents.
- Widen the model evaluation set beyond 8 cases per task.
- Harden CloudWatch alarms, Lambda retries, and DLQ alerting.
- Environment promotion beyond dev (staging, production stacks).
- Optional: QuickSight or BI tool integration in direct-query mode over Athena.

## Sample Data

The GIF, the screenshots and the example invoice use invented companies and
amounts.

The invoices used for development, testing and the recordings are scanned TIF
images from the *invoice* class of the
[RVL-CDIP dataset](https://adamharley.com/rvl-cdip/) (A. W. Harley, A. Ufkes,
K. G. Derpanis, *Evaluation of Deep Convolutional Nets for Document Image
Classification and Retrieval*, ICDAR 2015), downloaded from a Kaggle mirror.
They are 1980s business documents from the public Legacy Tobacco Documents
Library. The image files are not redistributed here: `data/` is git-ignored.

## License

This project is licensed under the MIT License. See [`LICENSE`](LICENSE).
