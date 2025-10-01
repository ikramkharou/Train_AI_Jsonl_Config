#!/usr/bin/env python3
"""
Clean JSONL files by removing orphaned random strings
Removes lines that don't have proper key-value structure like "dumquxqGwQ"
"""

import json
import re
import os

def clean_headers_section(headers_text):
    """Clean the headers section by removing orphaned random strings"""
    lines = headers_text.split('\n')
    cleaned_lines = []
    
    for line in lines:
        line = line.strip()
        
        # Skip empty lines
        if not line:
            cleaned_lines.append('')
            continue
            
        # Keep lines that have proper key-value structure (contain ':')
        if ':' in line:
            cleaned_lines.append(line)
            continue
            
        # Only remove very specific orphaned random strings that appear as separate lines
        # Pattern: short random strings like "dumquxqGwQ", "mVWYQKdiC" (4-15 chars, mixed case)
        if (re.match(r'^[a-zA-Z0-9]{4,15}$', line) and  # 4-15 characters, alphanumeric only
            not ':' in line and  # Not a header (no colon)
            not line.startswith('=') and  # Not base64 padding
            not line.endswith('=') and  # Not base64 padding
            not '=' in line and  # No base64 padding in middle
            len(line) <= 15 and  # Short enough to be random
            not re.search(r'[0-9]{3,}', line)):  # Not containing long number sequences
            
            # This looks like an orphaned random string, remove it
            print(f"  🗑️  Removing orphaned random string: '{line}'")
            continue
            
        # Keep other lines (might be continuation lines, etc.)
        cleaned_lines.append(line)
    
    return '\n'.join(cleaned_lines)

def clean_jsonl_file(input_file, output_file):
    """Clean a JSONL file by removing orphaned random strings from headers"""
    
    print(f"🧹 Cleaning JSONL file: {input_file}")
    print("=" * 60)
    
    cleaned_entries = []
    total_entries = 0
    cleaned_entries_count = 0
    
    with open(input_file, 'r', encoding='utf-8') as f:
        for line_num, line in enumerate(f, 1):
            try:
                entry = json.loads(line.strip())
                total_entries += 1
                
                # Get the completion text
                completion = entry.get('completion', '')
                
                # Split into headers and body sections
                if '[HEADERS]' in completion and '[BODY]' in completion:
                    parts = completion.split('[HEADERS]')
                    if len(parts) >= 2:
                        headers_and_body = parts[1]
                        if '[BODY]' in headers_and_body:
                            headers_part, body_part = headers_and_body.split('[BODY]', 1)
                            
                            # Clean the headers section
                            cleaned_headers = clean_headers_section(headers_part)
                            
                            # Reconstruct the completion
                            cleaned_completion = parts[0] + '[HEADERS]' + cleaned_headers + '[BODY]' + body_part
                            
                            # Update the entry
                            entry['completion'] = cleaned_completion
                            cleaned_entries_count += 1
                
                cleaned_entries.append(entry)
                
                # Progress indicator
                if line_num % 1000 == 0:
                    print(f"  📊 Processed {line_num} entries...")
                    
            except json.JSONDecodeError as e:
                print(f"  ❌ Error parsing line {line_num}: {e}")
                continue
    
    # Write cleaned file
    print(f"\n💾 Writing cleaned file: {output_file}")
    with open(output_file, 'w', encoding='utf-8') as f:
        for entry in cleaned_entries:
            f.write(json.dumps(entry, ensure_ascii=False) + '\n')
    
    print(f"\n✅ Cleaning completed!")
    print(f"📊 Total entries processed: {total_entries}")
    print(f"🧹 Entries cleaned: {cleaned_entries_count}")
    print(f"📁 Output file: {output_file}")
    
    # Check file sizes
    if os.path.exists(input_file) and os.path.exists(output_file):
        input_size = os.path.getsize(input_file)
        output_size = os.path.getsize(output_file)
        print(f"📏 Input file size: {input_size:,} bytes")
        print(f"📏 Output file size: {output_size:,} bytes")
        print(f"📉 Size reduction: {input_size - output_size:,} bytes")

def main():
    """Main function to clean JSONL files"""
    
    files_to_clean = [
        'train_mime.jsonl',
        'valid_mime.jsonl'
    ]
    
    for file_name in files_to_clean:
        if os.path.exists(file_name):
            output_file = file_name.replace('.jsonl', '_cleaned.jsonl')
            clean_jsonl_file(file_name, output_file)
            print()
        else:
            print(f"⚠️  File not found: {file_name}")
    
    print("🎉 All files processed!")

if __name__ == "__main__":
    main()
