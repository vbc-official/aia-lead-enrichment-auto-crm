#!/usr/bin/env python3
"""Python runner and input validator for aia-lead-enrichment-auto-crm."""

import argparse
import json
import sys
from pathlib import Path
from typing import Any, Dict, List

SKILL_SPEC: Dict[str, Any] = json.loads(r"""{
  "id": "463",
  "slug": "aia-lead-enrichment-auto-crm",
  "title": "Tự động làm giàu thông tin khách hàng tiềm năng và đẩy vào CRM",
  "description": "Xây dựng luồng tự động tiếp nhận Lead mới từ form/landing page, làm giàu thông tin doanh nghiệp (tra cứu MST công khai, website, ngành nghề, quy mô), chấm điểm Lead (Lead Scoring), chống trùng lặp và phân bổ tự động cho nhân viên Sales trên CRM.",
  "category": "AI Agent, Tự động hóa & BI Dữ liệu",
  "language": "vi",
  "nd30Compliant": false,
  "inputsRequired": [
    {
      "field": "Nguồn tiếp nhận Lead đầu vào",
      "detail": "Landing page, Facebook Lead Ads, Zalo Form hoặc Webhook từ website."
    },
    {
      "field": "Tiêu chí khách hàng lý tưởng (ICP)",
      "detail": "Ngành nghề mục tiêu, khu vực địa lý, quy mô nhân sự/vốn, chức danh người liên hệ."
    },
    {
      "field": "CRM đích & Quy tắc chia Lead",
      "detail": "HubSpot, Pipedrive, Zoho, Bitrix24 hoặc Lark/Sheets; cơ chế chia Round-robin hay theo khu vực/ngành."
    },
    {
      "field": "Nguồn tra cứu thông tin doanh nghiệp",
      "detail": "API tra cứu Mã số thuế công khai, tên miền email doanh nghiệp và website công ty."
    }
  ],
  "workflowSteps": [
    {
      "stepTitle": "Tiếp nhận, chuẩn hóa và kiểm tra trùng lặp trong CRM",
      "actions": [
        "Nhận webhook Lead mới, chuẩn hóa SĐT về dạng 0xxxxxxxxx, chuyển email về chữ thường và tách tên miền email (loại trừ gmail.com, yahoo.com).",
        "Tìm kiếm trong CRM theo SĐT hoặc Email hoặc MST; nếu đã tồn tại thì cập nhật thêm ghi chú hoạt động mới cho Sales đang phụ trách thay vì tạo Lead mới."
      ]
    },
    {
      "stepTitle": "Làm giàu dữ liệu doanh nghiệp từ nguồn công khai",
      "actions": [
        "Nếu có MST hoặc tên công ty: tra cứu thông tin đăng ký doanh nghiệp công khai (Tên pháp nhân, Địa chỉ, Ngành nghề chính, Trạng thái hoạt động).",
        "Nếu có website/tên miền doanh nghiệp: tóm tắt nhanh lĩnh vực hoạt động và sản phẩm dịch vụ từ trang chủ/giới thiệu bằng AI."
      ]
    },
    {
      "stepTitle": "Chấm điểm Lead (Lead Scoring) dựa trên Fit + Intent",
      "actions": [
        "Chấm điểm Fit theo mức độ khớp ICP (đúng ngành +30, có email công ty +15, đúng khu vực +15, quy mô phù hợp +20).",
        "Chấm điểm Intent theo hành vi điền form (chọn gói doanh nghiệp +20, để lại ghi chú nhu cầu cụ thể +10) và phân hạng A/B/C."
      ]
    },
    {
      "stepTitle": "Đẩy vào CRM và phân bổ tự động (Lead Routing)",
      "actions": [
        "Tạo Deal/Lead trên CRM với đầy đủ thông tin đã làm giàu kèm tóm tắt 3 gạch đầu dòng giúp Sales nắm bối cảnh ngay.",
        "Phân bổ cho Sales theo quy tắc (Hạng A giao ngay cho Senior Sales theo vòng tròn Round-robin; Hạng C đưa vào chuỗi Email nuôi dưỡng tự động)."
      ]
    },
    {
      "stepTitle": "Thông báo tức thì và đo SLA tiếp nhận của Sales",
      "actions": [
        "Gửi tin nhắn Slack/Telegram/Zalo gắn thẻ Sales phụ trách kèm nút bấm mở thẳng hồ sơ CRM.",
        "Theo dõi nếu sau 30 phút Lead hạng A chưa chuyển trạng thái 'Đã liên hệ' thì nhắc lại hoặc điều chuyển cho người khác."
      ]
    }
  ],
  "rules": [
    "Lead_Score = Fit_Score (0-70 điểm) + Intent_Score (0-30 điểm); Hạng A >= 75 điểm, Hạng B: 45-74 điểm, Hạng C < 45 điểm.",
    "Quy tắc chống trùng: Match(Normalized_Phone) OR Match(Lowercase_Email) -> Update Activity, DO NOT Create Duplicate.",
    "Bảo vệ nguồn dữ liệu: Không gọi scrape trái phép các mạng xã hội có điều khoản cấm thu thập tự động; ưu tiên tra cứu MST công khai và website doanh nghiệp."
  ],
  "pitfalls": [
    "Không chuẩn hóa SĐT (+84 vs 0) trước khi tìm trùng khiến cùng một khách hàng tạo ra 2-3 hồ sơ khác nhau trên CRM.",
    "Gửi Lead rác (spam, SĐT giả) thẳng vào nhóm Sales làm giảm uy tín hệ thống và khiến Sales bỏ qua cảnh báo.",
    "Làm giàu thông tin quá chậm (> 5 phút) làm lỡ thời điểm vàng gọi lại khi khách hàng vừa điền form xong."
  ],
  "checklist": [
    "Luồng chuẩn hóa dữ liệu đầu vào và kiểm tra trùng đa khóa trên CRM.",
    "Module làm giàu thông tin doanh nghiệp từ MST công khai và website.",
    "Bảng công thức chấm điểm Lead Scoring (Fit + Intent) theo ICP công ty.",
    "Cơ chế phân bổ Lead tự động (Round-robin/Territory) kèm cảnh báo SLA phản hồi."
  ]
}""")


def build_template() -> Dict[str, str]:
    """Create starter JSON keyed by every required field."""
    return {item["field"]: "" for item in SKILL_SPEC["inputsRequired"]}


def validate_payload(payload: Dict[str, Any]) -> Dict[str, Any]:
    """Validate input JSON against required fields."""
    missing: List[str] = []
    present: List[str] = []
    for item in SKILL_SPEC["inputsRequired"]:
        field = item["field"]
        val = payload.get(field)
        if val is None or (isinstance(val, str) and not val.strip()):
            missing.append(field)
        else:
            present.append(field)
    total = len(SKILL_SPEC["inputsRequired"])
    score = round((len(present) / total) * 100, 1) if total else 100.0
    return {
        "skill": SKILL_SPEC["slug"],
        "ready": len(missing) == 0,
        "readinessPercent": score,
        "presentFields": present,
        "missingFields": missing,
    }


def render_runbook(payload: Dict[str, Any]) -> str:
    """Render structured Markdown runbook from supplied inputs."""
    lines = [
        f"# Runbook: [{SKILL_SPEC['id']}] {SKILL_SPEC['title']}",
        f"- Category: {SKILL_SPEC['category']}",
        "",
        "## Provided Inputs",
    ]
    for item in SKILL_SPEC["inputsRequired"]:
        field = item["field"]
        lines.append(f"- **{field}**: {payload.get(field, '<missing>')}")
    lines.append("")
    lines.append("## Workflow Steps")
    for idx, step in enumerate(SKILL_SPEC["workflowSteps"], start=1):
        lines.append(f"{idx}. **{step['stepTitle']}**")
        for act in step["actions"]:
            lines.append(f"   - {act}")
    lines.append("")
    lines.append("## Checklist")
    for chk in SKILL_SPEC["checklist"]:
        lines.append(f"- [ ] {chk}")
    return "\n".join(lines)


def main() -> int:
    parser = argparse.ArgumentParser(description=f"Runner for {SKILL_SPEC['slug']}")
    parser.add_argument("--info", action="store_true")
    parser.add_argument("--checklist", action="store_true")
    parser.add_argument("--template", metavar="FILE")
    parser.add_argument("--validate", metavar="FILE")
    parser.add_argument("--runbook", metavar="FILE")
    args = parser.parse_args()

    if args.template:
        out_path = Path(args.template)
        out_path.write_text(json.dumps(build_template(), indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
        print(f"Wrote starter input template to {out_path}")
        return 0
    if args.validate:
        data = json.loads(Path(args.validate).read_text(encoding="utf-8"))
        report = validate_payload(data)
        print(json.dumps(report, indent=2, ensure_ascii=False))
        return 0 if report["ready"] else 2
    if args.runbook:
        data = json.loads(Path(args.runbook).read_text(encoding="utf-8"))
        print(render_runbook(data))
        return 0
    if args.checklist:
        for idx, chk in enumerate(SKILL_SPEC["checklist"], start=1):
            print(f"{idx}. [ ] {chk}")
        return 0

    print(json.dumps({
        "id": SKILL_SPEC["id"],
        "slug": SKILL_SPEC["slug"],
        "title": SKILL_SPEC["title"],
        "category": SKILL_SPEC["category"],
        "requiredInputCount": len(SKILL_SPEC["inputsRequired"]),
        "workflowStepCount": len(SKILL_SPEC["workflowSteps"]),
    }, indent=2, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    sys.exit(main())
