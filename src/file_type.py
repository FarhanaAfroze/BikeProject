from pathlib import Path
project_folder = Path.cwd()

def read_file(file_path):
    if file_path.lower().endswith('.csv'):
        csv_files = list(project_folder.rglob("*.csv"))
        return csv_files
    elif file_path.lower().endswith('.parquet'):
        parquet_files = list(project_folder.rglob("*.parquet"))
        return parquet_files

