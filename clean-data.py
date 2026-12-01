import argparse
import csv
import json
import re
import sys
from collections import Counter
from datetime import datetime
from decimal import Decimal, InvalidOperation
from pathlib import Path
from typing import Any


NULL_MARKERS = {"", "na", "n/a", "nan", "none", "null"}

# Add formats here when the source data uses another known date representation.
DATETIME_FORMATS = (
    "%Y-%m-%d %H:%M:%S",
    "%Y-%m-%d %H:%M",
    "%Y-%m-%d",
    "%m/%d/%Y %H:%M:%S",
    "%m/%d/%Y %H:%M",
    "%m/%d/%Y",
    "%d/%m/%Y %H:%M:%S",
    "%d/%m/%Y %H:%M",
    "%d/%m/%Y",
    "%m-%d-%Y %H:%M:%S",
    "%m-%d-%Y %H:%M",
    "%m-%d-%Y",
    "%d-%m-%Y %H:%M:%S",
    "%d-%m-%Y %H:%M",
    "%d-%m-%Y",
    "%H:%M %Y-%m-%d",
    "%H:%M %Y/%m/%d",
)

# Canonical values are lowercase to make grouping and reporting consistent.
STATUS_ALIASES = {
    "fail": "failed",
    "failed": "failed",
    "failure": "failed",
    "success": "success",
    "succeed": "success",
    "succeeded": "success",
}

CARD_TYPE_ALIASES = {
    "visa": "visa",
    "vsa": "visa",
    "mastercard": "master card",
    "master card": "master card",
    "master-card": "master card",
    "mastcard": "master card",
    "master card ": "master card",
    "amex": "amex",
    "american express": "amex",
    "discover": "discover",
}

CITY_ALIASES = {
    "thr": "tehran",
    "thran": "tehran",
    "tehran": "tehran",
    "karaj": "karaj",
    "isfahan": "isfahan",
    "tabriz": "tabriz",
    "shiraz": "shiraz",
    "qom": "qom",
    "mashhad": "mashhad",
    "sanandaj": "sanandaj",
    "hamadan": "hamadan",
}


def normalize_column_name(name: str) -> str:
    """Standardize column names to lowercase snake_case."""
    name = name.strip().casefold()
    name = re.sub(r"[^a-z0-9]+", "_", name)
    return name.strip("_") or "unnamed"


def normalize_value(value: str) -> str:
    """Trim whitespace and convert common missing markers to empty strings."""
    value = value.strip()
    return "" if value.casefold() in NULL_MARKERS else value


def normalize_category(value: str, aliases: dict[str, str]) -> str:
    """Lowercase a categorical value and map known variants to one value."""
    normalized = re.sub(r"\s+", " ", normalize_value(value).casefold())
    if not normalized:
        return ""
    return aliases.get(normalized, normalized)


def clean_datetime(value: str) -> tuple[str, bool]:
    """Convert recognized date/time values to YYYY-MM-DD HH:MM:SS."""
    value = normalize_value(value)
    if not value:
        return "", False

    # ISO values, including timestamps with a T separator or timezone.
    try:
        parsed = datetime.fromisoformat(value.replace("Z", "+00:00"))
        return parsed.strftime("%Y-%m-%d %H:%M:%S"), False
    except ValueError:
        pass

    matches = set()
    for date_format in DATETIME_FORMATS:
        try:
            matches.add(datetime.strptime(value, date_format))
        except ValueError:
            continue

    # Do not guess when a date such as 04/05/2025 has two interpretations.
    if len(matches) == 1:
        parsed = next(iter(matches))
        return parsed.strftime("%Y-%m-%d %H:%M:%S"), False

    return value, True


def clean_number(value: str) -> tuple[str, bool]:
    """Validate numeric fields without changing their meaning."""
    value = normalize_value(value)
    if not value:
        return "", False

    try:
        number = Decimal(value.replace(",", ""))
        if not number.is_finite():
            return value, True
        # Avoid trailing .0 for whole numbers; retain decimals otherwise.
        if number == number.to_integral_value():
            return str(number.quantize(Decimal("1"))), False
        return format(number.normalize(), "f"), False
    except InvalidOperation:
        return value, True


def clean_field(column_name: str, value: str, stats: Counter) -> str:
    """Apply column-specific cleaning rules."""
    original = value
    value = normalize_value(value)

    if value != original:
        stats["values_trimmed_or_missing_normalized"] += 1

    if not value:
        stats[f"missing_{column_name}"] += 1
        return ""

    if column_name == "status":
        cleaned = normalize_category(value, STATUS_ALIASES)
        if cleaned != value:
            stats["status_values_standardized"] += 1
        return cleaned

    if column_name in {"card_type", "card", "payment_card_type"}:
        cleaned = normalize_category(value, CARD_TYPE_ALIASES)
        if cleaned != value:
            stats["card_type_values_standardized"] += 1
        return cleaned

    if column_name in {"city", "location_city"}:
        cleaned = normalize_category(value, CITY_ALIASES)
        if cleaned != value:
            stats["city_values_standardized"] += 1
        return cleaned

    if column_name in {"time", "date", "datetime", "transaction_date", "created_at"} or column_name.endswith("_at"):
        cleaned, invalid = clean_datetime(value)
        if invalid:
            stats["invalid_dates"] += 1
        return cleaned

    if column_name in {
        "amount", "fees", "fee", "discount", "balance", "balance_before",
        "balance_after", "price", "total"
    }:
        cleaned, invalid = clean_number(value)
        if invalid:
            stats[f"invalid_numeric_{column_name}"] += 1
        else:
            try:
                if cleaned and Decimal(cleaned) < 0:
                    stats[f"negative_{column_name}_values"] += 1
            except InvalidOperation:
                pass
        return cleaned

    # General text is lowercase and whitespace is collapsed.
    cleaned = re.sub(r"\s+", " ", value.casefold())
    if cleaned != value:
        stats["text_values_lowercased"] += 1
    return cleaned


def clean_dataset(input_path: Path, output_dir: Path) -> dict[str, Any]:
    output_dir.mkdir(parents=True, exist_ok=True)
    output_path = output_dir / f"{input_path.stem}_cleaned.csv"

    stats = Counter()
    seen_rows = set()

    with input_path.open("r", encoding="utf-8-sig", newline="") as source:
        reader = csv.reader(source)
        headers = next(reader, None)

        if not headers:
            raise ValueError(f"{input_path} has no header row.")

        cleaned_headers = [normalize_column_name(header) for header in headers]

        # Keep column names unique after normalization.
        header_counts = Counter()
        unique_headers = []
        for header in cleaned_headers:
            header_counts[header] += 1
            if header_counts[header] > 1:
                header = f"{header}_{header_counts[header]}"
            unique_headers.append(header)
        cleaned_headers = unique_headers

        with output_path.open("w", encoding="utf-8", newline="") as destination:
            writer = csv.writer(destination)
            writer.writerow(cleaned_headers)

            for row in reader:
                stats["rows_processed"] += 1

                if not row or all(not normalize_value(value) for value in row):
                    stats["empty_rows_removed"] += 1
                    continue

                if len(row) != len(headers):
                    stats["malformed_rows"] += 1
                    continue

                cleaned_row = [
                    clean_field(column_name, value, stats)
                    for column_name, value in zip(cleaned_headers, row)
                ]

                row_key = tuple(cleaned_row)
                if row_key in seen_rows:
                    stats["duplicate_rows_removed"] += 1
                    continue

                seen_rows.add(row_key)
                writer.writerow(cleaned_row)
                stats["rows_written"] += 1

    return {
        "input_file": str(input_path),
        "output_file": str(output_path),
        "statistics": dict(stats),
    }


def main() -> int:
    script_dir = Path(__file__).resolve().parent

    parser = argparse.ArgumentParser(
        description="Clean and standardize CSV transaction datasets."
    )
    parser.add_argument(
        "path",
        nargs="?",
        type=Path,
        default=script_dir / "raw",
        help="CSV file or directory to clean (default: ./raw).",
    )
    parser.add_argument(
        "--output",
        type=Path,
        default=script_dir / "output",
        help="Output directory for cleaned CSV files (default: ./output).",
    )
    args = parser.parse_args()

    try:
        if args.path.is_file():
            if args.path.suffix.casefold() != ".csv":
                raise ValueError("Input file must be a CSV file.")
            files = [args.path]
        elif args.path.is_dir():
            files = sorted(
                path for path in args.path.rglob("*.csv")
                if path.is_file()
            )
        else:
            raise ValueError(f"Input path does not exist: {args.path}")

        if not files:
            raise ValueError("No CSV files found.")

        output_resolved = args.output.resolve()
        for file in files:
            resolved = file.resolve()
            if resolved == output_resolved or output_resolved in resolved.parents:
                raise ValueError(
                    "The output directory must not contain input CSV files."
                )

        reports = []
        for file in files:
            print(f"Cleaning: {file}")
            report = clean_dataset(file, args.output)
            reports.append(report)
            print(json.dumps(report, indent=2))

        args.output.mkdir(parents=True, exist_ok=True)
        report_path = args.output / "cleaning_report.json"
        report_path.write_text(
            json.dumps({"datasets": reports}, indent=2) + "\n",
            encoding="utf-8",
        )
        print(f"\nCleaning completed. Report: {report_path}")

    except (OSError, UnicodeError, csv.Error, ValueError) as error:
        parser.error(str(error))

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
