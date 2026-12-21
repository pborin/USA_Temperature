"""Hot in Here | Pedro da Rocha Borin | Computer Science I, 2024."""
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
import base64
import io
import json
import webbrowser

USE_MAP = True
ROOT = Path(__file__).resolve().parent


def resource(name):
    """Read from the extracted package or the repository’s bundled ZIP."""
    path = ROOT / name
    if path.is_file():
        return path.read_bytes()
    with ZipFile(ROOT / "Hot_in_Here.zip") as archive:
        return archive.read("Hot_in_Here/" + name)


df = pd.read_csv(io.BytesIO(resource("Max_Min.csv")), sep=r"\s+", header=None,
                 dtype={0: str}, na_values=[-99.90])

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


def USA_map():
    """Load the replacement selector without depending on any website."""
    return base64.b64encode(resource("assets/capital-stars.png")).decode("ascii")


coordinate_USA = json.loads(resource("assets/stars.json"))


# Function to calculate the Euclidean distance between two points
def calculate_distance(x1, y1, x2, y2):
    return math.sqrt((x2 - x1) ** 2 + (y2 - y1) ** 2)

wiggle_radius = 25


def find_state_by_click(x_click, y_click):
    """Pick the nearest star even when two search radii overlap."""
    closest = (None, None)
    best = float("inf")
    for state, coordinates in coordinate_USA.items():
        distance = calculate_distance(x_click, y_click, *coordinates)
        if distance <= wiggle_radius and distance < best:
            best = distance
            closest = (state, coordinates)
    return closest


def coordinate_input(answer):
    """Read the position in natural image pixels sent by the browser."""
    return float(answer["x"]), float(answer["y"])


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
    gdf = gpd.read_file(io.BytesIO(resource("assets/states.geojson")))
    gdf = gdf[~gdf["name"].isin(["Alaska", "Hawaii"])]

    # Merge the temperature data with the boundaries for both years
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


from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from queue import Queue, Empty
from threading import Thread
from secrets import token_urlsafe


def selector_page():
    """Display a local image and scale clicks to its native size."""
    image = USA_map()
    return """<!doctype html><html lang="en"><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>Hot in Here · Choose a state</title>
<style>
body{font:16px/1.4 system-ui;margin:0 auto;max-width:900px;color:#14344a;background:white}
#photo{display:block;cursor:crosshair;width:100%;height:auto;border-radius:7px}
p{margin:5px 0 8px}button{color:#154f80;background:white;border:1px solid #8ea7bd;
padding:6px 12px;border-radius:5px;font:inherit;cursor:pointer;margin-top:8px}
</style>
<p id="message" role="status">Click a star. For small northeastern states, use the stars on the right.</p>
<img id="photo" alt="Map of state capital stars" src="data:image/png;base64,""" + image + """">
<button id="keyboard">Type the state instead</button>
<script>
const photo = document.getElementById('photo');
const button = document.getElementById('keyboard');
const message = document.getElementById('message');
let waiting = false;
async function send(answer) {
  if (waiting) return;
  waiting = true;
  try {
    const response = await fetch(location.pathname, {
      method:'POST', headers:{'Content-Type':'application/json'}, body:JSON.stringify(answer)
    });
    if (!response.ok) throw Error('Request failed');
    const result = await response.json();
    message.textContent = result.message;
    if (result.done) {
      photo.hidden = true;
      photo.style.display = 'none';
      button.hidden = true;
    }
  } catch {
    message.textContent = 'This map has closed. Return to Python and run the comparison again.';
  } finally { waiting = false; }
}
photo.onclick = event => {
  const rect = photo.getBoundingClientRect();
  send({x:(event.clientX-rect.left)*photo.naturalWidth/rect.width,
        y:(event.clientY-rect.top)*photo.naturalHeight/rect.height});
};
button.onclick = () => send({keyboard:true});
</script></html>"""


def click_in_window():
    """Wait for one click from a local browser and return its state to Python."""
    picked = Queue()
    route = "/" + token_urlsafe(24)
    page = selector_page().encode("utf-8")

    class MapHandler(BaseHTTPRequestHandler):
        def log_message(self, *args):
            pass

        def reply(self, body, content_type):
            self.send_response(200)
            self.send_header("Content-Type", content_type + "; charset=utf-8")
            self.send_header("Cache-Control", "no-store")
            self.send_header("Referrer-Policy", "no-referrer")
            self.send_header("Content-Length", str(len(body)))
            self.end_headers()
            self.wfile.write(body)

        def do_GET(self):
            if self.path != route or self.headers.get("Host") != host:
                return self.send_error(404)
            self.reply(page, "text/html")

        def do_POST(self):
            if (self.path != route or self.headers.get("Host") != host
                    or self.headers.get("Origin") not in (None, "http://" + host)
                    or self.headers.get_content_type() != "application/json"):
                return self.send_error(403)
            try:
                length = int(self.headers.get("Content-Length", "0"))
                if not 0 < length < 512:
                    raise ValueError
                answer = json.loads(self.rfile.read(length))
                if not isinstance(answer, dict):
                    raise ValueError
                keyboard = answer.get("keyboard") is True
                name = None
                if not keyboard:
                    name, _ = find_state_by_click(*coordinate_input(answer))
            except (KeyError, ValueError, TypeError, OverflowError):
                return self.send_error(400)
            done = keyboard or name is not None
            if keyboard:
                message = "Return to Python to type the state."
            elif name:
                message = f"You selected {name}. Return to Python to enter both years."
            else:
                message = "Try again closer to a star, or use the keyboard."
            self.reply(json.dumps(dict(done=done, message=message)).encode(), "application/json")
            if done:
                picked.put(name)

    # Only this computer can reach the page. Shut it down after one choice.
    with ThreadingHTTPServer(("127.0.0.1", 0), MapHandler) as server:
        host = f"127.0.0.1:{server.server_port}"
        thread = Thread(target=server.serve_forever, args=(0.1,), daemon=True)
        thread.start()
        try:
            url = "http://" + host + route
            print("Choose a star in your browser, then return here for years.", url, flush=True)
            webbrowser.open(url)
            try:
                state = picked.get(timeout=180)
            except Empty:
                print("Map timed out. Please type the state instead.")
                state = None
        finally:
            server.shutdown()
            thread.join()
    return state


def select_state():
    if USE_MAP:
        try:
            state = click_in_window()
            if state:
                print("Selected", state)
                return state
        except (OSError, webbrowser.Error) as error:
            print("Map unavailable.", error)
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
