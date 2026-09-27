from decimal import Decimal, ROUND_HALF_UP


def round2(value: Decimal) -> Decimal:
    return Decimal(value).quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)


def compute_line_item(qty: Decimal, rate: Decimal, discount_pct: Decimal, gst_pct: Decimal, *, interstate: bool = False):
    """
    Returns a dict with taxable_value, cgst, sgst, igst, cess (=0), amount for one line item.
    Intra-state (same state) -> split GST into CGST + SGST.
    Inter-state -> full GST as IGST.
    """
    gross = qty * rate
    discount_amt = gross * (discount_pct / Decimal(100))
    taxable = gross - discount_amt
    gst_amt = taxable * (gst_pct / Decimal(100))

    if interstate:
        cgst = Decimal(0)
        sgst = Decimal(0)
        igst = gst_amt
    else:
        cgst = gst_amt / 2
        sgst = gst_amt / 2
        igst = Decimal(0)

    amount = taxable + gst_amt

    return {
        "taxable_value": round2(taxable),
        "cgst": round2(cgst),
        "sgst": round2(sgst),
        "igst": round2(igst),
        "cess": Decimal("0.00"),
        "amount": round2(amount),
    }


def sum_bill_totals(items: list[dict]) -> dict:
    keys = ["taxable_value", "cgst", "sgst", "igst", "cess", "amount"]
    totals = {k: Decimal("0.00") for k in keys}
    for it in items:
        for k in keys:
            totals[k] += Decimal(it[k])
    return totals
