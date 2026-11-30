"""
Visualization Utility Module.
"""

import matplotlib.pyplot as plt
import seaborn as sns
import pandas as pd


def plot_feature_importance(importances, feature_names, title="Feature Importance", top_n=20):
    """Plot bar chart of top N feature importances."""
    df = pd.DataFrame({"Feature": feature_names, "Importance": importances})
    df = df.sort_values("Importance", ascending=False).head(top_n)
    
    plt.figure(figsize=(10, 6))
    sns.barplot(data=df, x="Importance", y="Feature", palette="viridis")
    plt.title(title)
    plt.tight_layout()
    return plt.gcf()
