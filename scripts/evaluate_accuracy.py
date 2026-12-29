"""
发票字段提取准确率评估脚本

用法:
    python scripts/evaluate_accuracy.py

输出:
    字段级 accuracy / precision / recall
"""
import json
import sys
from pathlib import Path
from datetime import date

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from app.services.ocr import extract_text
from app.services.extractor import extract_fields

SAMPLES_DIR = Path(__file__).resolve().parent.parent / "samples"
GROUND_TRUTH_FILE = SAMPLES_DIR / "ground_truth.json"

FIELDS = ["invoice_no", "vendor_name", "invoice_date", "due_date",
          "total_amount", "tax_amount", "currency"]


def _norm(value):
    if value is None:
        return None
    if isinstance(value, date):
        return value.isoformat()
    if isinstance(value, float):
        return round(value, 2)
    return str(value).strip()


def evaluate():
    with open(GROUND_TRUTH_FILE, encoding="utf-8") as f:
        ground_truth = json.load(f)

    total_fields = 0
    correct_fields = 0
    field_stats = {f: {"tp": 0, "fp": 0, "fn": 0, "total": 0} for f in FIELDS}

    print(f"{'样本':<35} {'字段':<15} {'预测':<25} {'真实':<25} {'结果'}")
    print("-" * 110)

    for filename, truth in ground_truth.items():
        image_path = SAMPLES_DIR / filename
        if not image_path.exists():
            print(f"[跳过] 文件不存在: {image_path}")
            continue

        raw_text = extract_text(str(image_path), ".png")
        predicted = extract_fields(raw_text)

        for field in FIELDS:
            pred_val = _norm(predicted.get(field))
            true_val = _norm(truth.get(field))
            total_fields += 1
            field_stats[field]["total"] += 1

            if true_val is not None:
                if pred_val == true_val:
                    correct_fields += 1
                    field_stats[field]["tp"] += 1
                    result = "✓"
                else:
                    field_stats[field]["fp"] += 1
                    result = "✗"
            else:
                if pred_val is not None:
                    field_stats[field]["fp"] += 1
                    result = "假阳性"
                else:
                    result = "—"

            print(f"{filename:<35} {field:<15} {str(pred_val):<25} {str(true_val):<25} {result}")

    print("\n" + "=" * 60)
    print("字段级统计:")
    print(f"{'字段':<15} {'准确率':<10} {'样本数'}")
    for field in FIELDS:
        s = field_stats[field]
        acc = s["tp"] / s["total"] if s["total"] else 0
        print(f"{field:<15} {acc:<10.1%} {s['total']}")

    overall_acc = correct_fields / total_fields if total_fields else 0
    print("=" * 60)
    print(f"总体字段准确率: {overall_acc:.1%} ({correct_fields}/{total_fields})")


if __name__ == "__main__":
    evaluate()