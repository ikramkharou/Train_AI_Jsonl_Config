#!/usr/bin/env python3
"""
MIME-Version Duplicate Cleaner
Removes duplicate MIME-Version: 1.0 headers from JSONL files
"""

import json
import re
import os
import shutil
from typing import List, Tuple

def find_mime_duplicates_in_completion(completion: str) -> List[Tuple[int, str]]:
    """Find all MIME-Version headers in the completion content"""
    lines = completion.split('\n')
    mime_lines = []
    
    for i, line in enumerate(lines):
        # Look for MIME-Version headers (case insensitive)
        if re.search(r'^MIME-Version:\s*1\.0\s*$', line.strip(), re.IGNORECASE):
            mime_lines.append((i, line.strip()))
    
    return mime_lines

def remove_duplicate_mime_headers(completion: str) -> str:
    """Remove duplicate MIME-Version headers, keeping only the first one"""
    lines = completion.split('\n')
    mime_lines = find_mime_duplicates_in_completion(completion)
    
    if len(mime_lines) <= 1:
        # No duplicates found, return original
        return completion
    
    # Keep track of which lines to remove
    lines_to_remove = set()
    
    # Keep the first MIME-Version header, remove the rest
    for i, (line_num, line_content) in enumerate(mime_lines):
        if i > 0:  # Skip the first one (index 0)
            lines_to_remove.add(line_num - 1)  # Convert to 0-based index
    
    # Create new lines list without duplicates
    new_lines = []
    for i, line in enumerate(lines):
        if i not in lines_to_remove:
            new_lines.append(line)
    
    return '\n'.join(new_lines)

def clean_jsonl_file(input_file: str, output_file: str = None) -> dict:
    """Clean MIME-Version duplicates from a JSONL file"""
    if output_file is None:
        output_file = input_file.replace('.jsonl', '_cleaned.jsonl')
    
    print(f"🧹 Cleaning MIME-Version duplicates from {input_file}")
    print(f"📝 Output file: {output_file}")
    
    # Create backup
    backup_file = input_file.replace('.jsonl', '_backup.jsonl')
    shutil.copy2(input_file, backup_file)
    print(f"💾 Backup created: {backup_file}")
    
    stats = {
        'total_entries': 0,
        'entries_with_duplicates': 0,
        'total_duplicates_removed': 0,
        'entries_processed': 0
    }
    
    with open(input_file, 'r', encoding='utf-8') as infile, \
         open(output_file, 'w', encoding='utf-8') as outfile:
        
        for line_num, line in enumerate(infile, 1):
            try:
                data = json.loads(line.strip())
                completion = data.get('completion', '')
                stats['total_entries'] += 1
                
                # Check for duplicates
                mime_lines = find_mime_duplicates_in_completion(completion)
                
                if len(mime_lines) > 1:
                    stats['entries_with_duplicates'] += 1
                    stats['total_duplicates_removed'] += len(mime_lines) - 1
                    
                    # Clean the completion
                    cleaned_completion = remove_duplicate_mime_headers(completion)
                    data['completion'] = cleaned_completion
                    
                    if line_num <= 5:  # Show first 5 examples
                        print(f"  Line {line_num}: Removed {len(mime_lines) - 1} duplicate MIME-Version headers")
                
                # Write the (possibly cleaned) entry
                outfile.write(json.dumps(data, ensure_ascii=False) + '\n')
                stats['entries_processed'] += 1
                
                # Progress indicator
                if line_num % 1000 == 0:
                    print(f"  Processed {line_num} entries...")
                    
            except Exception as e:
                print(f"❌ Error processing line {line_num}: {e}")
                # Write original line if there's an error
                outfile.write(line)
    
    return stats

def verify_cleanup(file_path: str, sample_size: int = 100) -> dict:
    """Verify that duplicates have been removed"""
    print(f"\n🔍 Verifying cleanup in {file_path} (checking first {sample_size} entries)...")
    
    verification_stats = {
        'entries_checked': 0,
        'entries_with_duplicates': 0,
        'total_duplicates_found': 0
    }
    
    with open(file_path, 'r', encoding='utf-8') as f:
        for i, line in enumerate(f):
            if i >= sample_size:
                break
                
            try:
                data = json.loads(line.strip())
                completion = data.get('completion', '')
                verification_stats['entries_checked'] += 1
                
                mime_lines = find_mime_duplicates_in_completion(completion)
                if len(mime_lines) > 1:
                    verification_stats['entries_with_duplicates'] += 1
                    verification_stats['total_duplicates_found'] += len(mime_lines)
                    
                    if i < 5:  # Show first 5 examples
                        print(f"  Line {i+1}: Still has {len(mime_lines)} MIME-Version headers")
                        
            except Exception as e:
                print(f"Error verifying line {i+1}: {e}")
    
    return verification_stats

def main():
    """Main function to clean both JSONL files"""
    print("🚀 MIME-Version Duplicate Cleaner")
    print("=" * 50)
    
    files_to_clean = [
        'valid_mime.jsonl',
        'train_mime.jsonl'
    ]
    
    total_stats = {
        'total_entries': 0,
        'entries_with_duplicates': 0,
        'total_duplicates_removed': 0,
        'entries_processed': 0
    }
    
    for file_path in files_to_clean:
        if not os.path.exists(file_path):
            print(f"⚠️  File not found: {file_path}")
            continue
        
        print(f"\n📁 Processing {file_path}...")
        stats = clean_jsonl_file(file_path)
        
        # Add to total stats
        for key in total_stats:
            total_stats[key] += stats[key]
        
        # Verify cleanup
        output_file = file_path.replace('.jsonl', '_cleaned.jsonl')
        if os.path.exists(output_file):
            verify_stats = verify_cleanup(output_file, 100)
            
            if verify_stats['entries_with_duplicates'] == 0:
                print(f"✅ Verification passed: No duplicates found in sample")
            else:
                print(f"⚠️  Verification warning: {verify_stats['entries_with_duplicates']} entries still have duplicates")
    
    # Final summary
    print(f"\n📊 CLEANUP SUMMARY:")
    print(f"  Total entries processed: {total_stats['total_entries']}")
    print(f"  Entries with duplicates: {total_stats['entries_with_duplicates']}")
    print(f"  Total duplicates removed: {total_stats['total_duplicates_removed']}")
    print(f"  Successfully processed: {total_stats['entries_processed']}")
    
    if total_stats['total_duplicates_removed'] > 0:
        print(f"\n🎉 Cleanup completed! Removed {total_stats['total_duplicates_removed']} duplicate MIME-Version headers")
        print(f"📁 Cleaned files saved with '_cleaned.jsonl' suffix")
        print(f"💾 Original files backed up with '_backup.jsonl' suffix")
    else:
        print(f"\n✅ No duplicates found - files are already clean!")

if __name__ == "__main__":
    main()
