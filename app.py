import streamlit as st
import pandas as pd
import matplotlib.pyplot as plt

# Page setup
st.set_page_config(layout="wide")
st.title("Smart Dashboard Data Analytics")

# Upload file
file = st.file_uploader("Upload CSV file", type=["csv"])

if file:
    try:
        # sep=None detects comma or semicolon
        df = pd.read_csv(file, sep=None, engine="python",
                         encoding_errors="replace")
    except Exception as e:
        st.error(f"Could not read the file: {e}")
        st.stop()

    # Remove blank columns
    df = df.dropna(axis=1, how="all")

    if df.empty:
        st.warning("The file has no data.")
        st.stop()

    # Convert text like "1,200" to numbers
    for col in df.select_dtypes(exclude="number").columns:
        nums = pd.to_numeric(df[col].astype(str).str.replace(",", ""),
                             errors="coerce")
        if nums.notna().sum() == df[col].notna().sum():
            df[col] = nums

    # Data preview
    st.subheader("📄 Data Preview")
    st.dataframe(df)

    # Detect columns
    numeric_cols = df.select_dtypes(include='number').columns.tolist()

    # Sidebar controls
    st.sidebar.header("⚙️ Controls")

    chart_type = st.sidebar.selectbox(
        "Select Chart Type",
        ["Bar Chart", "Line Chart", "Pie Chart"]
    )

    # Select columns
    x_col = st.sidebar.selectbox("Select X-axis", df.columns)

    if numeric_cols:
        y_col = st.sidebar.selectbox("Select Y-axis", numeric_cols)

        st.subheader("📊 Visualization")

        # Add up repeated X values (also works when X and Y are the same)
        data = df.groupby(x_col)[y_col].sum().rename(f"Sum of {y_col}")

        # Bar Chart
        if chart_type == "Bar Chart":
            st.bar_chart(data.to_frame())

        # Line Chart
        elif chart_type == "Line Chart":
            st.line_chart(data.to_frame())

        # Pie Chart
        elif chart_type == "Pie Chart":
            if (data < 0).any() or data.sum() == 0:
                st.warning("Pie chart needs positive values.")
            else:
                pie_data = data.sort_values(ascending=False)
                labels = [str(i) for i in pie_data.index]
                values = pie_data.tolist()

                # Show top 7, group the rest
                if len(values) > 8:
                    labels = labels[:7] + ["Others"]
                    values = values[:7] + [sum(values[7:])]

                fig, ax = plt.subplots(figsize=(5, 5))
                ax.pie(values, labels=labels, autopct="%1.1f%%",
                       startangle=90, pctdistance=0.8)
                ax.axis("equal")
                st.pyplot(fig, use_container_width=False)
                plt.close(fig)

        # Statistics
        st.subheader("📈 Statistics")
        st.write(df[y_col].describe())

    else:
        st.warning("No numeric columns found in data ❌")
