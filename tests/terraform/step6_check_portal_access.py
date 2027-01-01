#!/usr/bin/env python3
"""Diagnose why the static portal isn't loading via CloudFront.

Runs:
  1) aws s3 ls s3://<site-bucket>/ --recursive  (confirm uploaded objects)
  2) aws cloudfront get-distribution --id <dist-id>  (status + domain)
  3) HTTP GET on the portal URL and key assets (status codes + headers)

Logs combined output to logs/tf_step6_check_portal_access_<timestamp>.log.
"""

import datetime
import re
import subprocess
import sys
import urllib.request
import urllib.error
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[2]
LOGS_DIR = REPO_ROOT / "logs"
TERRAFORM_DIR = "infra"
REGION = "us-east-1"


def run(args, cwd=REPO_ROOT):
    result = subprocess.run(args, cwd=cwd, capture_output=True, text=True)
    return (result.stdout + result.stderr).strip(), result.returncode


def terraform_output(name):
    cmd = ["terraform", f"-chdir={TERRAFORM_DIR}", "output", "-raw", name]
    output, code = run(cmd)
    return output, code


def main():
    LOGS_DIR.mkdir(exist_ok=True)
    timestamp = datetime.datetime.now().strftime("%Y%m%d_%H%M%S")
    log_file = LOGS_DIR / f"tf_step6_check_portal_access_{timestamp}.log"

    lines = []

    def log(msg=""):
        print(msg)
        lines.append(msg)

    log("Terraform Step 6: check portal access via CloudFront")

    # 0) Resolve live values from Terraform outputs (never hardcode these —
    # they change every time the site or CloudFront distribution is recreated).
    site_bucket, code = terraform_output("site_bucket_name")
    if code != 0:
        log(f"=== Aborting: could not resolve site_bucket_name (exit {code}): {site_bucket} ===")
        log_file.write_text("\n".join(lines) + "\n", encoding="utf-8")
        return 1

    distribution_id, code = terraform_output("cloudfront_distribution_id")
    if code != 0:
        log(f"=== Aborting: could not resolve cloudfront_distribution_id (exit {code}): {distribution_id} ===")
        log_file.write_text("\n".join(lines) + "\n", encoding="utf-8")
        return 1

    portal_url, code = terraform_output("portal_url")
    if code != 0:
        log(f"=== Aborting: could not resolve portal_url (exit {code}): {portal_url} ===")
        log_file.write_text("\n".join(lines) + "\n", encoding="utf-8")
        return 1
    portal_url = portal_url.rstrip("/")

    log(f"Site bucket: {site_bucket}")
    log(f"Distribution ID: {distribution_id}")
    log(f"Portal URL: {portal_url}")
    log(f"Timestamp: {datetime.datetime.now().isoformat()}")

    # 1) Bucket contents
    log("")
    log("=== aws s3 ls (recursive) ===")
    cmd = ["aws", "s3", "ls", f"s3://{site_bucket}/", "--recursive", "--region", REGION]
    log(f"Command: {' '.join(cmd)}")
    listing, code = run(cmd)
    log(listing)
    log(f"Exit code: {code}")

    # Discover the current hashed asset filenames from the listing instead of
    # hardcoding them — Vite renames assets/*.js and assets/*.css on every build.
    asset_keys = re.findall(r"\s(assets/\S+\.(?:js|css))$", listing, flags=re.MULTILINE)
    paths_to_check = ["/", "/index.html"] + [f"/{key}" for key in asset_keys]

    # 2) CloudFront distribution status
    log("")
    log("=== aws cloudfront get-distribution ===")
    cmd = [
        "aws", "cloudfront", "get-distribution",
        "--id", distribution_id,
        "--query", "Distribution.{Status:Status,DomainName:DomainName,Enabled:DistributionConfig.Enabled}",
    ]
    log(f"Command: {' '.join(cmd)}")
    output, code = run(cmd)
    log(output.rstrip())
    log(f"Exit code: {code}")

    # 3) HTTP checks against the portal
    for path in paths_to_check:
        url = portal_url + path
        log("")
        log(f"=== GET {url} ===")
        try:
            req = urllib.request.Request(url, method="GET")
            with urllib.request.urlopen(req, timeout=15) as resp:
                status = resp.status
                headers = dict(resp.getheaders())
                body_len = len(resp.read())
            log(f"Status: {status}")
            log(f"Content-Type: {headers.get('Content-Type')}")
            log(f"Content-Length header: {headers.get('Content-Length')}")
            log(f"X-Cache: {headers.get('X-Cache')}")
            log(f"Body bytes read: {body_len}")
        except urllib.error.HTTPError as e:
            log(f"HTTPError: {e.code} {e.reason}")
            body = e.read().decode(errors="replace")
            log(f"Body (first 500 chars): {body[:500]}")
        except urllib.error.URLError as e:
            log(f"URLError: {e.reason}")
        except Exception as e:
            log(f"Unexpected error: {type(e).__name__}: {e}")

    log("")
    log(f"=== Done. Full log written to: {log_file} ===")

    log_file.write_text("\n".join(lines) + "\n", encoding="utf-8")


if __name__ == "__main__":
    sys.exit(main())
