import streamlit as st
import pandas as pd
import geopandas as gpd
import matplotlib.pyplot as plt
import plotly.express as px
import folium
from streamlit_folium import st_folium
import requests
import json
import os
from shapely.geometry import Point
import urllib.parse

# Page configuration
st.set_page_config(
    page_title="Telangana College Mapping Dashboard",
    page_icon="🎓",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom CSS for Premium Design & Aesthetics
st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Outfit:wght@300;400;500;600;700;800&family=Plus+Jakarta+Sans:wght@300;400;500;600;700&display=swap');

/* Main Container */
html, body, [data-testid="stAppViewContainer"] {
    background-color: #0b0c10;
    color: #c5c6c7;
    font-family: 'Plus Jakarta Sans', sans-serif;
}

/* Sidebar container */
[data-testid="stSidebar"] {
    background-color: #1f2833;
    border-right: 1px solid #1f2833;
}

/* Header Text styling */
h1, h2, h3, h4, h5, h6 {
    font-family: 'Outfit', sans-serif;
    color: #ffffff !important;
    font-weight: 700;
}

/* Sidebar Title and Text */
[data-testid="stSidebar"] h1, [data-testid="stSidebar"] h2, [data-testid="stSidebar"] h3 {
    color: #66fcf1 !important;
}

/* Alert Boxes and Messages */
div.stAlert {
    background-color: #1f2833;
    border: 1px solid #45f3ff;
    color: #ffffff;
    border-radius: 12px;
}

/* Custom KPI Card Styling */
.kpi-card {
    background: linear-gradient(135deg, #1f2833 0%, #0b0c10 100%);
    border: 1px solid #45f3ff;
    border-radius: 16px;
    padding: 22px;
    text-align: center;
    box-shadow: 0 4px 20px rgba(0, 252, 241, 0.05);
    transition: all 0.3s ease;
    margin-bottom: 20px;
}

.kpi-card:hover {
    transform: translateY(-5px);
    box-shadow: 0 8px 30px rgba(69, 243, 255, 0.15);
    border-color: #66fcf1;
}

.kpi-value {
    font-size: 2.2rem;
    font-weight: 800;
    color: #66fcf1;
    background: linear-gradient(to right, #66fcf1, #45f3ff);
    -webkit-background-clip: text;
    -webkit-text-fill-color: transparent;
    margin-bottom: 6px;
}

.kpi-label {
    font-size: 0.85rem;
    color: #a8a9ad;
    text-transform: uppercase;
    letter-spacing: 0.08em;
    font-weight: 600;
}

/* Custom Tab styling */
.stTabs [data-baseweb="tab-list"] {
    gap: 12px;
    background-color: #1f2833;
    padding: 8px;
    border-radius: 14px;
    border: 1px solid #45f3ff;
}

.stTabs [data-baseweb="tab"] {
    height: 44px;
    border-radius: 8px;
    background-color: transparent;
    border: none;
    color: #c5c6c7;
    font-weight: 600;
    transition: all 0.2s ease;
    font-family: 'Outfit', sans-serif;
}

.stTabs [aria-selected="true"] {
    background: linear-gradient(to right, #66fcf1, #45f3ff) !important;
    color: #0b0c10 !important;
    box-shadow: 0 4px 12px rgba(102, 252, 241, 0.3);
}

/* Interactive elements */
.stButton>button {
    background: linear-gradient(to right, #66fcf1, #45f3ff);
    color: #0b0c10;
    font-weight: 600;
    border-radius: 8px;
    border: none;
    transition: all 0.3s ease;
}

.stButton>button:hover {
    background: linear-gradient(to right, #45f3ff, #66fcf1);
    box-shadow: 0 4px 15px rgba(69, 243, 255, 0.4);
    color: #0b0c10;
}

/* Tables styling */
[data-testid="stTable"] {
    background-color: #1f2833;
    border-radius: 12px;
    border: 1px solid #2e3b4e;
}
</style>
""", unsafe_allow_html=True)

# Spelling mapping dictionary for robust district name matching
DISTRICT_MAPPING = {
    "jagtial": "Jagitial",
    "jagitial": "Jagitial",
    "jayashankar bhupalpally": "Jayashankar Bhupalapally",
    "jayashankar bhupalapally": "Jayashankar Bhupalapally",
    "jayashankar bhupalpalli": "Jayashankar Bhupalapally",
    "kumuram bheem": "Komarambheem Asifabad",
    "kumurambheem asifabad": "Komarambheem Asifabad",
    "komarambheem asifabad": "Komarambheem Asifabad",
    "komaram bheem asifabad": "Komarambheem Asifabad",
    "asifabad": "Komarambheem Asifabad",
    "medchal-malkajgiri": "Medchal Malkajgiri",
    "medchal malkajgiri": "Medchal Malkajgiri",
    "hanamkonda": "Warangal Urban",
    "warangal": "Warangal Rural",
    "warangal rural": "Warangal Rural",
    "warangal urban": "Warangal Urban",
    "yadadri bhuvanagiri": "Yadadri Bhuvanagiri",
    "bhongir": "Yadadri Bhuvanagiri",
    "yadadri": "Yadadri Bhuvanagiri",
    "gadwal": "Jogulamba Gadwal",
    "jogulamba gadwal": "Jogulamba Gadwal",
    "kothagudem": "Bhadradri Kothagudem",
    "bhadradri kothagudem": "Bhadradri Kothagudem",
    "sircilla": "Rajanna Sircilla",
    "rajanna sircilla": "Rajanna Sircilla",
    "bhupalpally": "Jayashankar Bhupalapally",
    "mulugu": "Mulugu",
    "kamareddy": "Kamareddy",
    "karimnagar": "Karimnagar",
    "khammam": "Khammam",
    "mahabubabad": "Mahabubabad",
    "mahabubnagar": "Mahabubnagar",
    "mancherial": "Mancherial",
    "medak": "Medak",
    "nagarkurnool": "Nagarkurnool",
    "nalgonda": "Nalgonda",
    "narayanpet": "Narayanpet",
    "nirmal": "Nirmal",
    "nizamabad": "Nizamabad",
    "peddapalli": "Peddapalli",
    "rangareddy": "Rangareddy",
    "sangareddy": "Sangareddy",
    "siddipet": "Siddipet",
    "suryapet": "Suryapet",
    "vikarabad": "Vikarabad",
    "wanaparthy": "Wanaparthy",
    "hyderabad": "Hyderabad",
    "adilabad": "Adilabad"
}

# Cache GeoJSON download
@st.cache_data
def load_telangana_geojson():
    # Primary URL: gpavanb1's Telangana boundaries with 33 districts
    url = "https://raw.githubusercontent.com/gpavanb1/Telangana-Visualisation/master/data/Telangana.geojson"
    cache_file = "telangana_districts_33.json"
    
    # Try local cache first
    if os.path.exists(cache_file):
        try:
            with open(cache_file, "r", encoding="utf-8") as f:
                geojson_data = json.load(f)
            gdf = gpd.read_file(cache_file)
            return geojson_data, gdf
        except Exception as e:
            st.warning(f"Error loading cached GeoJSON: {e}. Attempting download.")
            
    # Try downloading
    try:
        response = requests.get(url, timeout=15)
        if response.status_code == 200:
            geojson_data = response.json()
            # Save cache
            with open(cache_file, "w", encoding="utf-8") as f:
                json.dump(geojson_data, f)
            gdf = gpd.read_file(cache_file)
            return geojson_data, gdf
        else:
            raise Exception(f"HTTP error {response.status_code}")
    except Exception as e:
        st.error(f"Failed to fetch Telangana boundaries online: {e}")
        # Try finding standard locations or return none
        return None, None

def match_district_name(csv_name, geojson_names):
    if not isinstance(csv_name, str):
        return None
    cleaned = csv_name.strip().lower()
    
    # Check mapping dictionary
    if cleaned in DISTRICT_MAPPING:
        return DISTRICT_MAPPING[cleaned]
    
    # Direct case-insensitive match
    for name in geojson_names:
        if name.lower() == cleaned:
            return name
            
    # Substring match
    for name in geojson_names:
        if name.lower() in cleaned or cleaned in name.lower():
            return name
            
    return None

# Sidebar Content
st.sidebar.markdown("# 🎓 Telangana College Mapping")
st.sidebar.markdown("---")

# Main Title
st.title("🎓 Telangana College Mapping Dashboard")
st.markdown("A premium spatial analytics dashboard visualizing college distributions across the 33 districts of Telangana.")
st.markdown("---")

# Step 1: Load GeoJSON Boundaries
geojson_data, boundaries_gdf = load_telangana_geojson()

# Allow uploading custom GeoJSON if the default download fails or user wants to override
if boundaries_gdf is None:
    st.warning("⚠️ Could not load Telangana boundary map online. Please upload a custom Telangana districts GeoJSON file to proceed.")
    uploaded_geojson = st.sidebar.file_uploader("Upload District GeoJSON File", type=["json", "geojson"])
    if uploaded_geojson:
        try:
            geojson_data = json.load(uploaded_geojson)
            # Save temp file to load with GeoPandas
            with open("temp_upload.json", "w") as f:
                json.dump(geojson_data, f)
            boundaries_gdf = gpd.read_file("temp_upload.json")
            st.success("Successfully loaded uploaded GeoJSON boundaries!")
        except Exception as e:
            st.error(f"Error parsing uploaded GeoJSON: {e}")
else:
    # Option to upload custom GeoJSON if needed
    with st.sidebar.expander("Custom GeoJSON Map Settings"):
        uploaded_geojson = st.file_uploader("Override District GeoJSON (Optional)", type=["json", "geojson"])
        if uploaded_geojson:
            try:
                geojson_data = json.load(uploaded_geojson)
                with open("temp_upload.json", "w") as f:
                    json.dump(geojson_data, f)
                boundaries_gdf = gpd.read_file("temp_upload.json")
                st.success("Custom GeoJSON boundaries loaded successfully!")
            except Exception as e:
                st.error(f"Error parsing custom GeoJSON: {e}")

# Validate boundary dataframe structure
geojson_district_col = None
if boundaries_gdf is not None:
    # Identify district column
    for col in ['D_NAME', 'district', 'district_name', 'dist_name', 'name', 'NAME_2', 'DISTRICT', 'DIST_NAME']:
        if col in boundaries_gdf.columns:
            geojson_district_col = col
            break
    if not geojson_district_col:
        # Fallback to first string column
        for col in boundaries_gdf.columns:
            if boundaries_gdf[col].dtype == 'object' and col != 'geometry':
                geojson_district_col = col
                break

# Step 2: Upload CSV
st.sidebar.markdown("### 📊 College Data Source")
uploaded_csv = st.sidebar.file_uploader("Upload College CSV File", type=["csv"])

# Load default sample data if no file is uploaded
colleges_df = None
using_sample = False

if uploaded_csv is not None:
    try:
        colleges_df = pd.read_csv(uploaded_csv)
        # Check required columns
        required_cols = ['college_name', 'district', 'latitude', 'longitude', 'college_type']
        missing_cols = [col for col in required_cols if col not in colleges_df.columns]
        
        if missing_cols:
            st.error(f"❌ Missing columns in CSV: **{', '.join(missing_cols)}**")
            st.markdown("""
            **Required CSV Columns:**
            - `college_name` (Text)
            - `district` (Text, Telangana district name)
            - `latitude` (Decimal, e.g. 17.4497)
            - `longitude` (Decimal, e.g. 78.6833)
            - `college_type` (Text, e.g. Government, Private)
            """)
            colleges_df = None
        else:
            st.sidebar.success("Successfully loaded CSV file!")
    except Exception as e:
        st.error(f"❌ Error reading CSV file: {e}")
        colleges_df = None
else:
    # Fallback to local sample CSV if it exists
    sample_path = "sample_colleges.csv"
    if os.path.exists(sample_path):
        colleges_df = pd.read_csv(sample_path)
        using_sample = True
        st.sidebar.info("ℹ️ Using bundled sample college dataset. Upload your own CSV above to visualize your data.")
    else:
        st.info("👋 Welcome! Please upload a CSV containing your college data in the sidebar to visualize.")

# Proceed if data is successfully loaded
if colleges_df is not None and boundaries_gdf is not None:
    # 1. Clean Data & Validate Coordinates
    colleges_df = colleges_df.dropna(subset=['latitude', 'longitude', 'district'])
    
    # Coordinate validation check
    valid_coords = (colleges_df['latitude'] >= 15.0) & (colleges_df['latitude'] <= 21.0) & \
                   (colleges_df['longitude'] >= 77.0) & (colleges_df['longitude'] <= 82.0)
    invalid_rows = colleges_df[~valid_coords]
    
    if len(invalid_rows) > 0:
        st.warning(f"⚠️ Filtered out {len(invalid_rows)} colleges with invalid/out-of-bounds coordinates for Telangana. Coordinate limits are Latitude: [15.0 - 21.0], Longitude: [77.0 - 82.0].")
        colleges_df = colleges_df[valid_coords]

    # Map district names to match GeoJSON exactly
    geojson_districts = list(boundaries_gdf[geojson_district_col].unique())
    colleges_df['matched_district'] = colleges_df['district'].apply(lambda x: match_district_name(x, geojson_districts))
    
    # Handle unmatched districts
    unmatched_df = colleges_df[colleges_df['matched_district'].isna()]
    if len(unmatched_df) > 0:
        unmatched_names = unmatched_df['district'].unique()
        with st.expander(f"⚠️ Unmatched Districts Warning ({len(unmatched_names)} districts mismatched)"):
            st.write("The following district names in the CSV could not be matched to the GeoJSON boundary map:")
            st.write(", ".join([f"'{name}'" for name in unmatched_names]))
            st.write("Ensure they are spelled according to the standard 33 districts of Telangana.")
        
        # Keep only matched rows for mapping
        colleges_df = colleges_df.dropna(subset=['matched_district'])

    # 2. Filters
    st.sidebar.markdown("### 🔍 Filter Options")
    
    # District Filter
    available_districts = sorted(list(colleges_df['matched_district'].unique()))
    selected_districts = st.sidebar.multiselect(
        "Select Districts",
        options=["All Districts"] + available_districts,
        default="All Districts"
    )
    
    # College Type Filter
    available_types = sorted(list(colleges_df['college_type'].unique()))
    selected_types = st.sidebar.multiselect(
        "Select College Types",
        options=["All Types"] + available_types,
        default="All Types"
    )
    
    # Apply Filters to College Dataset
    filtered_df = colleges_df.copy()
    if "All Districts" not in selected_districts and len(selected_districts) > 0:
        filtered_df = filtered_df[filtered_df['matched_district'].isin(selected_districts)]
    if "All Types" not in selected_types and len(selected_types) > 0:
        filtered_df = filtered_df[filtered_df['college_type'].isin(selected_types)]
        
    # Aggregate College Counts per District (for Choropleth)
    # We aggregate on BOTH filtered and unfiltered data to show mapping context
    district_counts = filtered_df.groupby('matched_district').size().reset_index(name='college_count')
    
    # Merge aggregations back with boundaries_gdf
    # Use left join so districts with 0 colleges are still drawn
    merged_gdf = boundaries_gdf.merge(
        district_counts, 
        left_on=geojson_district_col, 
        right_on='matched_district', 
        how='left'
    )
    merged_gdf['college_count'] = merged_gdf['college_count'].fillna(0).astype(int)

    # 3. Summary Cards (KPIs)
    total_colleges = len(filtered_df)
    districts_covered = filtered_df['matched_district'].nunique()
    
    if not district_counts.empty:
        top_district_row = district_counts.loc[district_counts['college_count'].idxmax()]
        top_district_name = top_district_row['matched_district']
        top_district_count = top_district_row['college_count']
        top_district_display = f"{top_district_name} ({top_district_count})"
    else:
        top_district_display = "N/A"

    kpi1, kpi2, kpi3 = st.columns(3)
    
    with kpi1:
        st.markdown(f"""
        <div class="kpi-card">
            <div class="kpi-value">{total_colleges}</div>
            <div class="kpi-label">Total Colleges</div>
        </div>
        """, unsafe_allow_html=True)
        
    with kpi2:
        st.markdown(f"""
        <div class="kpi-card">
            <div class="kpi-value">{districts_covered} / 33</div>
            <div class="kpi-label">Districts Covered</div>
        </div>
        """, unsafe_allow_html=True)
        
    with kpi3:
        st.markdown(f"""
        <div class="kpi-card">
            <div class="kpi-value">{top_district_display}</div>
            <div class="kpi-label">Top District (Colleges)</div>
        </div>
        """, unsafe_allow_html=True)

    # 4. Map Visualizations
    st.markdown("### 🗺️ Geographic Visualizations")
    
    # Creating Tabs for maps
    tab_albers, tab_folium, tab_plotly = st.tabs([
        "📐 Albers Equal-Area Conic Projection (Static Map)", 
        "🌐 Folium Interactive Map", 
        "📊 Plotly Express Map"
    ])
    
    # TAB 1: Albers Equal-Area Conic Projection Map
    with tab_albers:
        st.markdown("#### Telangana District Boundaries in Albers Equal-Area Conic Projection")
        st.markdown("This projection preserves district area sizes accurately, preventing visual shape distortions common in web map projections.")
        
        # Albers Equal-Area Conic CRS for Telangana (Standard parallels 16N & 19N, Origin 18N, Central Meridian 79E)
        # +proj=aea +lat_1=16 +lat_2=19 +lat_0=18 +lon_0=79 +x_0=0 +y_0=0 +datum=WGS84 +units=m +no_defs
        albers_crs = "+proj=aea +lat_1=16 +lat_2=19 +lat_0=18 +lon_0=79 +x_0=0 +y_0=0 +datum=WGS84 +units=m +no_defs"
        
        try:
            # Reproject boundaries GeoDataFrame
            projected_boundaries = merged_gdf.to_crs(albers_crs)
            
            # Convert colleges to GeoDataFrame and reproject
            geometry = [Point(xy) for xy in zip(filtered_df['longitude'], filtered_df['latitude'])]
            colleges_gdf = gpd.GeoDataFrame(filtered_df, geometry=geometry, crs="EPSG:4326")
            projected_colleges = colleges_gdf.to_crs(albers_crs)
            
            # Matplotlib Plotting
            fig, ax = plt.subplots(figsize=(12, 10), facecolor='#0b0c10')
            ax.set_facecolor('#0b0c10')
            
            # Plot Choropleth
            projected_boundaries.plot(
                column='college_count',
                cmap='viridis',
                edgecolor='#2e3b4e',
                linewidth=0.8,
                legend=True,
                legend_kwds={
                    'label': "Number of Colleges",
                    'orientation': "horizontal",
                    'shrink': 0.6,
                    'pad': 0.05
                },
                ax=ax,
                missing_kwds={
                    "color": "#1f2833",
                    "edgecolor": "#2e3b4e",
                    "label": "No colleges data"
                }
            )
            
            # Overlay college points as markers
            if not projected_colleges.empty:
                # Color code points by college type
                types = projected_colleges['college_type'].unique()
                colors = ['#ff007f', '#00ffcc', '#ffff00', '#ffaa00', '#aa00ff']
                color_map = {t: colors[i % len(colors)] for i, t in enumerate(types)}
                
                for t, group in projected_colleges.groupby('college_type'):
                    group.plot(
                        ax=ax,
                        color=color_map[t],
                        markersize=35,
                        label=t,
                        edgecolor='white',
                        linewidth=0.5,
                        alpha=0.85
                    )
                ax.legend(facecolor='#1f2833', edgecolor='#45f3ff', labelcolor='white', loc='upper right')
            
            # Add District Labels on Centroids
            for idx, row in projected_boundaries.iterrows():
                centroid = row['geometry'].centroid
                # Only label if there is valid geometry
                if not centroid.is_empty:
                    ax.text(
                        centroid.x, 
                        centroid.y, 
                        row[geojson_district_col], 
                        fontsize=7.5, 
                        ha='center', 
                        va='center', 
                        color='white',
                        weight='semibold',
                        bbox=dict(boxstyle="round,pad=0.2", fc="#0b0c10", ec="none", alpha=0.5)
                    )
            
            # Title & Clean Spines
            ax.axis('off')
            ax.set_title("Choropleth (Albers Equal-Area Conic) & College Points Overlay", color='white', fontsize=14, pad=15)
            
            # Style legend colorbar text to match dashboard
            fig.axes[-1].tick_params(colors='white')
            fig.axes[-1].xaxis.label.set_color('white')
            
            st.pyplot(fig)
            
        except Exception as e:
            st.error(f"Could not render Albers map projection: {e}")
            st.info("Check that you have GeoPandas, Matplotlib, and Shapely installed correctly.")

    # TAB 2: Folium Interactive Map
    with tab_folium:
        st.markdown("#### Folium Interactive Leaflet Map")
        st.markdown("Hover over districts to view college counts, and click on college points to view additional details.")
        
        # Center coordinates for Telangana
        m = folium.Map(location=[17.85, 79.1], zoom_start=7.5, tiles="CartoDB dark_matter")
        
        # Plot Choropleth Layer
        folium.Choropleth(
            geo_data=geojson_data,
            name="Choropleth Map",
            data=district_counts,
            columns=['matched_district', 'college_count'],
            key_on=f"feature.properties.{geojson_district_col}",
            fill_color="YlOrRd",
            fill_opacity=0.6,
            line_opacity=0.3,
            legend_name="Number of Colleges",
            highlight=True,
            reset=True
        ).add_to(m)
        
        # Color coding markers by type
        marker_colors = {
            "Government": "blue",
            "Private": "green"
        }
        
        # Add college points
        for idx, row in filtered_df.iterrows():
            c_type = row['college_type']
            m_color = marker_colors.get(c_type, "orange")
            
            # Generate Google Maps search URL
            query = f"{row['college_name']}, {row['matched_district']}, Telangana"
            gmaps_url = f"https://www.google.com/maps/search/?api=1&query={urllib.parse.quote(query)}"
            
            folium.CircleMarker(
                location=[row['latitude'], row['longitude']],
                radius=5,
                color=m_color,
                fill=True,
                fill_color=m_color,
                fill_opacity=0.8,
                tooltip=f"<b>{row['college_name']}</b><br>Type: {row['college_type']}<br>District: {row['matched_district']}",
                popup=folium.Popup(f"""
                    <div style="font-family: sans-serif; font-size: 13px; line-height: 1.4;">
                        <h4 style="margin: 0 0 5px 0; color: #333;">{row['college_name']}</h4>
                        <b>Type:</b> {row['college_type']}<br>
                        <b>District:</b> {row['matched_district']}<br>
                        <b>Coordinates:</b> {row['latitude']:.4f}, {row['longitude']:.4f}<br><br>
                        <a href="{gmaps_url}" target="_blank" style="display: inline-block; background-color: #45f3ff; color: #0b0c10; padding: 6px 12px; font-weight: bold; border-radius: 6px; text-decoration: none; text-align: center; margin-top: 8px;">🌐 Search on Google Maps</a>
                    </div>
                """, max_width=250)
            ).add_to(m)
            
        # Draw Map
        st_folium(m, width=950, height=600, returned_objects=[])

    # TAB 3: Plotly Mapbox Choropleth
    with tab_plotly:
        st.markdown("#### Plotly Express Interactive Web Map")
        
        # Pre-process district counts and merge to boundaries for hover details
        plotly_counts = district_counts.set_index('matched_district')
        
        fig_plotly = px.choropleth(
            district_counts,
            geojson=geojson_data,
            locations='matched_district',
            featureidkey=f"properties.{geojson_district_col}",
            color='college_count',
            color_continuous_scale="Purples",
            range_color=(0, district_counts['college_count'].max() if not district_counts.empty else 10),
            labels={'college_count': 'Colleges', 'matched_district': 'District'},
            projection="mercator"
        )
        
        fig_plotly.update_geos(
            fitbounds="locations", 
            visible=False,
            bgcolor="#0b0c10"
        )
        
        # If there are colleges, add markers using scatter_geo
        if not filtered_df.empty:
            scatter_fig = px.scatter_geo(
                filtered_df,
                lat='latitude',
                lon='longitude',
                hover_name='college_name',
                hover_data=['college_type', 'matched_district'],
                color='college_type',
                color_discrete_map={"Government": "#00ffcc", "Private": "#ff007f"}
            )
            
            for trace in scatter_fig.data:
                fig_plotly.add_trace(trace)
                
        fig_plotly.update_layout(
            paper_bgcolor="#0b0c10",
            plot_bgcolor="#0b0c10",
            font_color="white",
            geo=dict(bgcolor='#0b0c10'),
            margin={"r":0,"t":40,"l":0,"b":0},
            height=600
        )
        
        st.plotly_chart(fig_plotly, use_container_width=True)

    # 5. Tabular Data Section
    st.markdown("---")
    st.markdown("### 📋 College Information Table")
    
    # Format coordinates and generate Google Maps search URLs in tabular view
    table_df = filtered_df.copy()
    table_df['Google Maps Link'] = table_df.apply(
        lambda r: f"https://www.google.com/maps/search/?api=1&query={urllib.parse.quote(f'{r.college_name}, {r.matched_district}, Telangana')}", 
        axis=1
    )
    
    table_display_df = table_df[['college_name', 'matched_district', 'college_type', 'latitude', 'longitude', 'Google Maps Link']].rename(
        columns={'matched_district': 'District', 'college_name': 'College Name', 'college_type': 'Type', 'latitude': 'Latitude', 'longitude': 'Longitude'}
    )
    
    st.dataframe(
        table_display_df, 
        use_container_width=True,
        column_config={
            "Google Maps Link": st.column_config.LinkColumn(
                "Search Location",
                help="Click to search this college on Google Maps",
                validate="^https://.*",
                max_chars=1000,
                display_text="🗺️ View on Google Maps"
            )
        }
    )
    
    # Export options
    csv_download = table_df.to_csv(index=False).encode('utf-8')
    st.download_button(
        label="📥 Download Filtered Data as CSV",
        data=csv_download,
        file_name="filtered_telangana_colleges.csv",
        mime="text/csv",
    )
else:
    if boundaries_gdf is None:
        st.error("Error: Could not render maps because administrative boundaries for Telangana are missing.")
    elif colleges_df is None:
        st.info("Please upload college data via CSV to display maps, metrics, and tabular reports.")
