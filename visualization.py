# visualization.py
import matplotlib.pyplot as plt

def plot_calorie_bar(labels, values, colors=None, figsize=(6,4)):
    fig, ax = plt.subplots(figsize=figsize)
    bars = ax.bar(labels, values, color=colors)
    ax.set_ylabel("Calories (kcal)")
    ax.set_title("Calorie breakdown")
    # add labels on bars
    try:
        ax.bar_label(bars, fmt="%.0f")
    except Exception:
        pass
    plt.setp(ax.get_xticklabels(), rotation=15, ha="right")
    plt.tight_layout()
    return fig

def plot_meal_pie(labels, sizes, title=None, figsize=(5,5)):
    fig, ax = plt.subplots(figsize=figsize)
    ax.pie(sizes, labels=labels, autopct="%1.1f%%", startangle=90)
    ax.axis("equal")
    if title:
        ax.set_title(title)
    plt.tight_layout()
    return fig
