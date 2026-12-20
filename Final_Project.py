"""Hot in Here | Pedro da Rocha Borin | CS I, 2024. See README for restoration notes."""
import pandas as pd
import matplotlib.pyplot as plt
import math
from sklearn.linear_model import LinearRegression
from sklearn.preprocessing import PolynomialFeatures
import numpy as np
import geopandas as gpd
import seaborn as sns
from pathlib import Path
from zipfile import ZipFile
import sys

ROOT = Path(__file__).resolve().parent
ARCHIVE = ROOT / "Hot_in_Here.zip"
INPUTS = ROOT / "Hot_in_Here"


# Load the CSV file with whitespace as the separator and specify data types
with ZipFile(ARCHIVE) as archive:
    with archive.open("Hot_in_Here/Max_Min.csv") as stream:
        df = pd.read_csv(stream, sep=r"\s+", header=None, dtype={0: str}, na_values=[-99.90])

# Assign column names if you have them (customize these names as needed)
df.columns = [f'Column_{i+1}' for i in range(df.shape[1])]

# Assign custom column names
df.columns = ['Regions', 'January', 'February', 'March', 'April', 'May', 'June', 'July', 'August', 'September', 'October', 'November', 'December']

# Drop rows where 'Regions' ends with '2024'
df = df[~df['Regions'].str.endswith('2024')]

# Separate the regions into State, Element Code, and Year.
df['State'] = df['Regions'].str[:3]
df['Element Code'] = df['Regions'].str[3:6]
df['Year'] = df['Regions'].str[6:10]

# Convert 'Year' to numeric (handle non-numeric values gracefully)
df['Year'] = pd.to_numeric(df['Year'], errors='coerce')  # Convert to integers (non-convertible values become NaN)

# Optional: Drop rows with invalid 'Year' (NaN)
df = df.dropna(subset=['Year'])

#Give the cordinate of each state to its number
state_code_dict = {
    '001': 'Alabama', '002': 'Arizona', '003': 'Arkansas', '004': 'California',
    '005': 'Colorado', '006': 'Connecticut', '007': 'Delaware', '008': 'Florida',
    '009': 'Georgia', '010': 'Idaho', '011': 'Illinois', '012': 'Indiana',
    '013': 'Iowa', '014': 'Kansas', '015': 'Kentucky', '016': 'Louisiana',
    '017': 'Maine', '018': 'Maryland', '019': 'Massachusetts', '020': 'Michigan',
    '021': 'Minnesota', '022': 'Mississippi', '023': 'Missouri', '024': 'Montana',
    '025': 'Nebraska', '026': 'Nevada', '027': 'New Hampshire', '028': 'New Jersey',
    '029': 'New Mexico', '030': 'New York', '031': 'North Carolina', '032': 'North Dakota',
    '033': 'Ohio', '034': 'Oklahoma', '035': 'Oregon', '036': 'Pennsylvania',
    '037': 'Rhode Island', '038': 'South Carolina', '039': 'South Dakota', '040': 'Tennessee',
    '041': 'Texas', '042': 'Utah', '043': 'Vermont', '044': 'Virginia', '045': 'Washington',
    '046': 'West Virginia', '047': 'Wisconsin', '048': 'Wyoming', '050': 'Alaska'}


#Give the cordinate for Max temp for that state to the Min temp to that state.
element_code = {'027': 'Max', '028':'Min'}

#Making the new colunm.
df['State'] = df['State'].map(state_code_dict)
df['Element Code'] = df['Element Code'].map(element_code)

# List of columns that contain the monthly temperature data
month_columns = ['January', 'February', 'March', 'April', 'May', 'June', 'July', 'August', 'September', 'October', 'November', 'December']

# Define a function to calculate the value based on Element Code
def calculate_temperature(row):
    if row['Element Code'] == 'Max':
        return row[month_columns].max()  # Get the highest value for Max
    elif row['Element Code'] == 'Min':
        return row[month_columns].min()  # Get the lowest value for Min
    else:
        return row['temperature_average']  # If neither Max nor Min, keep the existing value

# Apply the function to the DataFrame
df['temperature_average'] = df.apply(calculate_temperature, axis=1)


def USA_map(win):
    """Draw the optional class selector with John Zelle's graphics library."""
    image = gp.Image(gp.Point(320, 240), str(INPUTS / "USA2.png"))
    image.draw(win)
    return image


coordinate_USA = {'Alabama': [441.0, 264.0], 'Arizona': [150.0, 257.0], 'Arkansas': [367.0, 237.0], 'California': [58.0, 174.0], 'Colorado': [230.0, 175.0], 'Connecticut': [564.0, 114.0], 'Delaware': [545.0, 156.0], 'Florida': [470.0, 293.0], 'Georgia': [462.0, 246.0], 'Idaho': [122.0, 108.0], 'Illinois': [399.0, 175.0], 'Indiana': [429.0, 165.0], 'Iowa': [349.0, 148.0], 'Kansas': [328.0, 182.0], 'Kentucky': [449.0, 190.0], 'Louisiana': [385.0, 301.0], 'Maine': [582.0, 72.0], 'Maryland': [529.0, 158.0], 'Massachusetts': [578.0, 105.0], 'Michigan': [442.0, 126.0], 'Minnesota': [353.0, 103.0], 'Mississippi': [400.0, 276.0], 'Missouri': [366.0, 192.0], 'Montana': [168.0, 78.0], 'Nebraska': [314.0, 155.0], 'Nevada': [79.0, 164.0], 'New Hampshire': [572.0, 90.0], 'New Jersey': [549.0, 139.0], 'New Mexico': [218.0, 234.0], 'New York': [544.0, 102.0], 'North Carolina': [522.0, 206.0], 'North Dakota': [273.0, 77.0], 'Ohio': [466.0, 156.0], 'Oklahoma': [312.0, 234.0], 'Oregon': [60.0, 86.0], 'Pennsylvania': [528.0, 137.0], 'Rhode Island': [574.0, 114.0], 'South Carolina': [498.0, 232.0], 'South Dakota': [283.0, 112.0], 'Tennessee': [430.0, 218.0], 'Texas': [309.0, 304.0], 'Utah': [159.0, 157.0], 'Vermont': [555.0, 81.0], 'Virginia': [526.0, 181.0], 'Washington': [65.0, 56.0], 'West Virginia': [485.0, 176.0], 'Wisconsin': [393.0, 121.0], 'Wyoming': [231.0, 152.0], 'Alaska': [165.0, 424.0]}


# Function to calculate the Euclidean distance between two points
def calculate_distance(x1, y1, x2, y2):
    return math.sqrt((x2 - x1) ** 2 + (y2 - y1) ** 2)

# Define the wiggle room radius (in pixels)
wiggle_radius = 30  # Adjust this value as needed


# Function to find the state based on the click coordinates
def find_state_by_click(x_click, y_click):
    for state, coordinates in coordinate_USA.items():
        x_state, y_state = coordinates
        distance = calculate_distance(x_click, y_click, x_state, y_state)
        if distance <= wiggle_radius:
            return state, coordinates
    return None, None  # Return None if no state is found


# Function to ask for the input of the user
def coordinate_input(win):
    '''
    Ask for the input of the user
    Get the coordinates that the user clicked and use the library for the capitals of the states
    (use graphics for that)
    '''
    p1 = win.getMouse()  # Wait for the user to click
    p1x = p1.getX()  # Get the x-coordinate of the click
    p1y = p1.getY()  # Get the y-coordinate of the click
    location = (p1x, p1y)

    # Return the location of the mouse click
    return location


def split (df, state_name):
    return df[df['State'] == state_name]


def plt_state(choose_data, state, degree=5):
    '''
    Get the state that was selected by the user
    Define X and Y for the plot
    Plot the state with polynomial regression lines, one for 'Max' and one for 'Min'
    '''
    # Filter the data for 'Max' and 'Min' temperatures
    max_temp_data = choose_data[choose_data['Element Code'] == 'Max']
    min_temp_data = choose_data[choose_data['Element Code'] == 'Min']

    # Define X and Y for the 'Max' temperature
    y_max = max_temp_data['temperature_average'].values
    X_max = max_temp_data['Year'].values.reshape(-1, 1)

    # Define X and Y for the 'Min' temperature
    y_min = min_temp_data['temperature_average'].values
    X_min = min_temp_data['Year'].values.reshape(-1, 1)

    # Fit polynomial regression for 'Max' temperature
    poly_max = PolynomialFeatures(degree=degree)
    X_max_poly = poly_max.fit_transform(X_max)
    poly_reg_max = LinearRegression()
    poly_reg_max.fit(X_max_poly, y_max)

    # Fit polynomial regression for 'Min' temperature
    poly_min = PolynomialFeatures(degree=degree)
    X_min_poly = poly_min.fit_transform(X_min)
    poly_reg_min = LinearRegression()
    poly_reg_min.fit(X_min_poly, y_min)

    # Generate a smooth range of years for plotting the curves
    year_range = np.linspace(X_max.min(), X_max.max(), 500).reshape(-1, 1)
    y_max_smooth = poly_reg_max.predict(poly_max.transform(year_range))
    y_min_smooth = poly_reg_min.predict(poly_min.transform(year_range))

    y_avg_smooth = (y_max_smooth + y_min_smooth) / 2

    # Plot scatter points for 'Max' and 'Min' temperatures
    plt.scatter(X_max, y_max, color='#C24641', alpha=0.5, label='Max Temperature Data')
    plt.scatter(X_min, y_min, color='#81D8D0', alpha=0.5, label='Min Temperature Data')

    # Plot the polynomial regression lines for 'Max' and 'Min'
    plt.plot(year_range, y_max_smooth, color='#990012', label=f'Max Temperature')
    plt.plot(year_range, y_min_smooth, color='#004225', label=f'Min Temperature')


    plt.plot(year_range, y_avg_smooth, color='purple', label='Average Temperature Fit', linestyle='--')
    # Title, labels, and grid
    plt.title(f'Temperature Trends Over Time in {state}')
    plt.ylabel('Temperature Range (ºF)')
    plt.xlabel('Year')
    plt.grid(True)

    # Display the legend
    plt.legend(loc='upper left', bbox_to_anchor=(1, 1))

    # Show the plot
    plt.show()

    return


def temp_plot(old, new):
    # Convert 'Year' column to numeric type, coercing errors to NaN
    df['Year'] = pd.to_numeric(df['Year'], errors='coerce')

    # Filter the data by 'Element Code' for Max and Min temperatures
    max_temp_data = df[df['Element Code'] == 'Max']
    min_temp_data = df[df['Element Code'] == 'Min']

    # Filter for the specific years (old and new)
    old_min = min_temp_data[min_temp_data['Year'] == old]
    new_min = min_temp_data[min_temp_data['Year'] == new]
    old_max = max_temp_data[max_temp_data['Year'] == old]
    new_max = max_temp_data[max_temp_data['Year'] == new]

    # The original .shp lacked companion files. Use local Natural Earth polygons.
    gdf = gpd.read_file(ROOT / "assets" / "states.geojson")
    gdf = gdf[~gdf["name"].isin(["Alaska", "Hawaii"])]

    # Merge the temperature data with the shapefile for both years
    merged_old_min = gdf.merge(old_min[['State', 'temperature_average']], left_on='name', right_on='State', how='left')
    merged_new_min = gdf.merge(new_min[['State', 'temperature_average']], left_on='name', right_on='State', how='left')
    merged_old_max = gdf.merge(old_max[['State', 'temperature_average']], left_on='name', right_on='State', how='left')
    merged_new_max = gdf.merge(new_max[['State', 'temperature_average']], left_on='name', right_on='State', how='left')

    # Set color maps for min and max temperature data
    cmap_min = sns.color_palette("Blues_r", as_cmap=True)
    cmap_max = sns.color_palette("Reds", as_cmap=True)

    # Standardize the color scales:
    min_scale = (-10, 30)  # Min temperature color scale range
    max_scale = (78, 110)  # Max temperature color scale range

    # Create subplots for min and max temperatures of both years
    fig, axs = plt.subplots(2, 2, figsize=(16, 10))  # 2x2 grid of subplots

    # Plot min temperature maps with a standard color scale
    merged_old_min.plot(
        column='temperature_average',
        cmap=cmap_min,
        linewidth=0.8,
        ax=axs[0, 0],
        edgecolor='1',
        legend=True,
        vmin=min_scale[0],  # Standardize min temperature color scale
        vmax=min_scale[1]   # Standardize min temperature color scale
    )
    axs[0, 0].set_title(f'Min Temperature Map of the USA ({old})', fontsize=16)

    merged_new_min.plot(
        column='temperature_average',
        cmap=cmap_min,
        linewidth=0.8,
        ax=axs[0, 1],
        edgecolor='1',
        legend=True,
        vmin=min_scale[0],  # Standardize min temperature color scale
        vmax=min_scale[1]   # Standardize min temperature color scale
    )
    axs[0, 1].set_title(f'Min Temperature Map of the USA ({new})', fontsize=16)

    # Plot max temperature maps with a standard color scale
    merged_old_max.plot(
        column='temperature_average',
        cmap=cmap_max,
        linewidth=0.8,
        ax=axs[1, 0],
        edgecolor='1',
        legend=True,
        vmin=max_scale[0],  # Standardize max temperature color scale
        vmax=max_scale[1]   # Standardize max temperature color scale
    )
    axs[1, 0].set_title(f'Max Temperature Map of the USA ({old})', fontsize=16)

    merged_new_max.plot(
        column='temperature_average',
        cmap=cmap_max,
        linewidth=0.8,
        ax=axs[1, 1],
        edgecolor='1',
        legend=True,
        vmin=max_scale[0],  # Standardize max temperature color scale
        vmax=max_scale[1]   # Standardize max temperature color scale
    )
    axs[1, 1].set_title(f'Max Temperature Map of the USA ({new})', fontsize=16)

    for ax in axs.flat:
        ax.set_axis_off()
    plt.tight_layout()
    plt.show()


def select_state():
    """Use the original classroom map when extracted, with a text fallback."""
    global gp
    if (INPUTS / "graphics.py").is_file() and (INPUTS / "USA2.png").is_file():
        sys.path.insert(0, str(INPUTS))
        try:
            import graphics as gp
            win = gp.GraphWin("USA Map", 640, 480)
            try:
                image = USA_map(win)
                state, _ = find_state_by_click(*coordinate_input(win))
                if state:
                    print("Selected", state)
                    return state
            finally:
                win.close()
        except Exception as error:
            print("The optional map could not open.", error)
        finally:
            sys.path.pop(0)
    while True:
        state = input("Type a state name, such as Missouri > ").strip().title()
        if state in state_code_dict.values():
            return state
        print("Choose a state from the original project. Hawaii is unavailable.")


def main(state=None, old=None, new=None):
    state = state or select_state()
    chosen = split(df, state).dropna(subset=["temperature_average"])
    years = set(chosen.groupby("Year")["Element Code"].nunique().loc[lambda x: x == 2].index)
    if len(years) < 2:
        raise ValueError("No comparable years for this state.")
    if state == "Alaska":
        print("Alaska appears in the state chart only. Maps cover the contiguous U.S.")
    if old is None or new is None:
        while True:
            try:
                old = int(input(f"Earlier year ({min(years)}–{max(years)-1}) > "))
                new = int(input("Later year > "))
                if old in years and new in years and old < new:
                    break
            except ValueError:
                pass
            print("Choose two available years, earlier first.")
    if old not in years or new not in years or old >= new:
        raise ValueError("Choose two available years, earlier first.")
    plt_state(chosen, state)
    temp_plot(old, new)


if __name__ == "__main__":
    main()
