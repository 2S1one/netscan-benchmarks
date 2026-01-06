#!/usr/bin/env python3
"""
Script to analyze scan results from CSV files.
Finds commands that appear exactly 30 times and calculates their average execution time.
"""

import csv
import os
from collections import defaultdict, Counter
from statistics import mean


def analyze_csv_file(filepath):
    """
    Analyze a single CSV file and return command statistics.
    
    Args:
        filepath (str): Path to the CSV file
        
    Returns:
        dict: Dictionary with command statistics
    """
    command_data = defaultdict(list)
    
    try:
        with open(filepath, 'r', newline='', encoding='utf-8') as csvfile:
            reader = csv.DictReader(csvfile)
            
            for row in reader:
                cmd = row['cmd']
                time = float(row['estimated_time'])
                ports = int(row['ports_number'])
                
                command_data[cmd].append({
                    'time': time,
                    'ports': ports
                })
                
    except Exception as e:
        print(f"Error reading {filepath}: {e}")
        return {}
    
    return command_data


def find_commands_with_30_entries(command_data):
    """
    Find commands that appear at least 30 times and calculate their statistics.
    
    Args:
        command_data (dict): Dictionary with command data
        
    Returns:
        list: List of tuples with (command, avg_time, avg_ports, count)
    """
    results = []
    
    for cmd, entries in command_data.items():
        if len(entries) >= 30:
            times = [entry['time'] for entry in entries]
            ports = [entry['ports'] for entry in entries]
            
            avg_time = mean(times)
            # Since ports should be consistent for the same command, we'll take the most common value
            most_common_ports = Counter(ports).most_common(1)[0][0]
            
            results.append((cmd, avg_time, most_common_ports, len(entries)))
    
    return results


def main():
    """Main function to process all CSV files in the first_run directory."""
    
    # Directory containing the CSV files
    data_dir = "./scan_results/"
    
    # Get all CSV files in the directory
    csv_files = [f for f in os.listdir(data_dir) if f.endswith('.csv')]
    
    if not csv_files:
        print("No CSV files found in the directory.")
        return
    
    print("Analyzing scan results for commands with at least 30 entries...\n")
    print("=" * 80)
    
    for csv_file in sorted(csv_files):
        filepath = os.path.join(data_dir, csv_file)
        print(f"\nProcessing: {csv_file}")
        print("-" * 50)
        
        # Analyze the CSV file
        command_data = analyze_csv_file(filepath)
        
        if not command_data:
            print(f"No data found in {csv_file}")
            continue
        
        # Find commands with exactly 30 entries
        results = find_commands_with_30_entries(command_data)
        
        if not results:
            print(f"No commands found with at least 30 entries in {csv_file}")
        else:
            print(f"Found {len(results)} command(s) with at least 30 entries:")
            print()
            
            for i, (cmd, avg_time, ports, count) in enumerate(results, 1):
                print(f"Result #{i}:")
                print(f"  Filename: {csv_file}")
                print(f"  Average Time: {avg_time:.2f} seconds")
                print(f"  Command: {cmd}")
                print(f"  Number of Discovered Ports: {ports}")
                print(f"  Entry Count: {count}")
                print()
    
    print("=" * 80)
    print("Analysis complete!")


if __name__ == "__main__":
    main()