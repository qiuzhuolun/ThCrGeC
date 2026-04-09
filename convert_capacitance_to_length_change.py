import argparse
import csv
from pathlib import Path


CALIBRATION_C0_PF = 15.538369
CALIBRATION_FACTOR_UM = 695.407
INITIAL_LENGTH_MM = 0.506
INITIAL_LENGTH_UM = INITIAL_LENGTH_MM * 1000.0


def delta_l_um_from_capacitance(capacitance_pf: float) -> float:
    c = capacitance_pf
    c0 = CALIBRATION_C0_PF
    return (
        CALIBRATION_FACTOR_UM
        * (1.0 - c * c0 / 3600.0)
        * (c0 - c)
        / (c0 * c)
    )


def build_default_output_path(input_path: Path) -> Path:
    return input_path.with_name(f"{input_path.stem}_RelativeLengthZeroed.csv")


def main() -> None:
    parser = argparse.ArgumentParser(
        description=(
            "Convert capacitance data to length change and zero the relative "
            "length change at the first row."
        )
    )
    parser.add_argument("input_csv", type=Path, help="Input CSV with a C(pF) column.")
    parser.add_argument(
        "-o",
        "--output-csv",
        type=Path,
        help="Output CSV path. Defaults to <input>_RelativeLengthZeroed.csv.",
    )
    args = parser.parse_args()

    input_path = args.input_csv
    output_path = args.output_csv or build_default_output_path(input_path)

    with input_path.open("r", newline="", encoding="utf-8-sig") as infile:
        reader = csv.DictReader(infile)
        rows = list(reader)

    if not rows:
        raise ValueError(f"No data rows found in {input_path}")

    if "C(pF)" not in rows[0]:
        raise KeyError("Input CSV must contain a 'C(pF)' column.")

    relative_changes = []
    for row in rows:
        capacitance_pf = float(row["C(pF)"])
        delta_l_um = delta_l_um_from_capacitance(capacitance_pf)
        relative_change = delta_l_um / INITIAL_LENGTH_UM

        row["Delta_L(um)"] = f"{delta_l_um:.12g}"
        row["Delta_L_over_L0"] = f"{relative_change:.12g}"
        relative_changes.append(relative_change)

    zero_reference = relative_changes[0]
    for row, relative_change in zip(rows, relative_changes):
        row["Delta_L_over_L0_zeroed"] = f"{(relative_change - zero_reference):.12g}"

    fieldnames = list(rows[0].keys())
    output_path.parent.mkdir(parents=True, exist_ok=True)
    with output_path.open("w", newline="", encoding="utf-8") as outfile:
        writer = csv.DictWriter(outfile, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(rows)

    print(f"Saved converted data to: {output_path}")


if __name__ == "__main__":
    main()
