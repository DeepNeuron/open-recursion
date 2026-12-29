# Open Recursion • Benchmark audit pilot

One experiment has 56 successes and 20 timeouts. A dashboard reports 70% success
among the 80 runs it received. The scoring plan counts all 100 runs. Against a
50% baseline, the reported 40% relative gain falls to 12%.

Use **space/** to explore why. Use **cloud-run/** to check a claim against the
counts supplied by a pipeline. These are independent distributions. The Space has
no backend dependency. The service runs the original Python checker. It cannot
read the scoring plan, recover omitted runs, evaluate prose or verify replication.

## Build from a checkout

From the repository root, use a reviewed commit and a fresh output directory.
The builder reads all packaged files from Git HEAD and records the commit in
`SOURCE.txt`. Uncommitted edits are excluded. Building requires Git and Python
and does not contact either provider. The optional tests use the repository
test dependencies and Node.js.

```sh
python3 deploy/claim-audit/build.py ../audit-release
python3 -m pytest tests/test_claim_audit_deployment.py tests/test_benchmark_playground.py -q
cd ../audit-release
```

If you already have the generated release, start below. Each deployment uses
just its own subdirectory. Nothing publishes automatically.

## Start locally

In the extracted release directory, open `space/index.html` or serve it with
`python3 -m http.server 8000 --directory space --bind 127.0.0.1`. Visit
<http://127.0.0.1:8000/>. Switch between Exclude and Fail. Try the evidence
challenge and follow the link to the static PARALLAX atlas. The live agent
bridge is excluded.

Run the same arithmetic over four examples in Python 3.12.

```sh
python3 -I cloud-run/check_rates.py rates.json
```

To exercise the service, run these commands from the release directory.
The service itself has no login. Bind only to loopback for local testing.

```sh
python3 -m venv .venv
.venv/bin/python -m pip install gunicorn==27.0.1
.venv/bin/python -m gunicorn --chdir cloud-run --no-control-socket \
  --bind 127.0.0.1:8080 --workers 1 --threads 4 service:app
```

In another terminal in the release directory, run `python3 smoke.py` and
inspect the response with the following command.

```sh
curl -fsS -H 'Content-Type: application/json' --data-binary @rates.json \
  http://127.0.0.1:8080/v1/rates
```

| ID | Arithmetic | Interpretation |
| --- | --- | --- |
| units | mismatch | 20 percentage points, 40% relative |
| exclusions | mismatch | 12% relative on all assigned trials |
| missing | unresolved | 10 of 20 missing outcomes must be successes to reach 40% |
| control | match | 40% relative on this sample |

`POST /v1/rates` expects the nonempty UTF-8 JSON array illustrated in
`rates.json`. IDs must be unique within the array. Include every planned trial
in the total. Count a timeout as a failure only when specified by the plan.
Use `unknown` when the outcome remains unobserved. Use an exact integer
change with `relative_percent` or `percentage_points`. Bounds are rational
strings. A possibly zero baseline makes a relative change unresolved.
Responses contain IDs. Use opaque IDs and avoid confidential descriptions.
The app does not persist requests or log bodies. Review platform logs and
retention before using real data.

## Stage a Hugging Face Space

Use a fresh private Space in a namespace you control. Review the source and
sign in with the [Hugging Face CLI](https://huggingface.co/docs/huggingface_hub/en/package_reference/cli).
Set SPACE_ID to a new owner/name. Only the following commands contact the Hub
in this step. Upload only the Space folder.

```sh
hf auth whoami
hf repos create "${SPACE_ID:?Set an owner/name}" --repo-type space --space-sdk static --private &&
  hf upload "$SPACE_ID" ./space . --repo-type space
```

Test the calculator, clipboard, evidence challenge, PARALLAX and GitHub links
in the hosted frame on mobile and desktop before changing visibility. Keep the
prior Hub revision for rollback. [Static Spaces](https://huggingface.co/docs/hub/main/spaces-sdks-static)
serve the files directly. The four synthetic examples demonstrate behavior.
They are insufficient to rank models.

## Pilot a private Google Cloud Run service

Use a dedicated test project with billing and a budget alert. Builds, image
storage, requests, logs and queries can incur costs even if idle instances scale
to zero. Follow [source deployment prerequisites](https://docs.cloud.google.com/run/docs/deploying-source-code)
for APIs, Cloud Build identity and deployer permissions. Set PROJECT_ID and
REGION explicitly. Set RUNTIME_SA to the email of a dedicated runtime service
account without project roles. The app needs no data access. Use a new service
name in a project with no inherited public invoker grants. Run from the release
directory. Do not upload the repository root.

```sh
gcloud run deploy open-recursion-audit-pilot \
  --project="${PROJECT_ID:?}" --region="${REGION:?}" --source=./cloud-run \
  --service-account="${RUNTIME_SA:?}" --no-allow-unauthenticated --invoker-iam-check \
  --min=0 --max=2 --cpu=1 --memory=512Mi --concurrency=4 --timeout=30s
```

Confirm that an unauthenticated GET to the service URL plus `/healthz` is
denied. Inspect IAM for broad grants. Using a principal with Cloud Run Invoker,
stop the local server and start the [authenticated proxy](https://docs.cloud.google.com/run/docs/triggering/https-request).

```sh
gcloud run services proxy open-recursion-audit-pilot \
  --project="$PROJECT_ID" --region="$REGION" --port=8080
```

Run `python3 smoke.py` again from a second shell. Record the revision, image
digest and test results. Test a second deployment and traffic rollback before
production use. For pilot cleanup, remove the test routine and dedicated
connection, delete the pilot service and review retained builds and images.

## Query from BigQuery

1. Use a test dataset and a dedicated Cloud resource connection in the same
   single region as Cloud Run. Enable the BigQuery Connection API. Follow
   [Google's setup guide](https://docs.cloud.google.com/bigquery/docs/remote-functions).
2. Give the connection service account `roles/run.invoker` on this pilot
   service only. Restrict who can use the connection and routine. The grant
   covers every route on this service.
3. Copy `bigquery.sql`, replace its five placeholders, then run it in GoogleSQL.
   The first query returns `mismatch`, `12`, `12`. The second starts from
   100 planned trials and joins 80 responses. It returns 40% on returned
   runs and 12% on the full plan. Both examples are synthetic. Review where
   data goes before connecting tables.

The SQL function sends one JSON string per row to `POST /bigquery-v1`.
It returns a JSON string per row in input order, preserving SQL NULL. A malformed
record fails the batch. The adapter allows 50 calls and 256 KiB per HTTP body
including metadata and JSON escaping. Lower max_batching_rows for longer records.
Repeated requests are safe. The SQL routine must receive the original planned counts
from upstream systems. Supplying only the returned runs can hide the very error
this demo explores.

## Marketplace decision

Start with a [free open-source container](https://docs.cloud.google.com/marketplace/docs/partners/container)
if the intended user runs the auditor in their own project. Treat this pilot
as an integration experiment. A source deployment creates no listing.

- Confirm an eligible publisher, support owner, partner and vendor standing,
  payment profile and the applicable hosting pattern with Google. Check the
  [listing requirements](https://docs.cloud.google.com/marketplace/docs/partners/get-started).
- Demonstrate a real evaluation pipeline, controlled rollout, support process
  and maintenance policy. Inventory dependencies and licenses, pin release
  inputs by digest, produce an SBOM, scan the final image and remediate findings.
- Use Producer Portal's assigned service name. Attach
  `com.googleapis.cloudmarketplace.product.service.name=services/SERVICE_NAME`
  as an OCI image manifest annotation during release. Verify it on the staged
  image. A Dockerfile label alone is insufficient. Follow Google's staging
  and review process. The pilot image omits this annotation.
- Consider [integrated SaaS](https://docs.cloud.google.com/marketplace/docs/partners/integrated-saas)
  only when customers want a managed product with accounts, entitlements,
  support and Google billing.

<!-- provenance: author=codex-gpt-6, model_version=GPT-6 (Codex), requested_by=deep-prasad, date=2026-12-26, limitation_origin=unknown -->
