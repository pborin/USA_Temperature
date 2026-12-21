# Hot in Here

**Pedro da Rocha Borin · Computer Science I · Augustana University · 2024**

[Python source](Final_Project.py) · [Jupyter notebook](Final_Project.ipynb) · [Download the restored class project](Hot_in_Here.zip) · [Run the project](#run-the-project)

How much do a state's winter lows and summer highs change from one year to another? For my first computer science class, I wanted someone to be able to explore that question by clicking a map.

I collected and cleaned monthly temperature data, recorded the location of each state capital on a map, and wrote a Python program that connected those two pieces. A click picked the state for a historical chart. Two years entered at the keyboard determined which maps to compare.

## Choose a state

![Clickable star layout with Alaska inset and callouts for the Northeast](assets/capital-stars.png)

*Preview of the new selector. Run the program to click a star. Stars on the right represent small northeastern states.*

## Comparing two years

![Four U.S. maps comparing the lowest monthly average lows and highest monthly average highs in 1960 and 2021](assets/maps.png)

*Recreated with the restored Python code. Read across each row from 1960 to 2021. Darker blues show colder lows and darker reds show hotter highs. Each row uses the same °F scale for both years.*

## A closer look at Missouri

![Original 2024 chart of Missouri temperatures from 1895 to 2023, with separate high and low observations and fitted curves](assets/missouri.png)

*This is the chart saved in my 2024 notebook.*

Each red dot is the highest of twelve monthly average highs. Each turquoise dot is the lowest of twelve monthly average lows. I fitted a fifth-degree polynomial to each series using scikit-learn. The dashed purple line sits halfway between the two fitted curves.

Those definitions matter. A single hot afternoon can set a daily record without making that month the warmest on average. The purple line also differs from a measured annual mean.

## What I learned

The part I remember best was getting Python to understand a click. I stored the pixel coordinates of the stars on a 640 × 480 map. For each click, I looped through the state capitals and calculated the distance to each one.

```python
def calculate_distance(x1, y1, x2, y2):
    return math.sqrt((x2 - x1) ** 2 + (y2 - y1) ** 2)
```

I gave the user 30 pixels of wiggle room. The loop returned the first capital within that radius, so the order of the states mattered when two circles overlapped. That small detail helped me understand how a loop's stopping condition affects the person using the program.

## Run the project

Download [Hot_in_Here.zip](Hot_in_Here.zip), extract it, and open a terminal in the extracted `Hot_in_Here` folder. You can also run the top-level files from a full repository checkout with the ZIP in place.

```bash
python -m pip install -r requirements.txt
python Final_Project.py
```

1. Click the **MO** star in the browser or select **Type the state instead**.
2. Return to Python and enter **1960** and **2021**.
3. Close the history chart if the plotting window pauses before showing the maps.

**Jupyter** — Open [Final_Project.ipynb](Final_Project.ipynb) in the project folder and run all cells. Use `USE_MAP = False` for keyboard input with a remote kernel. For a fixed example use `main("Missouri", 1960, 2021)`.

The map runs on a temporary local page. It converts each click to image pixels and sends those coordinates back to Python on your computer. My original distance formula still decides which state you chose. The new code picks the nearest star within 25 pixels and lets you retry a missed click. After three minutes it offers keyboard input.

## Data and credits

- **Temperatures** — In 2024, I pulled the temperature data for this project from the [National Weather Service](https://www.weather.gov/). I saved the monthly values in `Max_Min.csv` inside the class archive. I did not save the exact download URL.
- **Coverage** — The four maps cover the 48 contiguous states. The class code also supports an Alaska chart. Hawaii was outside the original state lookup. The program excludes incomplete 2024 data. The longest series runs from 1895 through 2023.
- **Maps** — For public distribution, I replaced the original third-party map image with a new star map drawn from [public-domain Natural Earth boundaries](https://www.naturalearthdata.com/about/terms-of-use/). [build_map.py](build_map.py) generates the image and [click coordinates](assets/stars.json) together. Capital locations are approximate and Alaska is shown at a different scale.

## About this edition

[Hot_in_Here.zip](Hot_in_Here.zip) contains the restored edition of my 2024 class project. In 2026, I used ChatGPT to help prepare the readable Python and notebook versions here. We fixed the [machine-specific file path](https://github.com/pborin/USA_Temperature/issues/2), replaced the incomplete shapefile with local GeoJSON, added keyboard input and year checks, and reversed the blue scale so colder values appear darker. The R adaptation is available separately in the GitHub repository.

I kept this project separate from **Hot in Here V2** so I could look back at how I first approached data cleaning, user input and visualization.
