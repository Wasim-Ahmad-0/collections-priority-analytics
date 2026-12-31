import argparse
import os
import pandas as pd
from dotenv import load_dotenv
from sqlalchemy import create_engine
from sqlalchemy.engine import URL

load_dotenv()

# Respectful hand-written fallback templates (English & Hindi)
HANDWRITTEN_TEMPLATES = {
    ("Tier 1: Priority Call", "WhatsApp", "English"): (
        "Hello, we noticed recent payment delays on your credit account. "
        "We would like to help you find a manageable repayment option. "
        "Please reply with a convenient time between 8 AM and 7 PM for a brief call."
    ),
    ("Tier 1: Priority Call", "WhatsApp", "Hindi"): (
        "नमस्ते, हमने आपके क्रेडिट खाते में हाल की भुगतान देरी देखी है। "
        "हम आपके लिए एक आसान भुगतान विकल्प ढूंढने में मदद करना चाहते हैं। "
        "कृपया सुबह 8 बजे से शाम 7 बजे के बीच बात करने का सुविधाजनक समय बताएं।"
    ),
    ("Tier 1: Priority Call", "Call", "English"): (
        "Good day. I am calling from the customer support team regarding your credit account. "
        "We see some past overdue payments and want to check if a flexible payment plan "
        "would help make your upcoming payments easier to manage."
    ),
    ("Tier 1: Priority Call", "Call", "Hindi"): (
        "नमस्ते। मैं आपके क्रेडिट खाते के संबंध में कस्टमर सपोर्ट टीम से बात कर रहा हूँ। "
        "हमने कुछ पिछले बकाया भुगतान देखे हैं और जानना चाहते हैं कि क्या एक लचीली "
        "भुगतान योजना आपके लिए मददगार होगी।"
    ),
    ("Tier 2: Proactive Outreach", "SMS", "English"): (
        "Reminder: Your credit utilization is currently high. If you would like to explore "
        "a flexible repayment schedule or due-date adjustment, reply HELP or reach us "
        "between 8 AM and 7 PM."
    ),
    ("Tier 2: Proactive Outreach", "SMS", "Hindi"): (
        "अनुस्मारक: आपके क्रेडिट कार्ड/खाते का उपयोग वर्तमान में अधिक है। यदि आप आसान किस्त "
        "या भुगतान तिथि में बदलाव के बारे में जानना चाहते हैं, तो सुबह 8 से शाम 7 बजे के बीच संपर्क करें।"
    ),
}

# Only non-PII archetypes are ever sent to Gemini (no borrower IDs, incomes, or raw rows)
ARCHETYPES = [
    {
        "archetype_id": "A1",
        "tier": "Tier 1: Priority Call",
        "reason_1": "Past 90+ days late history",
        "reason_2": "High credit utilization",
        "channel": "WhatsApp",
        "language": "English",
    },
    {
        "archetype_id": "A2",
        "tier": "Tier 1: Priority Call",
        "reason_1": "Past 90+ days late history",
        "reason_2": "High credit utilization",
        "channel": "WhatsApp",
        "language": "Hindi",
    },
    {
        "archetype_id": "A3",
        "tier": "Tier 1: Priority Call",
        "reason_1": "Past 30-59 days late history",
        "reason_2": "Past 60-89 days late history",
        "channel": "Call",
        "language": "English",
    },
    {
        "archetype_id": "A4",
        "tier": "Tier 1: Priority Call",
        "reason_1": "Past 30-59 days late history",
        "reason_2": "Past 60-89 days late history",
        "channel": "Call",
        "language": "Hindi",
    },
    {
        "archetype_id": "A5",
        "tier": "Tier 2: Proactive Outreach",
        "reason_1": "High credit utilization",
        "reason_2": "Past 30-59 days late history",
        "channel": "SMS",
        "language": "English",
    },
    {
        "archetype_id": "A6",
        "tier": "Tier 2: Proactive Outreach",
        "reason_1": "High credit utilization",
        "reason_2": "Past 30-59 days late history",
        "channel": "SMS",
        "language": "Hindi",
    },
]

BANNED_TERMS = [
    "arrest", "police", "jail", "sue", "legal action", "threat", "seize",
    "defaulted", "shame", "गिरफ्तार", "पुलिस", "जेल", "धमकी", "कानूनी कार्रवाई",
    "$", "₹", "rs.", "inr", "usd",
]


def check_draft(text, channel):
    if not text or not text.strip():
        return False, "Empty draft"
    max_len = 360 if channel in ("SMS", "WhatsApp") else 600
    if len(text) > max_len:
        return False, f"Too long ({len(text)} chars > {max_len})"
    lower_text = text.lower()
    for term in BANNED_TERMS:
        if term in lower_text:
            return False, f"Contains restricted term or currency symbol: '{term}'"
    return True, "Passed automated tone, length, and no-amount checks"


def generate_gemini_variant(client, arch):
    prompt = (
        f"Write ONE short, respectful, empathetic collections outreach message.\n"
        f"Risk Tier: {arch['tier']}\n"
        f"Risk Drivers: {arch['reason_1']}; {arch['reason_2']}\n"
        f"Channel: {arch['channel']}\n"
        f"Language: {arch['language']}\n"
        f"Rules:\n"
        f"- Output ONLY the message text, no quotes or commentary.\n"
        f"- Keep SMS/WhatsApp under 300 characters and Call scripts under 450 characters.\n"
        f"- Do NOT mention any dollar/rupee amounts, borrower names, or legal threats.\n"
        f"- Mention our supportive contact window (8 AM to 7 PM) and flexible repayment help."
    )
    response = client.models.generate_content(
        model="gemini-3.5-flash-lite",
        contents=prompt,
    )
    return response.text.strip()


def main():
    parser = argparse.ArgumentParser(description="Generate English/Hindi drafts with Gemini + template fallback")
    parser.add_argument("--no-api", action="store_true", help="Force template fallback mode (no Gemini API call)")
    args = parser.parse_args()

    api_key = os.getenv("GEMINI_API_KEY", "").strip()
    client = None
    use_gemini = bool(api_key) and not args.no_api

    if use_gemini:
        try:
            from google import genai
            client = genai.Client(api_key=api_key)
            print("Gemini API key detected. Generating AI variants alongside hand-written templates...")
        except Exception as exc:
            print(f"Could not initialize Gemini SDK ({exc}). Falling back to hand-written templates.")
            use_gemini = False
    else:
        print("Running in template-fallback mode (no API key or --no-api set).")

    records = []
    for arch in ARCHETYPES:
        key = (arch["tier"], arch["channel"], arch["language"])
        base_msg = HANDWRITTEN_TEMPLATES[key]
        passed, note = check_draft(base_msg, arch["channel"])
        records.append({
            **arch,
            "source": "Handwritten Template",
            "draft_text": base_msg,
            "code_check_passed": passed,
            "code_check_note": note,
            "human_review_status": "APPROVED_BASELINE",
        })

        if use_gemini and client is not None:
            try:
                ai_msg = generate_gemini_variant(client, arch)
                ai_passed, ai_note = check_draft(ai_msg, arch["channel"])
                records.append({
                    **arch,
                    "source": "Gemini Variant (gemini-3.5-flash-lite)",
                    "draft_text": ai_msg,
                    "code_check_passed": ai_passed,
                    "code_check_note": ai_note,
                    "human_review_status": "PENDING_EYE_REVIEW" if ai_passed else "REJECTED_BY_CODE_CHECK",
                })
            except Exception as exc:
                print(f"Gemini call failed for {arch['archetype_id']} ({exc}); template fallback remains active.")

    drafts_df = pd.DataFrame(records)

    # Save to PostgreSQL
    db_url = URL.create(
        drivername="postgresql+psycopg2",
        username=os.getenv("DB_USER"),
        password=os.getenv("DB_PASSWORD"),
        host=os.getenv("DB_HOST"),
        port=int(os.getenv("DB_PORT", 5432)),
        database=os.getenv("DB_NAME"),
    )
    engine = create_engine(db_url)
    drafts_df.to_sql("outreach_message_drafts", engine, if_exists="replace", index=False)

    # Export readable markdown for eye review
    md_lines = [
        "# Outreach Message Drafts & Compliance Review (Phase 7)\n",
        "Only risk tier, reason codes, channel, and language are sent to Gemini—never borrower records.\n",
    ]
    for _, r in drafts_df.iterrows():
        status = "PASS" if r["code_check_passed"] else "FAIL"
        md_lines.extend([
            f"### {r['archetype_id']} | {r['tier']} | {r['channel']} ({r['language']}) — {r['source']}",
            f"- **Drivers:** {r['reason_1']} + {r['reason_2']}",
            f"- **Code Check:** `{status}` ({r['code_check_note']})",
            f"- **Human Review:** `{r['human_review_status']}`",
            f"> {r['draft_text']}\n",
        ])

    with open("docs/message_drafts_review.md", "w", encoding="utf-8") as f:
        f.write("\n".join(md_lines))

    print(f"\nSaved {len(drafts_df)} drafts to PostgreSQL (outreach_message_drafts) and docs/message_drafts_review.md.")
    print(drafts_df[["archetype_id", "language", "channel", "source", "code_check_passed"]].to_string(index=False))


if __name__ == "__main__":
    main()