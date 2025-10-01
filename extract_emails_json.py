#!/usr/bin/env python3
"""
Script to extract headers and body from JSONL file and save as JSON
Takes test_jsonl_3_emails.jsonl as input and creates param_emails_smtp.json
Additionally, writes each entry to extracted_emails/email_XXX/complete_email.txt
"""

import json
import sys
import os
from pathlib import Path

# Make console output resilient on Windows
try:
    sys.stdout.reconfigure(encoding='utf-8', errors='replace')
    sys.stderr.reconfigure(encoding='utf-8', errors='replace')
except Exception:
    pass

def extract_emails_from_jsonl(input_file, output_file):
    """
    Extract headers and body from JSONL file and save as JSON
    Also materialize each email into extracted_emails/email_XXX/complete_email.txt
    
    Args:
        input_file (str): Path to input JSONL file
        output_file (str): Path to output JSON file
    """
    try:
        print(f"📂 Loading {input_file}...")
        
        # Check if input file exists
        if not os.path.exists(input_file):
            print(f"❌ Error: Input file '{input_file}' not found!")
            return False
        
        extracted_emails = []
        
        # Read JSONL file line by line
        with open(input_file, 'r', encoding='utf-8') as f:
            for line_num, line in enumerate(f, 1):
                try:
                    # Parse JSON line
                    entry = json.loads(line.strip())
                    
                    # Extract completion (which contains the email)
                    completion = entry.get('completion', '')
                    
                    if not completion:
                        print(f"⚠️  Warning: Empty completion in line {line_num}")
                        continue
                    
                    # Keep the complete email structure with [HEADERS] and [BODY] markers
                    complete_email = completion.strip()
                    
                    # Create email entry with complete structure
                    email_entry = {
                        'email': complete_email,
                        'original_line': line_num
                    }
                    
                    extracted_emails.append(email_entry)
                    
                except json.JSONDecodeError as e:
                    print(f"⚠️  Warning: Invalid JSON in line {line_num}: {e}")
                    continue
                except Exception as e:
                    print(f"⚠️  Warning: Error processing line {line_num}: {e}")
                    continue
        
        # Save extracted emails to JSON file
        print(f"💾 Saving {len(extracted_emails)} emails to {output_file}...")
        
        with open(output_file, 'w', encoding='utf-8') as f:
            json.dump(extracted_emails, f, indent=2, ensure_ascii=False)
        
        print(f"✅ Successfully extracted {len(extracted_emails)} emails!")
        print(f"📄 Output saved to: {output_file}")

        # Also write to extracted_emails/email_XXX/complete_email.txt
        base_dir = Path('extracted_emails')
        base_dir.mkdir(parents=True, exist_ok=True)
        print("📦 Writing per-email files into 'extracted_emails'...")
        for idx, item in enumerate(extracted_emails, 1):
            dir_path = base_dir / f"email_{idx:03d}"
            dir_path.mkdir(parents=True, exist_ok=True)
            complete_path = dir_path / "complete_email.txt"
            headers_path = dir_path / "headers.txt"
            body_path = dir_path / "body.txt"
            email_text = item['email']
            try:
                # Write complete email as-is
                with open(complete_path, 'w', encoding='utf-8', newline='\n') as outf:
                    outf.write(email_text)
                    if not email_text.endswith('\n'):
                        outf.write('\n')
                # Extract headers/body sections for separate files
                headers_txt = ''
                body_txt = ''
                if '[HEADERS]' in email_text and '[BODY]' in email_text:
                    before_body = email_text.split('[BODY]', 1)[0]
                    # Remove the [HEADERS] tag itself, keep only content after it
                    headers_txt = before_body.split('[HEADERS]', 1)[-1]
                    # Body until <END>
                    after_body = email_text.split('[BODY]', 1)[1]
                    body_txt = after_body.split('<END>', 1)[0]
                # Write headers.txt
                with open(headers_path, 'w', encoding='utf-8', newline='\n') as hf:
                    hf.write(headers_txt.strip('\n'))
                    hf.write('\n')
                # Write body.txt
                with open(body_path, 'w', encoding='utf-8', newline='\n') as bf:
                    bf.write(body_txt.strip('\n'))
                    bf.write('\n')
            except Exception as e:
                print(f"⚠️  Warning: Could not write files for {dir_path}: {e}")
        print(f"✅ Wrote {len(extracted_emails)} folders under 'extracted_emails'")
        
        # Show preview of first email
        if extracted_emails:
            print(f"\n📋 Preview of first email:")
            print(f"   Complete email length: {len(extracted_emails[0]['email'])} characters")
            email_lines = extracted_emails[0]['email'].split('\n')[:10]
            print(f"   First 10 lines (with [HEADERS] and [BODY] markers):")
            for i, line in enumerate(email_lines, 1):
                print(f"     {i}: {line}")
        
        return True
        
    except Exception as e:
        print(f"❌ Error: {e}")
        return False

def main():
    """Main function"""
    print("🔧 Email Extractor Script")
    print("=" * 50)
    
    # Default file names
    input_file = "test_jsonl_3_emails.jsonl"
    output_file = "param_emails_smtp.json"
    
    # Allow command line arguments to override defaults
    if len(sys.argv) > 1:
        input_file = sys.argv[1]
    if len(sys.argv) > 2:
        output_file = sys.argv[2]
    
    print(f"📥 Input file: {input_file}")
    print(f"📤 Output file: {output_file}")
    print()
    
    # Extract emails
    success = extract_emails_from_jsonl(input_file, output_file)
    
    if success:
        print(f"\n🎉 Extraction completed successfully!")
        print(f"📊 File '{output_file}' contains headers and body from '{input_file}'")
    else:
        print(f"\n❌ Extraction failed!")
        sys.exit(1)

if __name__ == "__main__":
    main()
