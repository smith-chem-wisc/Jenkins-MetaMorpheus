import os
import sys

import matplotlib.dates as mdates
import pandas

SCRIPT_DIR = os.path.dirname(os.path.realpath(__file__))
DATE_COL = "Date"


def load_data():
    directory = str(sys.argv[1])
    df = pandas.read_csv(os.path.join(directory, "ProcessedResults.csv"))
    df[DATE_COL] = pandas.to_datetime(df[DATE_COL])
    return df


def load_colors():
    colors = pandas.read_csv(os.path.join(SCRIPT_DIR, "PlotColorDict.csv"))
    return dict(zip(colors["Label"], colors["Color"]))


def available(df, entries):
    """Filter (label, column, color_label) tuples to those with at least one numeric value."""
    return [
        (label, col, color_label)
        for label, col, color_label in entries
        if col in df.columns
        and pandas.to_numeric(df[col], errors="coerce").notna().any()
    ]


def configure_date_axis(ax, dates, max_ticks=12):
    """Explicit date ticks for small run counts; AutoDateLocator for long histories."""
    date_numbers = []
    for value in dates:
        if pandas.isnull(value):
            continue
        date_number = mdates.date2num(
            value.to_pydatetime() if hasattr(value, "to_pydatetime") else value
        )
        if pandas.notna(date_number):
            date_numbers.append(date_number)

    if not date_numbers:
        return

    num_runs = len(date_numbers)

    # Matplotlib versions used by the Jenkins Python 2.7 environment keep a
    # newly-created axis at xlim (0, 1). Set a valid date range before asking
    # the date locator to create tick labels; otherwise 0.0 is interpreted as
    # an invalid Matplotlib date.
    first_date = min(date_numbers)
    last_date = max(date_numbers)
    if first_date == last_date:
        first_date -= 0.5
        last_date += 0.5
    ax.set_xlim(first_date, last_date)

    if num_runs <= max_ticks:
        ax.set_xticks(date_numbers)
    else:
        ax.xaxis.set_major_locator(mdates.AutoDateLocator(maxticks=max_ticks))
    span_days = last_date - first_date
    if span_days >= 365.0:
        date_format = "%Y"
    elif span_days >= 90.0:
        date_format = "%m/%Y"
    else:
        date_format = "%m/%d"
    ax.xaxis.set_major_formatter(mdates.DateFormatter(date_format))
    rotation = 0 if num_runs <= 8 else 30
    for tick in ax.get_xticklabels():
        tick.set_rotation(rotation)
        tick.set_fontsize(8)


def full_number(value):
    """Entire number with thousands separators (e.g. '30,653')."""
    try:
        value = float(value)
    except (TypeError, ValueError):
        return "\u2013"
    if value.is_integer():
        return "{:,}".format(int(value))
    return "{:,}".format(value)


def compact_number(value, is_time=False):
    """Short readable cell label: times 'HH.M' / 'M.MM', counts shortened with k suffix."""
    if value is None:
        return "\u2013"
    try:
        value = float(value)
    except (TypeError, ValueError):
        return "\u2013"
    if is_time:
        return "%.1f" % value
    if value >= 1e6:
        return "%.1fM" % (value / 1e6)
    if value >= 1e4:
        return "%.0fk" % (value / 1e3)
    if value >= 1e3:
        return "%.1fk" % (value / 1e3)
    return "%.0f" % value
