                            
import streamlit as st
import numpy as np
import pandas as pd
from PIL import Image

st.set_page_config(page_title="Thermal Imaging", layout="wide")

st.title("Thermal Imaging Visualisation")
st.write("Upload a temperature matrix in Celsius.")

uploaded_file = st.file_uploader(
    "Upload CSV or Excel file",
    type=["csv", "xlsx"]
)

if uploaded_file:

    if uploaded_file.name.endswith(".csv"):
        df = pd.read_csv(uploaded_file, header=None)
    else:
        df = pd.read_excel(uploaded_file, header=None)

    T = df.apply(pd.to_numeric, errors="coerce").to_numpy(dtype=float)

    if T.size == 0 or not np.isfinite(T).all():
        st.error("Please upload a valid numeric temperature matrix.")

    else:
        st.subheader("Temperature Matrix (°C)")
        st.dataframe(pd.DataFrame(T).round(2))

        cmap = st.selectbox(
            "Select thermal colour",
            ["Inferno", "Hot", "Jet", "Cool", "Gray"]
        )

        show_values = st.checkbox("Show Celsius values", True)

        low = float(np.min(T))
        high = float(np.max(T))

        minimum = st.number_input("Minimum °C", value=low)
        maximum = st.number_input("Maximum °C", value=high)

        if maximum <= minimum:
            st.error("Maximum must be greater than minimum.")

        else:
            normalized = np.clip(
                (T - minimum) / (maximum - minimum), 0, 1
            )

            if cmap == "Inferno":
                r = np.clip(255 * normalized**2, 0, 255)
                g = np.clip(255 * normalized**3, 0, 255)
                b = np.clip(100 * (1-normalized), 0, 255)

            elif cmap == "Hot":
                r = np.clip(255 * normalized * 3, 0, 255)
                g = np.clip(255 * (normalized*3-1), 0, 255)
                b = np.clip(255 * (normalized*3-2), 0, 255)

            elif cmap == "Jet":
                r = np.clip(255 * (1.5-abs(4*normalized-3)), 0, 255)
                g = np.clip(255 * (1.5-abs(4*normalized-2)), 0, 255)
                b = np.clip(255 * (1.5-abs(4*normalized-1)), 0, 255)

            elif cmap == "Cool":
                r = 255 * normalized
                g = 255 * (1-normalized)
                b = np.full_like(T, 255)

            else:
                r = g = b = 255 * normalized

            rgb = np.stack([r, g, b], axis=-1).astype(np.uint8)

            scale = 50
            rgb = np.repeat(np.repeat(rgb, scale, axis=0), scale, axis=1)

            image = Image.fromarray(rgb)

            st.subheader("Pixel-Based Thermal Image")
            st.image(image, use_container_width=True)

            st.subheader("Temperature Analysis")

            c1, c2, c3 = st.columns(3)
            c1.metric("Minimum", f"{low:.2f} °C")
            c2.metric("Maximum", f"{high:.2f} °C")
            c3.metric("Average", f"{np.mean(T):.2f} °C")

            y, x = np.unravel_index(np.argmax(T), T.shape)

            st.write(f"Hotspot: X = {x}, Y = {y}, Temperature = {T[y,x]:.2f} °C")

            if show_values:
                st.subheader("Pixel Celsius Values")
                st.dataframe(pd.DataFrame(T).round(2))

            st.download_button(
                "Download Thermal Image",
                image.tobytes(),
                file_name="thermal_pixels.rgb",
                mime="application/octet-stream"
            )

else:
    st.info("Upload your temperature.csv file to begin.")
