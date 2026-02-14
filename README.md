# Cloud to IaC Resources Analyzer

Compares cloud resources to your IaC definitions and outputs a report: for each cloud resource you get a state (Missing, Match, or Modified) and a change log when things differ.

**Requirements:** Python 3.10+. For the S3 bonus you need Docker Desktop.

## Quick start

```bash
cd FireFlyAssestment
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
python -m src.analyzer -o report.json
pytest tests/ -v
```

Mock data is in `data/cloud_resources.json` and `data/iac_resources.json`. When you get the real files from the company, replace those two files. If they use something other than `id` to identify resources, change `get_resource_key()` in `src/analyzer.py`.

## Usage

Default (uses the files in `data/`):

```bash
python -m src.analyzer
```

Custom paths and save to file:

```bash
python -m src.analyzer --cloud path/to/cloud.json --iac path/to/iac.json -o report.json
```

In code:

```python
from src.analyzer import run_analyzer, analyze

report = run_analyzer("data/cloud_resources.json", "data/iac_resources.json")
# or pass lists:
report = analyze(cloud_list, iac_list)
```

## Report format

Each entry has: `CloudResourceItem`, `IacResourceItem`, `State` (Missing | Match | Modified), and `ChangeLog`. When state is Modified, ChangeLog lists differences as `KeyName`, `CloudValue`, `IacValue`. Matching uses the resource `id` (or `type:name` if no id). Nested fields are compared with dot notation (e.g. `tags.totalAmount`).

## Bonus: LocalStack S3

With Docker running:

```bash
docker compose up -d
```

Wait a few seconds, then:

```bash
python scripts/upload_report_to_s3.py
```

To check the report in S3 (no AWS CLI needed):

```bash
python -c "
import boto3
c = boto3.client('s3', endpoint_url='http://localhost:4566', region_name='us-east-1',
                 aws_access_key_id='test', aws_secret_access_key='test')
print(c.get_object(Bucket='analyzer-reports', Key='analyzer-report.json')['Body'].read().decode())
"
```

Env vars (endpoint, bucket, credentials) are not in the repo; set them in a local `.env` or use the values from the email.

## What to submit

Send the repo (or a zip) with the source code, `requirements.txt`, and this README. If the company gave you different JSON files, drop them into `data/` and re-run; tweak `get_resource_key()` only if their resources use a different identifier.

## Project structure

```
FireFlyAssestment/
├── README.md
├── requirements.txt
├── docker-compose.yml
├── data/
│   ├── cloud_resources.json
│   └── iac_resources.json
├── docker/
│   ├── Dockerfile
│   └── init-s3.sh
├── scripts/
│   └── upload_report_to_s3.py
├── src/
│   ├── __init__.py
│   └── analyzer.py
└── tests/
    └── test_analyzer.py
```
