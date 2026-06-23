# Telangana College Mapping Dashboard

A premium, interactive Streamlit web application designed to visualize and analyze college spatial distributions across all 33 districts of Telangana, India.

---

## 🌟 Features
1. **Interactive KPI Summaries**: Displays key metrics including total colleges, districts covered, and the top district with the highest density of colleges.
2. **Dynamic Geographic Filters**: Sidebar filters to drill down data by:
   - Specific Districts
   - College Types (e.g., Government, Private)
3. **Accurate Area Visualization (Albers Equal-Area Conic Projection)**: 
   - A dedicated map tab reprojected using standard parallels optimized for Telangana:
     `+proj=aea +lat_1=16 +lat_2=19 +lat_0=18 +lon_0=79 +x_0=0 +y_0=0 +datum=WGS84 +units=m +no_defs`
   - Preserves accurate district size comparisons and overlays colleges as coordinates.
4. **Interactive Leaflet Map (Folium)**: Supports panning, zooming, and district hover states with detailed popups on marker clicks.
5. **Interactive Web Map (Plotly Express)**: Supports fully responsive mapping with tooltips.
6. **Data Explorer Table**: View, sort, search, and download the filtered college dataset as a CSV file.
7. **Robust Error Handling**: Automatically handles invalid coordinates, cleans/normalizes district names, and flags columns/data discrepancies.

---

## 📂 Project Structure
```
college_mapping/
│
├── app.py                # Main Streamlit dashboard source code
├── requirements.txt      # Python dependencies
├── sample_colleges.csv   # Pre-populated Telangana colleges dataset
└── README.md             # Setup and usage guide (this file)
```

---

## 📋 CSV Format
Your uploaded CSV must contain the following columns:
*   `college_name`: The name of the college.
*   `district`: The district name in Telangana (e.g., *Hyderabad*, *Medchal-Malkajgiri*, *Warangal*).
*   `latitude`: The latitude coordinate (e.g., `17.4497`).
*   `longitude`: The longitude coordinate (e.g., `78.6833`).
*   `college_type`: The classification of the college (e.g., *Government*, *Private*).

### Sample CSV Row:
```csv
college_name,district,latitude,longitude,college_type
Sreenidhi Institute of Science and Technology (SNIST),Medchal-Malkajgiri,17.4497,78.6833,Private
JNTU College of Engineering Hyderabad,Medchal-Malkajgiri,17.5023,78.3813,Government
```

---

## 🚀 How to Run the App Locally

### 1. Prerequisites
Ensure you have **Python 3.8+** installed on your system.

### 2. Clone/Copy Project Files
Create a local directory and verify it contains `app.py`, `requirements.txt`, and `sample_colleges.csv`.

### 3. Install Dependencies
Open your command terminal, navigate to the project directory, and install the required Python packages:
```bash
pip install -r requirements.txt
```

> [!NOTE]
> On Windows, compiling spatial libraries like `Fiona`, `pyproj`, or `GDAL` (dependencies of `geopandas` and `shapely`) can sometimes be tricky. If you encounter any binary installation issues, it is recommended to install python packages via a package manager like `conda` (Anaconda/Miniconda) or download pre-compiled wheels.
>
> **Installing with Conda (Recommended if pip encounters errors):**
> ```bash
> conda create -n telangana_map python=3.10 -y
> conda activate telangana_map
> conda install -c conda-forge geopandas shapely rtree streamlit pandas plotly folium jinja2 requests -y
> pip install streamlit-folium
> ```

### 4. Run the Dashboard
Activate your virtual environment and start the Streamlit server:
```bash
streamlit run app.py
```

The application will launch in your default web browser at `http://localhost:8501`.

---

## 🗺️ Administrative District Reference (33 Districts)
The GeoJSON boundaries match the following official districts of Telangana:
*   Adilabad, Bhadradri Kothagudem, Hyderabad, Jagitial, Jangaon, Jayashankar Bhupalapally, Jogulamba Gadwal, Kamareddy, Karimnagar, Khammam, Komarambheem Asifabad, Mahabubabad, Mahabubnagar, Mancherial, Medak, Medchal Malkajgiri, Mulugu, Nagarkurnool, Nalgonda, Narayanpet, Nirmal, Nizamabad, Peddapalli, Rajanna Sircilla, Rangareddy, Sangareddy, Siddipet, Suryapet, Vikarabad, Wanaparthy, Warangal Rural, Warangal Urban, Yadadri Bhuvanagiri.

*Note: The app contains a robust spelling mapper that automatically bridges hyphens, spacing, and alternate spellings (e.g. mapping "Jagtial" to "Jagitial", or "Hanamkonda" to "Warangal Urban").*
