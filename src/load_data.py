"""Functions to load the Kelmarsh SCADA and status data."""
import re  #regular expressions, for finding patterns in text (used for turbine numbers in file names).
from pathlib import Path #works with file and folder paths

import pandas as pd

COLUMNS = {
    # ... paste the same dictionary as in Step 2.3 ...
    "Date and time": "timestamp",
    "Wind speed (m/s)": "wind_speed",
    "Wind speed, Standard deviation (m/s)": "wind_speed_std",
    "Wind direction (°)": "wind_dir",
    "Nacelle position (°)": "nacelle_pos",
    "Power (kW)": "power",
    "Rotor speed (RPM)": "rotor_rpm",
    "Blade angle (pitch position) A (°)": "pitch",
    "Nacelle ambient temperature (°C)": "amb_temp",
    "Gear oil temperature (°C)": "gear_temp",
    "Generator bearing front temperature (°C)": "gen_temp",
    # kept for comparison only (Phases 3, 5, 7):
    "Density adjusted wind speed (m/s)": "wind_speed_density_ref",
    "Potential power default PC (kW)": "power_expected_ref",
    "Lost Production to Downtime (kWh)": "lost_downtime_ref",
    "Lost Production to Curtailment (Total) (kWh)": "lost_curtail_ref",
}
# COLUMNS is a dictionary containing original column names as keys and shorter column names as values.

def find_header_row(path, marker="Date and time"):  # path is the path of the CSV file. marker is the text that identifies the header row.
    """Return the line number (starting at 0) of the line that contains the column names."""
    with open(path, encoding="utf-8") as f:
        for i, line in enumerate(f): #Reads the file line by line. enumerate() provides two things=> i: the line number, starting from 0. line: the actual text contained in that line.
            if marker in line: #If the marker text is found, the condition becomes True.
                return i       #Returns the line number where the marker is found. and terminate the function.
    raise ValueError(f"'{marker}' not found in {path}") #raise generates an exception. Executes only if the loop finishes without finding the marker.


def turbine_id_from_name(path): # Accepts the file path (path of the CSV file.) as an argument.
    """Get the turbine number from a file name such as 'Turbine_Data_Kelmarsh_3_...csv'."""
    match = re.search(r"Kelmarsh_(\d)_", Path(path).name) #This line performs three operations.
    # 1. Path(path).name: Extracts only the filename from the complete file path.Removes the directory information.
    # 2. re.search(): Searches for a particular text pattern in the filename.
    # 3. r"Kelmarsh_(\d)_": This is a regular expression pattern. the text Kelmarsh_, then one digit (\d), then _.
    # The r before the quotes means "raw string", so the backslash in \d is passed to the pattern as written.
    return int(match.group(1)) # match.group(1) extracts the first captured group, which is the turbine number.
    # Its value is initially a string, such as "3". int() converts it into an integer, 3. 


def load_turbine_file(path): 
    """Load one Turbine_Data file: keep the selected columns, short names, parsed timestamps."""
    header_row = find_header_row(path) # call the function and save the header row number. 
    df = pd.read_csv(path, skiprows=header_row, low_memory=False) #skiprows=header_row: Skips all rows before the actual header row.
    df.columns = df.columns.str.lstrip("# ").str.strip() # df.columns: Accesses all column names of the DataFrame.
    # .str.lstrip("# "): Removes any leading # characters and spaces from each column name.
    # .str.strip(): Removes any leading and trailing whitespace from each column name. 
    df = df[list(COLUMNS)].rename(columns=COLUMNS) # COLUMNS is a dictionary. list(COLUMNS): extracts its keys and converts them into a list.
    # .rename(columns=COLUMNS): It matches each original column name (key) with its corresponding new name (value).
    df["timestamp"] = pd.to_datetime(df["timestamp"]) #Covert the timestamp values into Pandas datetime format.   
    df.insert(0, "turbine_id", turbine_id_from_name(path)) # general format: df.insert(loc, column, value) 
    return df
    #Add a turbine identification column "turbine_id" so that we can distinguish data belonging to different turbines after combining their datasets.

def load_all_turbines(raw_dir, years): # raw_dir: Main directory containing your raw data folders. years: List of years for which we want to load data. 
    """Load all Turbine_Data files for the given years into one long table."""
    frames = [] # Creates an empty Python list named frames. It will store the individual DataFrames returned by load_turbine_file().
    for year in years:
        for path in sorted(Path(raw_dir, str(year)).glob("Turbine_Data_Kelmarsh_*.csv")): #This line finds all matching CSV files inside the folder of the current year.
            # Path() constructs a file/folder path. raw_dir represents the main raw data directory. str(year) converts the year into a string.
            # .glob("Turbine_Data_Kelmarsh_*.csv"): Searches for all files that match the pattern "Turbine_Data_Kelmarsh_*.csv" in the specified folder. * means any sequence of  characters
            # sorted(): Sorts the list of file paths in ascending order. The variable path stores the path of the current CSV file.
            frames.append(load_turbine_file(path)) # called the function and frames.append() adds the returned DataFrame to the frames list. 
    return pd.concat(frames, ignore_index=True) # ignore_index=True: Creates a new continuous index starting from 0, rather than retaining the original indexes of individual DataFrames.
# Combine / concatenate all processed turbine DataFrames into one large DataFrame.


def load_status_file(path, marker):
    """Load one Status file, keep all columns, add the turbine number."""
    header_row = find_header_row(path, marker=marker)
    df = pd.read_csv(path, skiprows=header_row, low_memory=False)
    df.columns = df.columns.str.lstrip("# ").str.strip()
    df.insert(0, "turbine_id", turbine_id_from_name(path))
    return df


def load_all_status(raw_dir, years, marker):
    """Load all Status files for the given years into one table."""
    frames = []
    for year in years:
        for path in sorted(Path(raw_dir, str(year)).glob("Status_Kelmarsh_*.csv")):
            frames.append(load_status_file(path, marker))
    return pd.concat(frames, ignore_index=True)