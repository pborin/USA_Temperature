# Hot in Here

**Pedro da Rocha Borin · Computer Science I · Augustana University · 2024**

[Python source](Final_Project.py) · [Jupyter notebook](Final_Project.ipynb) · [Original class submission](Hot_in_Here.zip) · [Run the project](#run-the-project)

How much do a state's winter lows and summer highs change from one year to another? For my first computer science class, I wanted someone to be able to explore that question by clicking a map.

I collected and cleaned monthly temperature data, recorded the location of each state capital on a map, and wrote a Python program that connected those two pieces. A click picked the state for a historical chart. Two years entered at the keyboard determined which maps to compare.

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

Download the repository with **Code → Download ZIP**, extract it, and open a terminal in the repository folder. Keep the inner `Hot_in_Here.zip` in place. Python reads the temperature table directly from it.

```bash
python -m pip install -r requirements.txt
python Final_Project.py
```

1. Enter **Missouri** at the state prompt.
2. Enter **1960** and **2021** when prompted.
3. Close the state chart to see the four maps if your plotting window pauses the program.

**Jupyter** — Open [Final_Project.ipynb](Final_Project.ipynb) from the repository folder and run all cells. The last cell runs the example above. Change the arguments or use `main()` for the prompts.

**Original click selector** — To try the 2024 experience on a desktop with Tkinter, also extract the inner ZIP so `Hot_in_Here/graphics.py` and `Hot_in_Here/USA2.png` sit together under the repository root. Run the top-level script and click a capital star. Keyboard input is available if the window cannot open.

## Data and credits

- **Temperatures** — In 2024, I pulled the temperature data for this project from the [National Weather Service](https://www.weather.gov/). I saved the monthly values in `Max_Min.csv` inside the class archive. I did not save the exact download URL.
- **Coverage** — The four maps cover the 48 contiguous states. The class code also supports an Alaska chart. Hawaii was outside the original state lookup. The program excludes incomplete 2024 data. The longest series runs from 1895 through 2023.
- **Maps** — The restored version uses [Natural Earth](https://www.naturalearthdata.com/about/terms-of-use/) state boundaries. The original star map (`USA2.png`) in the class archive came from the [50 US State Capitals Map Quiz](https://freestudymaps.com/quizzes/50-us-state-capitals-map-quiz) on Free Study Maps. I used the stars to record the capital coordinates for my click selector. I have not confirmed permission to redistribute the image. See the [Free Study Maps terms](https://freestudymaps.com/terms).
- **Graphics** — John Zelle wrote the `graphics.py` library used for the original selector. Its license notice is included in the archived source.

## About this edition

[Hot_in_Here.zip](Hot_in_Here.zip) preserves my class submission. In 2026, I used ChatGPT to help prepare the readable Python and notebook versions here. We fixed the [machine-specific file path](https://github.com/pborin/USA_Temperature/issues/2), replaced the incomplete shapefile with local GeoJSON, added keyboard input and year checks, and reversed the blue scale so colder values appear darker. The [RStudio file](RStudio) is a later R adaptation.

I kept this project separate from **Hot in Here V2** so I could look back at how I first approached data cleaning, user input and visualization.
