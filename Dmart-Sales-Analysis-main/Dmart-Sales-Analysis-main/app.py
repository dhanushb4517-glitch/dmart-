import os
import traceback
from functools import lru_cache

import pandas as pd
import matplotlib
# Use non-interactive backend so Flask can create images without a display
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import seaborn as sns
from flask import Flask, render_template, abort, make_response

# Flask app initialization
app = Flask(__name__)

# Directory for static plot images (relative to app root)
output_dir = os.path.join(app.root_path, "static", "plots")
os.makedirs(output_dir, exist_ok=True)

# Where your CSV files live (change if needed)
DATA_DIR = os.path.abspath(os.path.dirname(__file__))

TRAIN_CSV = os.path.join(DATA_DIR, "train (1).csv")
TEST_CSV = os.path.join(DATA_DIR, "test (1).csv")

# Simple cached loader: loads once per process (fast and convenient)
@lru_cache(maxsize=1)
def load_data():
    """Load train/test CSVs. Raises FileNotFoundError if missing."""
    if not os.path.isfile(TRAIN_CSV):
        raise FileNotFoundError(f"Train CSV not found at: {TRAIN_CSV}")
    if not os.path.isfile(TEST_CSV):
        raise FileNotFoundError(f"Test CSV not found at: {TEST_CSV}")
    train = pd.read_csv("C:/Users/leoma/Downloads/Dmart-Sales-Analysis-main/Dmart-Sales-Analysis-main/train (1).csv")
    test = pd.read_csv("C:/Users/leoma/Downloads/Dmart-Sales-Analysis-main/Dmart-Sales-Analysis-main/test (1).csv")
    return train, test

def safe_savefig(fig, filename):
    """Save figure to output_dir and close it safely."""
    path = os.path.join(output_dir, filename)
    fig.savefig(path, bbox_inches="tight")
    plt.close(fig)
    return path

@app.route("/")
def index():
    try:
        train, test = load_data()
    except FileNotFoundError as e:
        # Show friendly HTML telling user which files are missing and where to place them
        message = f"""
        <h2>Missing dataset files</h2>
        <p>{str(e)}</p>
        <p>Place <code>train (1).csv</code> and <code>test (1).csv</code> in:</p>
        <pre>{DATA_DIR}</pre>
        """
        return make_response(message, 500)

    try:
        # 1) Item_Outlet_Sales distribution
        fig, ax = plt.subplots(figsize=(12, 7))
        sns.histplot(train["Item_Outlet_Sales"].dropna(), bins=25, kde=True, ax=ax)
        ax.ticklabel_format(style="plain", axis="x", scilimits=(0, 1))
        ax.set_xlabel("Item_Outlet_Sales")
        ax.set_ylabel("Number of Sales")
        ax.set_title("Item_Outlet_Sales Distribution")
        safe_savefig(fig, "sales_distribution.png")

        # 2) Item_Fat_Content countplot
        fig, ax = plt.subplots(figsize=(8, 5))
        sns.countplot(x="Item_Fat_Content", data=train, ax=ax)
        ax.set_title("Item Fat Content Distribution")
        safe_savefig(fig, "fat_content_distribution.png")

        # 3) Item_Type distribution (rotated labels)
        fig, ax = plt.subplots(figsize=(12, 7))
        sns.countplot(x="Item_Type", data=train, ax=ax)
        plt.setp(ax.get_xticklabels(), rotation=90)
        ax.set_title("Item Type Distribution")
        safe_savefig(fig, "item_type_distribution.png")

        # Pass plot paths to template (relative URLs)
        plots = {
            "sales_distribution": "static/plots/sales_distribution.png",
            "fat_content_distribution": "static/plots/fat_content_distribution.png",
            "item_type_distribution": "static/plots/item_type_distribution.png",
        }

        return render_template("index.html", plots=plots)

    except Exception as e:
        # For debugging, include traceback in the response (remove in production)
        tb = traceback.format_exc()
        return make_response(f"<h2>Server error while creating visualizations</h2><pre>{tb}</pre>", 500)


if __name__ == "__main__":
    # Debug True is fine for development, but do not use in production
    app.run(debug=True)
