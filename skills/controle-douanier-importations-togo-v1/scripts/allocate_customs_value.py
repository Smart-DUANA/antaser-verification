#!/usr/bin/env python3
"""Repartit FOB, fret et assurance par produit avec equilibre exact en XOF."""

import argparse
import csv
import json
import re
import unicodedata
from decimal import Decimal, InvalidOperation, ROUND_FLOOR, ROUND_HALF_UP
from pathlib import Path


ALIASES = {
    "reference": ("reference", "ref", "sku", "article"),
    "description": ("description", "designation", "produit", "marchandise"),
    "gross_weight": ("gross_weight_kg", "poids_brut_kg", "pb_kg", "poids_brut", "pb"),
    "net_weight": ("net_weight_kg", "poids_net_kg", "pn_kg", "poids_net", "pn"),
    "fob": ("fob_xof", "valeur_fob_xof", "montant_fob_xof", "fob"),
}
OUTPUT_COLUMNS = (
    "fob_xof_source",
    "fob_xof_reparti",
    "fret_xof_reparti",
    "assurance_xof_repartie",
    "caf_xof",
    "cle_fret_pb",
    "cle_assurance_fob",
)


def normalize_key(value):
    decomposed = unicodedata.normalize("NFKD", value.strip().lower())
    plain = "".join(char for char in decomposed if not unicodedata.combining(char))
    return re.sub(r"[^a-z0-9]+", "_", plain).strip("_")


def parse_decimal(value, label):
    text = str(value or "").strip().replace("\u00a0", "").replace(" ", "")
    if not text:
        return Decimal("0")
    if "," in text and "." in text:
        if text.rfind(",") > text.rfind("."):
            text = text.replace(".", "").replace(",", ".")
        else:
            text = text.replace(",", "")
    elif "," in text:
        text = text.replace(",", ".")
    try:
        number = Decimal(text)
    except InvalidOperation as exc:
        raise ValueError(f"Valeur numerique invalide pour {label}: {value!r}") from exc
    if number < 0:
        raise ValueError(f"Valeur negative interdite pour {label}: {value!r}")
    return number


def round_xof(value):
    return int(value.quantize(Decimal("1"), rounding=ROUND_HALF_UP))


def allocate_integer(total, weights, label):
    if total < 0:
        raise ValueError(f"Total negatif interdit pour {label}")
    weight_total = sum(weights, Decimal("0"))
    if total == 0:
        return [0] * len(weights)
    if weight_total <= 0:
        raise ValueError(f"Impossible de repartir {label}: somme des cles nulle")

    exact = [Decimal(total) * weight / weight_total for weight in weights]
    allocated = [int(value.to_integral_value(rounding=ROUND_FLOOR)) for value in exact]
    residual = total - sum(allocated)
    order = sorted(range(len(exact)), key=lambda index: (exact[index] - allocated[index], -index), reverse=True)
    for index in order[:residual]:
        allocated[index] += 1
    if sum(allocated) != total:
        raise AssertionError(f"Echec d'equilibre pour {label}")
    return allocated


def detect_dialect(text):
    try:
        return csv.Sniffer().sniff(text[:4096], delimiters=";,\t")
    except csv.Error:
        return csv.excel


def resolve_columns(fieldnames):
    normalized = {normalize_key(name): name for name in fieldnames or []}
    resolved = {}
    for logical, aliases in ALIASES.items():
        match = next((normalized[normalize_key(alias)] for alias in aliases if normalize_key(alias) in normalized), None)
        if logical in ("gross_weight", "fob") and match is None:
            raise ValueError(f"Colonne obligatoire absente pour {logical}: {', '.join(aliases)}")
        resolved[logical] = match
    return resolved


def read_input(path):
    text = path.read_text(encoding="utf-8-sig")
    dialect = detect_dialect(text)
    reader = csv.DictReader(text.splitlines(), dialect=dialect)
    rows = list(reader)
    if not rows:
        raise ValueError("Le fichier d'entree ne contient aucune ligne produit")
    return rows, list(reader.fieldnames or []), dialect


def main():
    parser = argparse.ArgumentParser(description="Repartit la valeur en douane par produit.")
    parser.add_argument("input_csv", help="CSV avec au minimum PB et FOB par ligne")
    parser.add_argument("--freight-xof", required=True, help="Fret total reel en XOF")
    parser.add_argument("--insurance-xof", required=True, help="Assurance totale reelle en XOF")
    parser.add_argument("--fob-total-xof", help="FOB total cible en XOF; somme arrondie des lignes sinon")
    parser.add_argument("--output", "-o", required=True, help="CSV de sortie")
    args = parser.parse_args()

    input_path = Path(args.input_csv)
    rows, fieldnames, dialect = read_input(input_path)
    columns = resolve_columns(fieldnames)

    gross_weights = [parse_decimal(row.get(columns["gross_weight"]), f"PB ligne {index}") for index, row in enumerate(rows, 1)]
    source_fob = [parse_decimal(row.get(columns["fob"]), f"FOB ligne {index}") for index, row in enumerate(rows, 1)]
    freight_total = round_xof(parse_decimal(args.freight_xof, "fret total"))
    insurance_total = round_xof(parse_decimal(args.insurance_xof, "assurance totale"))
    fob_total = (
        round_xof(parse_decimal(args.fob_total_xof, "FOB total"))
        if args.fob_total_xof is not None
        else round_xof(sum(source_fob, Decimal("0")))
    )

    fob_allocated = allocate_integer(fob_total, source_fob, "FOB")
    freight_allocated = allocate_integer(freight_total, gross_weights, "fret")
    insurance_weights = [Decimal(value) for value in fob_allocated]
    insurance_allocated = allocate_integer(insurance_total, insurance_weights, "assurance")
    gross_total = sum(gross_weights, Decimal("0"))

    output_rows = []
    for index, row in enumerate(rows):
        result = dict(row)
        result["fob_xof_source"] = str(source_fob[index])
        result["fob_xof_reparti"] = fob_allocated[index]
        result["fret_xof_reparti"] = freight_allocated[index]
        result["assurance_xof_repartie"] = insurance_allocated[index]
        result["caf_xof"] = fob_allocated[index] + freight_allocated[index] + insurance_allocated[index]
        result["cle_fret_pb"] = str(gross_weights[index] / gross_total) if gross_total else "0"
        result["cle_assurance_fob"] = str(Decimal(fob_allocated[index]) / Decimal(fob_total)) if fob_total else "0"
        output_rows.append(result)

    output_path = Path(args.output)
    output_path.parent.mkdir(parents=True, exist_ok=True)
    output_fields = list(fieldnames) + [name for name in OUTPUT_COLUMNS if name not in fieldnames]
    delimiter = getattr(dialect, "delimiter", ";")
    with output_path.open("w", encoding="utf-8-sig", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=output_fields, delimiter=delimiter)
        writer.writeheader()
        writer.writerows(output_rows)

    summary = {
        "lignes": len(rows),
        "poids_brut_total_kg": str(gross_total),
        "fob_total_xof": sum(fob_allocated),
        "fret_total_xof": sum(freight_allocated),
        "assurance_totale_xof": sum(insurance_allocated),
        "caf_total_xof": sum(int(row["caf_xof"]) for row in output_rows),
        "output": str(output_path.resolve()),
    }
    print(json.dumps(summary, ensure_ascii=False))


if __name__ == "__main__":
    main()
