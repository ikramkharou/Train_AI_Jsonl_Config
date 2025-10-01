# Email JSONL Generator

A comprehensive Python toolkit for generating, processing, and managing email training data in JSONL format for machine learning applications.

## 🚀 Core Features

- **Email Generation**: Create realistic email variants with proper RFC 5322 compliance
- **JSONL Processing**: Extract, clean, and validate email data from JSONL files
- **Cloud Storage**: Upload generated datasets to AWS S3
- **Data Validation**: DNS compliance checking and MIME header validation
- **Dataset Splitting**: Automatic train/test split functionality

## 📁 Key Files

### Core Generation
- **`perfect_jsonl_generator.py`** - Main email generator with comprehensive tag system and multilingual support
- **`test_jsonl_from_email_test_backup.py`** - Generate JSONL entries with configurable email ranges (1-20, 21-50, etc.)

### Data Processing
- **`extract_emails_json.py`** - Extract headers and body from JSONL files, save as JSON and individual email files
- **`clean_jsonl_headers.py`** - Clean and validate JSONL header sections
- **`clean_mime_duplicates.py`** - Remove duplicate MIME-Version headers from JSONL files

### Utilities
- **`split_jsonl_80_20.py`** - Split JSONL datasets into training (80%) and testing (20%) sets
- **`dns_domain_checker.py`** - Check DMARC and SPF records for domain compliance
- **`s3_uploader.py`** - Upload generated datasets to AWS S3 bucket

### Configuration
- **`concise_global_prompt.txt`** - Streamlined email generation prompt
- **`global_email_generation_prompt.txt`** - Comprehensive email generation instructions
