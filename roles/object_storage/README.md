# object_storage

## Purpose

Install and configure RustFS as an S3-compatible object store, including
declared buckets, lifecycle rules, optional bucket-scoped IAM credentials, and
offsite copies.

## Variables

The full variable set and defaults are split across [defaults/main](defaults/main/). Key inputs include:

| Variable | Default | Purpose |
| --- | --- | --- |
| `object_storage_rustfs_version` | `1.0.6` | Pinned RustFS release. |
| `object_storage_data_dir` | `/srv/object-storage/data` | Persistent object data directory. |
| `object_storage_s3_port` | `9000` | S3 API port. |
| `object_storage_console_port` | `9001` | Web console port. |
| `object_storage_root_user` | required environment value | Root credential user; read from `OBJECT_STORAGE_ROOT_USER`. |
| `object_storage_root_password` | required environment value | Root credential password; read from `OBJECT_STORAGE_ROOT_PASSWORD`. |
| `object_storage_default_buckets` | role defaults | Bucket declarations and their policies. |
| `object_storage_infra_mirrors` | `[]` | Optional artifacts staged from source URLs into declared buckets. |
| `object_storage_otlp_metric_endpoint` | `""` | OTLP/HTTP address for the store's own metrics, including per-bucket usage; empty leaves the push off. |
| `object_storage_offsite_enabled` | `false` | Enable scheduled copies for configured offsite buckets. |
| `object_storage_offsite_buckets` | `[]` | Buckets selected for offsite copies. |

## Usage

```yaml
- hosts: object_storage_hosts
  become: true
  vars:
    object_storage_infra_mirrors:
      - name: example-release
        bucket: public-artifacts
        key: releases/example-1.0.0.tar.gz
        url: https://downloads.example.test/example-1.0.0.tar.gz
        sidecar: sha256
  roles:
    - jacobpevans.platform.object_storage
```

## Tags

| Tag | Runs |
| --- | --- |
| `object_storage_iam` | Only the bucket-scoped credentials. `--skip-tags object_storage_iam` runs everything else. |
