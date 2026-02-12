from __future__ import annotations

from dataclasses import dataclass
from typing import Dict, Optional

from flask import render_template, request
from ..routes import tools_bp, login_required


# ----------------------------
# Unit model + conversion data
# ----------------------------

@dataclass(frozen=True)
class Unit:
    key: str
    label: str


# Factors are relative to the category base unit.
# Example: in mass category, base is gram. "kg" factor=1000 means 1 kg = 1000 g.
CATEGORIES: Dict[str, Dict] = {
    "mass": {
        "label": "Mass / Weight",
        "base": "g",
        "units": {
            "mg": ("milligrams (mg)", 0.001),
            "g": ("grams (g)", 1.0),
            "kg": ("kilograms (kg)", 1000.0),
            "oz": ("ounces (oz)", 28.349523125),
            "lb": ("pounds (lb)", 453.59237),
        },
    },
    "length": {
        "label": "Length",
        "base": "m",
        "units": {
            "mm": ("millimeters (mm)", 0.001),
            "cm": ("centimeters (cm)", 0.01),
            "m": ("meters (m)", 1.0),
            "km": ("kilometers (km)", 1000.0),
            "in": ("inches (in)", 0.0254),
            "ft": ("feet (ft)", 0.3048),
            "yd": ("yards (yd)", 0.9144),
            "mi": ("miles (mi)", 1609.344),
        },
    },
    "volume": {
        "label": "Volume",
        "base": "ml",
        "units": {
            "ml": ("milliliters (mL)", 1.0),
            "l": ("liters (L)", 1000.0),
            "tsp": ("teaspoons (tsp)", 4.92892159375),
            "tbsp": ("tablespoons (tbsp)", 14.78676478125),
            "floz": ("fluid ounces (fl oz)", 29.5735295625),
            "cup": ("cups (US)", 236.5882365),
            "pt": ("pints (US)", 473.176473),
            "qt": ("quarts (US)", 946.352946),
            "gal": ("gallons (US)", 3785.411784),
        },
    },
    "temperature": {
        "label": "Temperature",
        "base": "c",
        "units": {
            "c": ("Celsius (°C)", None),
            "f": ("Fahrenheit (°F)", None),
            "k": ("Kelvin (K)", None),
        },
    },
    "time": {
        "label": "Time",
        "base": "s",
        "units": {
            "ms": ("milliseconds (ms)", 0.001),
            "s": ("seconds (s)", 1.0),
            "min": ("minutes (min)", 60.0),
            "h": ("hours (h)", 3600.0),
            "d": ("days (d)", 86400.0),
            "wk": ("weeks (wk)", 604800.0),
        },
    },

    # NEW: Pressure (base: Pascal)
    "pressure": {
        "label": "Pressure",
        "base": "pa",
        "units": {
            "pa": ("pascal (Pa)", 1.0),
            "kpa": ("kilopascal (kPa)", 1000.0),
            "bar": ("bar", 100000.0),
            "atm": ("standard atmosphere (atm)", 101325.0),
            "psi": ("pounds per square inch (psi)", 6894.757293168),
            "mmhg": ("millimeters of mercury (mmHg)", 133.322387415),
        },
    },

    # NEW: Energy (base: Joule)
    "energy": {
        "label": "Energy",
        "base": "j",
        "units": {
            "j": ("joules (J)", 1.0),
            "kj": ("kilojoules (kJ)", 1000.0),
            "cal": ("calories (cal)", 4.184),          # small cal
            "kcal": ("kilocalories (kcal)", 4184.0),  # food Calories
            "wh": ("watt-hours (Wh)", 3600.0),
            "kwh": ("kilowatt-hours (kWh)", 3_600_000.0),
        },
    },

    # NEW: Speed (base: meters per second)
    "speed": {
        "label": "Speed",
        "base": "mps",
        "units": {
            "mps": ("meters per second (m/s)", 1.0),
            "kmh": ("kilometers per hour (km/h)", 0.2777777777777778),
            "mph": ("miles per hour (mph)", 0.44704),
            "knot": ("knots (kt)", 0.5144444444444445),
        },
    },

    # NEW: Area (base: square meters)
    "area": {
        "label": "Area",
        "base": "m2",
        "units": {
            "mm2": ("square millimeters (mm²)", 1e-6),
            "cm2": ("square centimeters (cm²)", 1e-4),
            "m2": ("square meters (m²)", 1.0),
            "km2": ("square kilometers (km²)", 1_000_000.0),
            "in2": ("square inches (in²)", 0.00064516),
            "ft2": ("square feet (ft²)", 0.09290304),
            "yd2": ("square yards (yd²)", 0.83612736),
            "acre": ("acres", 4046.8564224),
            "hectare": ("hectares (ha)", 10_000.0),
        },
    },

    # NEW: Data (base: bytes). Includes decimal and binary prefixes.
    "data": {
        "label": "Data / Storage",
        "base": "b",
        "units": {
            "b": ("bytes (B)", 1.0),

            # Decimal (SI)
            "kb": ("kilobytes (KB, 10^3)", 1_000.0),
            "mb": ("megabytes (MB, 10^6)", 1_000_000.0),
            "gb": ("gigabytes (GB, 10^9)", 1_000_000_000.0),
            "tb": ("terabytes (TB, 10^12)", 1_000_000_000_000.0),

            # Binary (IEC)
            "kib": ("kibibytes (KiB, 2^10)", 1024.0),
            "mib": ("mebibytes (MiB, 2^20)", 1_048_576.0),
            "gib": ("gibibytes (GiB, 2^30)", 1_073_741_824.0),
            "tib": ("tebibytes (TiB, 2^40)", 1_099_511_627_776.0),
        },
    },

    # IU is not universal; requires substance context
    "iu": {
        "label": "International Units (IU) (substance-specific)",
        "base": "iu",
        "units": {
            "iu": ("IU", None),
            "mcg": ("micrograms (mcg)", None),
            "mg": ("milligrams (mg)", None),
        },
        "substances": {
            "vitamin_d3": {
                "label": "Vitamin D3 (cholecalciferol)",
                "iu_to_mcg": 0.025,   # 1 IU = 0.025 mcg
            },
            "vitamin_a_retinol": {
                "label": "Vitamin A (retinol)",
                "iu_to_mcg": 0.3,     # 1 IU = 0.3 mcg retinol
            },
            "vitamin_e_natural": {
                "label": "Vitamin E (natural d-α-tocopherol)",
                "iu_to_mcg": 670.0,   # 1 IU = 0.67 mg
            },
            "vitamin_e_synthetic": {
                "label": "Vitamin E (synthetic dl-α-tocopherol)",
                "iu_to_mcg": 450.0,   # 1 IU = 0.45 mg
            },
        },
    },
}


def convert_linear(value: float, from_factor: float, to_factor: float) -> float:
    # Convert: value * from_factor (to base) then / to_factor
    return (value * from_factor) / to_factor


def convert_temperature(value: float, from_u: str, to_u: str) -> float:
    # Convert to Celsius first
    if from_u == "c":
        c = value
    elif from_u == "f":
        c = (value - 32.0) * (5.0 / 9.0)
    elif from_u == "k":
        c = value - 273.15
    else:
        raise ValueError("Unknown temperature unit")

    # Convert Celsius to target
    if to_u == "c":
        return c
    elif to_u == "f":
        return c * (9.0 / 5.0) + 32.0
    elif to_u == "k":
        return c + 273.15
    else:
        raise ValueError("Unknown temperature unit")


def convert_iu(value: float, from_u: str, to_u: str, substance_key: str) -> float:
    subs = CATEGORIES["iu"]["substances"].get(substance_key)
    if not subs:
        raise ValueError("Choose a substance for IU conversion.")

    iu_to_mcg = float(subs["iu_to_mcg"])

    # Convert input to mcg as base for this substance
    if from_u == "iu":
        mcg = value * iu_to_mcg
    elif from_u == "mcg":
        mcg = value
    elif from_u == "mg":
        mcg = value * 1000.0
    else:
        raise ValueError("Unknown IU category unit")

    # Convert mcg to target
    if to_u == "iu":
        return mcg / iu_to_mcg
    elif to_u == "mcg":
        return mcg
    elif to_u == "mg":
        return mcg / 1000.0
    else:
        raise ValueError("Unknown IU category unit")


def format_number(x: float) -> str:
    if x == 0:
        return "0"
    ax = abs(x)
    if ax >= 1e12 or ax < 1e-9:
        s = f"{x:.10e}"
        return s.rstrip("0").rstrip(".")
    s = f"{x:.10f}"
    return s.rstrip("0").rstrip(".")


@tools_bp.route("/converter", methods=["GET", "POST"], endpoint="converter")
@login_required
def converter():
    categories = [(k, v["label"]) for k, v in CATEGORIES.items()]

    # Defaults
    cat = request.form.get("category") or "mass"
    value_raw = request.form.get("value") or ""
    substance = request.form.get("substance") or "vitamin_d3"

    if cat not in CATEGORIES:
        cat = "mass"

    cat_def = CATEGORIES[cat]

    from_u = request.form.get("from_unit") or cat_def["base"]
    to_u = request.form.get("to_unit") or cat_def["base"]

    # Safety: reset from/to if they don't exist in selected category
    if from_u not in cat_def["units"]:
        from_u = cat_def["base"]
    if to_u not in cat_def["units"]:
        to_u = cat_def["base"]

    units = [(uk, uv[0]) for uk, uv in cat_def["units"].items()]

    substances = []
    if cat == "iu":
        substances = [(sk, sv["label"])
                      for sk, sv in CATEGORIES["iu"]["substances"].items()]

    result: Optional[str] = None
    error: Optional[str] = None

    # Only convert when the Convert button was pressed
    if request.method == "POST" and request.form.get("do_convert") == "1":
        try:
            if value_raw.strip() == "":
                raise ValueError("Enter a value to convert.")

            value = float(value_raw)

            if cat == "temperature":
                out = convert_temperature(value, from_u, to_u)
            elif cat == "iu":
                out = convert_iu(value, from_u, to_u, substance)
            else:
                from_factor = float(cat_def["units"][from_u][1])
                to_factor = float(cat_def["units"][to_u][1])
                out = convert_linear(value, from_factor, to_factor)

            result = format_number(out)
        except Exception as e:
            error = str(e)

    return render_template(
        "tools/converter.html",
        categories=categories,
        category=cat,
        units=units,
        from_unit=from_u,
        to_unit=to_u,
        value=value_raw,
        result=result,
        error=error,
        substances=substances,
        substance=substance,
    )
