import json
import csv

input_file = "sap_integration_logs.json"
output_file = "sap_summary.csv"

print("\n[Processor] Compiling logs into CSV format...")

try:
    with open(input_file, "r") as infile, open(output_file, "w", newline="") as outfile:
        writer = csv.writer(outfile)
        
        # Write the column headers
        writer.writerow(["TransactionDate", "TrackID", "LabelShare", "ArtistShare", "PlatformShare"])
        
        count = 0
        for line in infile:
            if line.strip():
                data = json.loads(line)
                d = data.get("d", {})
                
                # Extract and write the row data
                writer.writerow([
                    d.get("TransactionDate", ""),
                    d.get("TrackID", ""),
                    d.get("LabelShare", "0"),
                    d.get("ArtistShare", "0"),
                    d.get("PlatformShare", "0")
                ])
                count += 1
                
    print(f"[Processor] Successfully formatted {count} logs into {output_file}.")
    print("[Processor] Type 'cat sap_summary.csv' to view, or download it to your device.")
    
except FileNotFoundError:
    print(f"[Error] Could not find {input_file}.")
