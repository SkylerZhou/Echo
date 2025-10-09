#!/usr/bin/env python3.9

import sys
import shutil
import os
import pandas as pd

print("start of processing")
src = os.environ['INPUT_DIR']
dest = os.environ['OUTPUT_DIR']

print("Command line arguments ...")
print(sys.argv)
print("ENV variables ...")
print(os.environ)


# ----- SECTION 1: PRINT INPUT DIRECTORY STRUCTURE -----
print("\n" + "="*60)
print("INPUT DIRECTORY STRUCTURE:")
print("="*60)

def print_directory_tree(path, prefix="", is_last=True):
    """Print directory structure in tree format"""
    items = []
    try:
        items = sorted(os.listdir(path))
    except PermissionError:
        print(f"{prefix}[Permission Denied]")
        return
    
    # Filter out hidden files for cleaner output
    items = [item for item in items if not item.startswith('.')]
    
    for i, item in enumerate(items):
        item_path = os.path.join(path, item)
        is_last_item = (i == len(items) - 1)
        
        # Choose the right connector
        connector = "└── " if is_last_item else "├── "
        print(f"{prefix}{connector}{item}")
        
        # If it's a directory, recurse
        if os.path.isdir(item_path):
            extension = "    " if is_last_item else "│   "
            print_directory_tree(item_path, prefix + extension, is_last_item)

print(f"Root: {src}")
print_directory_tree(src)
print("="*60 + "\n")


# ----- SECTION 2: PROCESS ALL CSV FILES RECURSIVELY -----
print("Processing files from INPUT_DIR and writing to OUTPUT_DIR")
print(f"Source: {src}")
print(f"Destination: {dest}\n")

def process_csv_files(src_dir, dest_dir):
    """
    Recursively process all CSV files maintaining folder structure
    """
    processed_count = 0
    
    # Walk through all directories and subdirectories
    for root, dirs, files in os.walk(src_dir):
        # Calculate relative path from source root
        rel_path = os.path.relpath(root, src_dir)
        
        # Create corresponding directory structure in destination
        if rel_path == ".":
            dest_folder = dest_dir
        else:
            dest_folder = os.path.join(dest_dir, rel_path)
        
        # Create destination folder if it doesn't exist
        os.makedirs(dest_folder, exist_ok=True)
        
        # Process each CSV file in current directory
        for filename in files:
            if filename.endswith('.csv') and filename != 'file_paths.csv':
                # Full paths
                input_filepath = os.path.join(root, filename)
                output_filename = filename.replace('.csv', '_out.csv')
                output_filepath = os.path.join(dest_folder, output_filename)
                
                try:
                    print(f"Processing: {os.path.relpath(input_filepath, src_dir)}")
                    
                    # Read CSV
                    df = pd.read_csv(input_filepath)
                    
                    # Apply transformation: remove rows where PatientID == 'z'
                    if 'PatientID' in df.columns:
                        modified_df = df.loc[df['PatientID'] != 'z'].copy()
                        removed_count = len(df) - len(modified_df)
                        print(f"  → Removed {removed_count} rows with PatientID='z'")
                    else:
                        modified_df = df
                        print(f"  → No 'PatientID' column found, copying as-is")
                    
                    # Write output
                    modified_df.to_csv(output_filepath, index=False)
                    print(f"  ✓ Written to: {os.path.relpath(output_filepath, dest_dir)}\n")
                    
                    processed_count += 1
                    
                except Exception as e:
                    print(f"  ✗ ERROR processing {filename}: {e}\n")
    
    return processed_count

# Process all CSV files
total_processed = process_csv_files(src, dest)
print(f"{'='*60}")
print(f"SUMMARY: Successfully processed {total_processed} CSV file(s)")
print(f"{'='*60}\n")


# ----- SECTION 3: COPY CSV METADATA FILE -----
print("Copying file_paths.csv metadata...")
csv_input_filepath = os.path.join(src, 'file_paths.csv')
csv_output_filepath = os.path.join(dest, 'file_paths.csv')

try:
    if os.path.exists(csv_input_filepath):
        print(f"Reading CSV metadata from: {csv_input_filepath}")
        csv_df = pd.read_csv(csv_input_filepath)
        
        print(f"Writing CSV metadata to: {csv_output_filepath}")
        csv_df.to_csv(csv_output_filepath, index=False)
        print("✓ Metadata CSV copied successfully\n")
    else:
        print(f"⚠ WARNING: file_paths.csv not found at {csv_input_filepath}\n")
except Exception as e:
    print(f"✗ ERROR copying metadata CSV: {e}\n")


# ----- SECTION 4: PRINT OUTPUT DIRECTORY STRUCTURE -----
print("="*60)
print("OUTPUT DIRECTORY STRUCTURE:")
print("="*60)
print(f"Root: {dest}")
print_directory_tree(dest)
print("="*60)

print("\nProcessing complete!")



# #!/usr/bin/env python3.9

# import sys
# import shutil
# import os
# import pandas as pd

# print("start of processing")
# src = os.environ['INPUT_DIR']
# dest = os.environ['OUTPUT_DIR']

# print("Command line arguments ...")
# print(sys.argv)
# print("ENV variables ...")
# print(os.environ)

# # Customized Part of Echo to remove all rows with PatientID 'z'
# print(f"Processing files from {src} and writing to {dest}")

# files_to_process = ['df1.csv', 'df2.csv']
# for filename in files_to_process:
#     input_filepath = os.path.join(src, filename)
#     output_filepath = os.path.join(dest, filename.replace('.csv', '_out.csv'))

#     print(f"Reading input file: {input_filepath}")
#     df = pd.read_csv(input_filepath)
#     modified_df = df.loc[df['PatientID'] != 'z'].copy()

#     print(f"Writing output file: {output_filepath}")
#     modified_df.to_csv(output_filepath, index=False)

# print("Files processed successfully.")


# # SZ ADDED FOR DEBUGGING - SEP 30 2025
# print(f"DEBUG: Copying CSV from {src} and writing to {dest}")

# csv_input_filepath = os.path.join(src, 'file_paths.csv')
# csv_output_filepath = os.path.join(dest, 'file_paths.csv')

# print(f"Reading CSV file paths from: {csv_input_filepath}")
# csv_df = pd.read_csv(csv_input_filepath)

# print(f"Writing CSV file paths to: {csv_output_filepath}")
# csv_df.to_csv(csv_output_filepath, index=False)

# print(f"DEBUG DONE")


