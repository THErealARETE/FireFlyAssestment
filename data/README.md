# Data Files (Mock)

- `cloud_resources.json` – Mock list of cloud resources (what is actually in the cloud).
- `iac_resources.json` – Mock list of IaC resources (what is defined in code).

These are mock/sample files so you can run the analyzer and tests without the company’s attachments. The analyzer is set up to use them by default.

When the recruiter sends the real JSON files: replace the contents of these two files (or overwrite them) with the provided files. If the structure or identifier field is different (e.g. they use `arn` instead of `id`), update `get_resource_key()` in `src/analyzer.py` to match.
