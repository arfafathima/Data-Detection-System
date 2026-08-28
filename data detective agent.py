
import tkinter as tk
from tkinter import filedialog, messagebox, ttk
import pandas as pd
import matplotlib.pyplot as plt
import os


# ============================================================
# GLOBAL DATA
# ============================================================

data = None
file_path = None
current_figure = None


# ============================================================
# COLORS
# ============================================================

BG = "#f4f6f8"
SIDEBAR = "#202938"
WHITE = "#ffffff"
PRIMARY = "#2563eb"
GREEN = "#16a34a"
ORANGE = "#ea580c"
RED = "#dc2626"
TEXT = "#1f2937"
LIGHT = "#e5e7eb"


# ============================================================
# MAIN WINDOW
# ============================================================

root = tk.Tk()
root.title("Data Detection & Analysis System")
root.geometry("1250x750")
root.minsize(1000, 650)
root.configure(bg=BG)


# ============================================================
# FUNCTIONS
# ============================================================

def open_csv():
    global data, file_path

    path = filedialog.askopenfilename(
        title="Open CSV File",
        filetypes=[
            ("CSV Files", "*.csv"),
            ("All Files", "*.*")
        ]
    )

    if not path:
        return

    try:
        df = pd.read_csv(path)

        if df.empty:
            messagebox.showwarning(
                "Empty File",
                "The selected CSV file is empty."
            )
            return

        data = df
        file_path = path

        file_label.config(
            text=f"File: {os.path.basename(path)}"
        )

        display_data(data)
        update_column_lists()

        status_label.config(
            text="CSV file loaded successfully.",
            fg=GREEN
        )

    except Exception as e:
        messagebox.showerror(
            "Error",
            f"Could not open CSV file.\n\n{e}"
        )


# ============================================================
# DISPLAY DATA
# ============================================================

def display_data(df):

    for item in tree.get_children():
        tree.delete(item)

    tree["columns"] = list(df.columns)
    tree["show"] = "headings"

    for column in df.columns:

        tree.heading(
            column,
            text=str(column)
        )

        tree.column(
            column,
            width=130,
            anchor="center"
        )

    for _, row in df.iterrows():

        values = []

        for value in row:

            if pd.isna(value):
                values.append("NULL")
            else:
                values.append(str(value))

        tree.insert(
            "",
            "end",
            values=values
        )


# ============================================================
# UPDATE COLUMN LISTS
# ============================================================

def update_column_lists():

    if data is None:
        return

    columns = list(data.columns)

    # IMPORTANT:
    # Only X and Y are used.
    # There is NO category_column.

    x_column["values"] = columns
    y_column["values"] = columns

    numeric_columns = list(
        data.select_dtypes(include="number").columns
    )

    text_columns = list(
        data.select_dtypes(
            include=["object", "string", "category"]
        ).columns
    )

    # Choose a sensible X column
    if text_columns:
        x_column.set(text_columns[0])

    elif columns:
        x_column.set(columns[0])

    # Choose a sensible Y column
    if numeric_columns:
        y_column.set(numeric_columns[0])

    elif len(columns) > 1:
        y_column.set(columns[1])

    elif columns:
        y_column.set(columns[0])


# ============================================================
# DATA INFORMATION
# ============================================================

def analyze_data():

    if data is None:
        messagebox.showwarning(
            "No Data",
            "Please open a CSV file first."
        )
        return

    result = ""

    result += "================ DATASET INFORMATION ================\n\n"

    result += f"File: {os.path.basename(file_path)}\n\n"

    result += f"Number of rows: {data.shape[0]}\n"
    result += f"Number of columns: {data.shape[1]}\n\n"

    result += "Columns:\n"

    for column in data.columns:
        result += f"  • {column}\n"

    result += "\n================ COLUMN TYPES ================\n\n"

    for column in data.columns:

        result += (
            f"{column} : "
            f"{data[column].dtype}\n"
        )

    result += "\n================ MISSING VALUES ================\n\n"

    missing = data.isnull().sum()

    for column, count in missing.items():

        result += (
            f"{column}: "
            f"{count}\n"
        )

    result += "\n================ DUPLICATES ================\n\n"

    duplicates = data.duplicated().sum()

    result += (
        f"Duplicate rows: "
        f"{duplicates}\n"
    )

    result += "\n================ NUMERIC SUMMARY ================\n\n"

    numeric_columns = data.select_dtypes(
        include="number"
    ).columns

    if len(numeric_columns) > 0:

        summary = data[numeric_columns].describe()

        result += summary.to_string()

    else:

        result += "No numeric columns detected."

    show_result_window(
        "Data Analysis Report",
        result
    )


# ============================================================
# SHOW RESULT WINDOW
# ============================================================

def show_result_window(title, text):

    window = tk.Toplevel(root)

    window.title(title)
    window.geometry("900x650")
    window.configure(bg=WHITE)

    text_box = tk.Text(
        window,
        wrap="none",
        font=("Consolas", 11),
        bg="#fafafa",
        fg=TEXT
    )

    text_box.pack(
        fill="both",
        expand=True,
        padx=15,
        pady=15
    )

    text_box.insert(
        "1.0",
        text
    )

    text_box.config(
        state="disabled"
    )


# ============================================================
# CLEAN / ORGANIZE DATA
# ============================================================

def organize_data():

    global data

    if data is None:
        messagebox.showwarning(
            "No Data",
            "Please open a CSV file first."
        )
        return

    df = data.copy()

    original_rows = len(df)

    # --------------------------------------------------------
    # STANDARDIZE COLUMN NAMES
    # --------------------------------------------------------

    df.columns = (
        df.columns
        .astype(str)
        .str.strip()
        .str.lower()
        .str.replace(" ", "_", regex=False)
        .str.replace("-", "_", regex=False)
    )

    # --------------------------------------------------------
    # REMOVE DUPLICATES
    # --------------------------------------------------------

    duplicates_removed = df.duplicated().sum()

    df = df.drop_duplicates()

    # --------------------------------------------------------
    # FILL MISSING NUMERIC VALUES
    # --------------------------------------------------------

    numeric_columns = df.select_dtypes(
        include="number"
    ).columns

    for column in numeric_columns:

        if df[column].isnull().sum() > 0:

            median_value = df[column].median()

            if pd.notna(median_value):

                df[column] = df[column].fillna(
                    median_value
                )


    # --------------------------------------------------------
    # FILL MISSING TEXT VALUES
    # --------------------------------------------------------

    text_columns = df.select_dtypes(
        include=["object", "string", "category"]
    ).columns

    for column in text_columns:

        if df[column].isnull().sum() > 0:

            mode = df[column].mode()

            if len(mode) > 0:

                df[column] = df[column].fillna(
                    mode.iloc[0]
                )

            else:

                df[column] = df[column].fillna(
                    "Unknown"
                )


    data = df

    display_data(data)
    update_column_lists()

    status_label.config(
        text="Data organized and cleaned successfully.",
        fg=GREEN
    )

    messagebox.showinfo(
        "Data Organized",
        f"""
DATA ORGANIZATION COMPLETED

Original rows: {original_rows}

Final rows: {len(data)}

Duplicate rows removed:
{duplicates_removed}

Missing numeric values:
Filled using median.

Missing text values:
Filled using most common value.

Column names:
Standardized.
"""
    )


# ============================================================
# MISSING DATA REPORT
# ============================================================

def missing_data_report():

    if data is None:
        messagebox.showwarning(
            "No Data",
            "Please open a CSV file first."
        )
        return

    missing = data.isnull().sum()

    result = "MISSING DATA REPORT\n"
    result += "=" * 60 + "\n\n"

    found = False

    for column, count in missing.items():

        if count > 0:

            found = True

            percentage = (
                count / len(data)
            ) * 100

            result += (
                f"{column}: "
                f"{count} missing "
                f"({percentage:.2f}%)\n"
            )

    if not found:

        result += "No missing values detected."

    show_result_window(
        "Missing Data Report",
        result
    )


# ============================================================
# DUPLICATE REPORT
# ============================================================

def duplicate_report():

    if data is None:
        messagebox.showwarning(
            "No Data",
            "Please open a CSV file first."
        )
        return

    duplicates = data[data.duplicated()]

    result = "DUPLICATE DATA REPORT\n"
    result += "=" * 60 + "\n\n"

    result += (
        f"Duplicate rows found: "
        f"{len(duplicates)}\n\n"
    )

    if len(duplicates) > 0:

        result += duplicates.to_string()

    else:

        result += "No duplicate rows found."

    show_result_window(
        "Duplicate Data Report",
        result
    )


# ============================================================
# SAVE CLEANED DATA
# ============================================================

def save_data():

    if data is None:
        messagebox.showwarning(
            "No Data",
            "Please open a CSV file first."
        )
        return

    path = filedialog.asksaveasfilename(
        title="Save Organized Data",
        defaultextension=".csv",
        filetypes=[
            ("CSV Files", "*.csv")
        ]
    )

    if not path:
        return

    try:

        data.to_csv(
            path,
            index=False
        )

        messagebox.showinfo(
            "Saved",
            "Organized dataset saved successfully."
        )

        status_label.config(
            text="Organized CSV saved successfully.",
            fg=GREEN
        )

    except Exception as e:

        messagebox.showerror(
            "Error",
            f"Could not save file.\n\n{e}"
        )


# ============================================================
# GET NUMERIC COLUMN
# ============================================================

def is_numeric(column_name):

    if data is None:
        return False

    return pd.api.types.is_numeric_dtype(
        data[column_name]
    )


# ============================================================
# CREATE CHART
# ============================================================

def create_chart():

    global current_figure

    if data is None:

        messagebox.showwarning(
            "No Data",
            "Please open a CSV file first."
        )

        return

    chart_type = chart_type_box.get()
    x = x_column.get()
    y = y_column.get()

    if not chart_type:

        messagebox.showwarning(
            "Chart Type Required",
            "Please select a chart type."
        )

        return

    if not x:

        messagebox.showwarning(
            "X Column Required",
            "Please select an X / Category column."
        )

        return

    try:

        # Close previous chart
        plt.close("all")

        fig = plt.figure(
            figsize=(10, 6)
        )

        current_figure = fig

        # ====================================================
        # BAR CHART
        # ====================================================

        if chart_type == "Bar Chart":

            if not y:

                messagebox.showwarning(
                    "Y Column Required",
                    "Please select a Y / Value column."
                )

                plt.close(fig)
                return

            if not is_numeric(y):

                messagebox.showwarning(
                    "Invalid Y Column",
                    f"'{y}' is not numeric.\n\n"
                    "A bar chart requires a numeric Y / Value column."
                )

                plt.close(fig)
                return

            grouped = (
                data.groupby(x, dropna=False)[y]
                .sum()
                .sort_values(ascending=False)
                .head(20)
            )

            if grouped.empty:

                messagebox.showwarning(
                    "No Data",
                    "There is no usable data for this chart."
                )

                plt.close(fig)
                return

            plt.bar(
                grouped.index.astype(str),
                grouped.values
            )

            plt.xlabel(x)
            plt.ylabel(y)

            plt.title(
                f"{y} by {x}"
            )

            plt.xticks(
                rotation=45,
                ha="right"
            )


        # ====================================================
        # HORIZONTAL BAR CHART
        # ====================================================

        elif chart_type == "Horizontal Bar Chart":

            if not y:

                messagebox.showwarning(
                    "Y Column Required",
                    "Please select a Y / Value column."
                )

                plt.close(fig)
                return

            if not is_numeric(y):

                messagebox.showwarning(
                    "Invalid Y Column",
                    f"'{y}' is not numeric.\n\n"
                    "Select a numeric Y / Value column."
                )

                plt.close(fig)
                return

            grouped = (
                data.groupby(x, dropna=False)[y]
                .sum()
                .sort_values()
                .tail(20)
            )

            plt.barh(
                grouped.index.astype(str),
                grouped.values
            )

            plt.xlabel(y)
            plt.ylabel(x)

            plt.title(
                f"{y} by {x}"
            )


        # ====================================================
        # LINE GRAPH
        # ====================================================

        elif chart_type == "Line Graph":

            if not y:

                messagebox.showwarning(
                    "Y Column Required",
                    "Please select a Y / Value column."
                )

                plt.close(fig)
                return

            if not is_numeric(y):

                messagebox.showwarning(
                    "Invalid Y Column",
                    f"'{y}' is not numeric.\n\n"
                    "Select a numeric Y / Value column."
                )

                plt.close(fig)
                return

            chart_data = data[
                [x, y]
            ].dropna()

            if chart_data.empty:

                messagebox.showwarning(
                    "No Data",
                    "There is no usable data for this chart."
                )

                plt.close(fig)
                return

            plt.plot(
                chart_data[x].astype(str),
                chart_data[y],
                marker="o"
            )

            plt.xlabel(x)
            plt.ylabel(y)

            plt.title(
                f"{y} Trend"
            )

            plt.xticks(
                rotation=45,
                ha="right"
            )


        # ====================================================
        # PIE CHART
        # ====================================================

        elif chart_type == "Pie Chart":

            counts = (
                data[x]
                .value_counts()
                .head(10)
            )

            if counts.empty:

                messagebox.showwarning(
                    "No Data",
                    "There is no usable data for this chart."
                )

                plt.close(fig)
                return

            plt.pie(
                counts.values,
                labels=counts.index.astype(str),
                autopct="%1.1f%%",
                startangle=90
            )

            plt.title(
                f"Distribution of {x}"
            )

            plt.axis("equal")


        # ====================================================
        # HISTOGRAM
        # ====================================================

        elif chart_type == "Histogram":

            if not is_numeric(x):

                messagebox.showwarning(
                    "Invalid X Column",
                    f"'{x}' is not numeric.\n\n"
                    "A histogram requires a numeric column."
                )

                plt.close(fig)
                return

            values = data[x].dropna()

            if values.empty:

                messagebox.showwarning(
                    "No Data",
                    "There are no numeric values to display."
                )

                plt.close(fig)
                return

            plt.hist(
                values,
                bins=10,
                edgecolor="black"
            )

            plt.xlabel(x)
            plt.ylabel("Frequency")

            plt.title(
                f"Distribution of {x}"
            )


        # ====================================================
        # SCATTER PLOT
        # ====================================================

        elif chart_type == "Scatter Plot":

            if not y:

                messagebox.showwarning(
                    "Y Column Required",
                    "Please select a Y / Value column."
                )

                plt.close(fig)
                return

            if not is_numeric(x):

                messagebox.showwarning(
                    "Invalid X Column",
                    f"'{x}' is not numeric.\n\n"
                    "Scatter plots require two numeric columns."
                )

                plt.close(fig)
                return

            if not is_numeric(y):

                messagebox.showwarning(
                    "Invalid Y Column",
                    f"'{y}' is not numeric.\n\n"
                    "Scatter plots require two numeric columns."
                )

                plt.close(fig)
                return

            chart_data = data[
                [x, y]
            ].dropna()

            if chart_data.empty:

                messagebox.showwarning(
                    "No Data",
                    "There is no usable data for this chart."
                )

                plt.close(fig)
                return

            plt.scatter(
                chart_data[x],
                chart_data[y]
            )

            plt.xlabel(x)
            plt.ylabel(y)

            plt.title(
                f"{y} vs {x}"
            )


        # ====================================================
        # BOX PLOT
        # ====================================================

        elif chart_type == "Box Plot":

            if not is_numeric(x):

                messagebox.showwarning(
                    "Invalid X Column",
                    f"'{x}' is not numeric.\n\n"
                    "A box plot requires a numeric column."
                )

                plt.close(fig)
                return

            values = data[x].dropna()

            if values.empty:

                messagebox.showwarning(
                    "No Data",
                    "There are no numeric values to display."
                )

                plt.close(fig)
                return

            plt.boxplot(
                values
            )

            plt.ylabel(x)

            plt.title(
                f"Box Plot of {x}"
            )

            plt.xticks(
                [1],
                [x]
            )


        # ====================================================
        # COUNT CHART
        # ====================================================

        elif chart_type == "Count Chart":

            counts = (
                data[x]
                .value_counts()
                .head(20)
            )

            if counts.empty:

                messagebox.showwarning(
                    "No Data",
                    "There is no usable data for this chart."
                )

                plt.close(fig)
                return

            plt.bar(
                counts.index.astype(str),
                counts.values
            )

            plt.xlabel(x)
            plt.ylabel("Count")

            plt.title(
                f"Number of Records by {x}"
            )

            plt.xticks(
                rotation=45,
                ha="right"
            )


        else:

            messagebox.showwarning(
                "Invalid Chart",
                "Please select a valid chart type."
            )

            plt.close(fig)
            return


        plt.tight_layout()

        status_label.config(
            text=f"{chart_type} generated successfully.",
            fg=GREEN
        )

        # Show chart
        plt.show()

    except Exception as e:

        messagebox.showerror(
            "Chart Error",
            f"Could not generate chart.\n\n{e}"
        )


# ============================================================
# SAVE CHART
# ============================================================

def save_chart():

    global current_figure

    if current_figure is None:

        messagebox.showwarning(
            "No Chart",
            "Please generate a chart first."
        )

        return

    path = filedialog.asksaveasfilename(
        title="Save Chart",
        defaultextension=".png",
        filetypes=[
            ("PNG Image", "*.png"),
            ("JPG Image", "*.jpg"),
            ("PDF File", "*.pdf")
        ]
    )

    if not path:
        return

    try:

        current_figure.savefig(
            path,
            dpi=300,
            bbox_inches="tight"
        )

        messagebox.showinfo(
            "Chart Saved",
            f"Chart saved successfully.\n\n{path}"
        )

    except Exception as e:

        messagebox.showerror(
            "Save Error",
            f"Could not save chart.\n\n{e}"
        )


# ============================================================
# REAL WORLD ANALYSIS
# ============================================================

def real_world_analysis():

    if data is None:

        messagebox.showwarning(
            "No Data",
            "Please open a CSV file first."
        )

        return

    df = data

    result = ""

    result += "REAL-WORLD DATA ANALYSIS\n"
    result += "=" * 70 + "\n\n"

    # --------------------------------------------------------
    # DATASET OVERVIEW
    # --------------------------------------------------------

    result += "DATASET OVERVIEW\n"
    result += "-" * 70 + "\n"

    result += (
        f"Records: {len(df)}\n"
    )

    result += (
        f"Columns: {len(df.columns)}\n\n"
    )

    # --------------------------------------------------------
    # NUMERIC INSIGHTS
    # --------------------------------------------------------

    numeric = df.select_dtypes(
        include="number"
    )

    if not numeric.empty:

        result += "NUMERIC INSIGHTS\n"
        result += "-" * 70 + "\n"

        for column in numeric.columns:

            result += (
                f"\nColumn: {column}\n"
            )

            result += (
                f"Average: "
                f"{numeric[column].mean():.2f}\n"
            )

            result += (
                f"Highest: "
                f"{numeric[column].max():.2f}\n"
            )

            result += (
                f"Lowest: "
                f"{numeric[column].min():.2f}\n"
            )

            result += (
                f"Median: "
                f"{numeric[column].median():.2f}\n"
            )


    # --------------------------------------------------------
    # CATEGORICAL INSIGHTS
    # --------------------------------------------------------

    categorical = df.select_dtypes(
        include=["object", "string", "category"]
    )

    if not categorical.empty:

        result += "\n\nCATEGORICAL INSIGHTS\n"
        result += "-" * 70 + "\n"

        for column in categorical.columns:

            unique_count = (
                df[column].nunique()
            )

            result += (
                f"\n{column}: "
                f"{unique_count} unique values\n"
            )

            top_values = (
                df[column]
                .value_counts()
                .head(5)
            )

            for value, count in top_values.items():

                result += (
                    f"  {value}: "
                    f"{count}\n"
                )


    # --------------------------------------------------------
    # DATA QUALITY
    # --------------------------------------------------------

    result += "\n\nDATA QUALITY\n"
    result += "-" * 70 + "\n"

    missing_total = (
        df.isnull().sum().sum()
    )

    duplicate_total = (
        df.duplicated().sum()
    )

    result += (
        f"Total missing values: "
        f"{missing_total}\n"
    )

    result += (
        f"Duplicate rows: "
        f"{duplicate_total}\n"
    )


    # --------------------------------------------------------
    # TOP VALUES
    # --------------------------------------------------------

    if not numeric.empty:

        result += "\n\nTOP VALUES\n"
        result += "-" * 70 + "\n"

        for column in numeric.columns:

            top = (
                df[column]
                .nlargest(3)
            )

            result += (
                f"\nTop 3 values in {column}:\n"
            )

            for value in top:

                result += (
                    f"  {value}\n"
                )


    show_result_window(
        "Real-World Data Analysis",
        result
    )


# ============================================================
# SIDEBAR
# ============================================================

sidebar = tk.Frame(
    root,
    bg=SIDEBAR,
    width=260
)

sidebar.pack(
    side="left",
    fill="y"
)

sidebar.pack_propagate(False)


title = tk.Label(
    sidebar,
    text="DATA\nDETECTOR",
    font=("Arial", 22, "bold"),
    bg=SIDEBAR,
    fg=WHITE,
    justify="left"
)

title.pack(
    padx=25,
    pady=(30, 20),
    anchor="w"
)


# ============================================================
# SIDEBAR BUTTON
# ============================================================

def sidebar_button(text, command):

    button = tk.Button(
        sidebar,
        text=text,
        command=command,
        font=("Arial", 11, "bold"),
        bg=SIDEBAR,
        fg=WHITE,
        activebackground=PRIMARY,
        activeforeground=WHITE,
        bd=0,
        anchor="w",
        padx=25,
        pady=12,
        cursor="hand2"
    )

    button.pack(
        fill="x"
    )


sidebar_button(
    "📂  Open CSV File",
    open_csv
)

sidebar_button(
    "🔎  Analyze Data",
    analyze_data
)

sidebar_button(
    "🧹  Organize / Clean",
    organize_data
)

sidebar_button(
    "⚠  Missing Data",
    missing_data_report
)

sidebar_button(
    "♻  Duplicate Data",
    duplicate_report
)

sidebar_button(
    "🧠  Real-World Analysis",
    real_world_analysis
)

sidebar_button(
    "💾  Save Organized CSV",
    save_data
)

sidebar_button(
    "🖼  Save Chart",
    save_chart
)


# ============================================================
# MAIN CONTENT
# ============================================================

main = tk.Frame(
    root,
    bg=BG
)

main.pack(
    side="right",
    fill="both",
    expand=True
)


# ============================================================
# HEADER
# ============================================================

header = tk.Frame(
    main,
    bg=WHITE,
    height=80
)

header.pack(
    fill="x"
)

heading = tk.Label(
    header,
    text="Data Detection & Analysis",
    font=("Arial", 24, "bold"),
    bg=WHITE,
    fg=TEXT
)

heading.pack(
    side="left",
    padx=25,
    pady=20
)

file_label = tk.Label(
    header,
    text="No CSV file selected",
    font=("Arial", 10),
    bg=WHITE,
    fg="#6b7280"
)

file_label.pack(
    side="right",
    padx=25
)


# ============================================================
# DATA TABLE
# ============================================================

table_frame = tk.Frame(
    main,
    bg=WHITE
)

table_frame.pack(
    fill="both",
    expand=True,
    padx=20,
    pady=15
)

tree = ttk.Treeview(
    table_frame
)

tree.pack(
    side="left",
    fill="both",
    expand=True
)

scroll_y = ttk.Scrollbar(
    table_frame,
    orient="vertical",
    command=tree.yview
)

scroll_y.pack(
    side="right",
    fill="y"
)

scroll_x = ttk.Scrollbar(
    main,
    orient="horizontal",
    command=tree.xview
)

scroll_x.pack(
    fill="x",
    padx=20
)

tree.configure(
    yscrollcommand=scroll_y.set,
    xscrollcommand=scroll_x.set
)


# ============================================================
# CHART CONTROL PANEL
# ============================================================

chart_frame = tk.LabelFrame(
    main,
    text="Generate Charts",
    font=("Arial", 11, "bold"),
    bg=WHITE,
    fg=TEXT,
    padx=10,
    pady=10
)

chart_frame.pack(
    fill="x",
    padx=20,
    pady=10
)


# ============================================================
# CHART TYPE
# ============================================================

tk.Label(
    chart_frame,
    text="Chart Type",
    bg=WHITE,
    fg=TEXT
).grid(
    row=0,
    column=0,
    padx=5
)

chart_type_box = ttk.Combobox(
    chart_frame,
    state="readonly",
    width=22,
    values=[
        "Bar Chart",
        "Horizontal Bar Chart",
        "Line Graph",
        "Pie Chart",
        "Histogram",
        "Scatter Plot",
        "Box Plot",
        "Count Chart"
    ]
)

chart_type_box.grid(
    row=0,
    column=1,
    padx=5
)

chart_type_box.set(
    "Bar Chart"
)


# ============================================================
# X COLUMN
# ============================================================

tk.Label(
    chart_frame,
    text="X / Category",
    bg=WHITE,
    fg=TEXT
).grid(
    row=0,
    column=2,
    padx=5
)

x_column = ttk.Combobox(
    chart_frame,
    width=18,
    state="readonly"
)

x_column.grid(
    row=0,
    column=3,
    padx=5
)


# ============================================================
# Y COLUMN
# ============================================================

tk.Label(
    chart_frame,
    text="Y / Value",
    bg=WHITE,
    fg=TEXT
).grid(
    row=0,
    column=4,
    padx=5
)

y_column = ttk.Combobox(
    chart_frame,
    width=18,
    state="readonly"
)

y_column.grid(
    row=0,
    column=5,
    padx=5
)


# ============================================================
# GENERATE BUTTON
# ============================================================

generate_button = tk.Button(
    chart_frame,
    text="📊 Generate Chart",
    command=create_chart,
    bg=PRIMARY,
    fg=WHITE,
    font=("Arial", 10, "bold"),
    bd=0,
    padx=15,
    pady=8,
    cursor="hand2"
)

generate_button.grid(
    row=0,
    column=6,
    padx=10
)


# ============================================================
# STATUS
# ============================================================

status_label = tk.Label(
    root,
    text="Ready - Open a CSV file to begin",
    font=("Arial", 10),
    bg=LIGHT,
    fg=TEXT,
    anchor="w",
    padx=15
)

status_label.pack(
    side="bottom",
    fill="x"
)


# ============================================================
# START APPLICATION
# ============================================================

root.mainloop()

