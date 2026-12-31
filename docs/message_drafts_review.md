# Outreach Message Drafts & Compliance Review (Phase 7)

Only risk tier, reason codes, channel, and language are sent to Gemini—never borrower records.

### A1 | Tier 1: Priority Call | WhatsApp (English) — Handwritten Template
- **Drivers:** Past 90+ days late history + High credit utilization
- **Code Check:** `PASS` (Passed automated tone, length, and no-amount checks)
- **Human Review:** `APPROVED_BASELINE`
> Hello, we noticed recent payment delays on your credit account. We would like to help you find a manageable repayment option. Please reply with a convenient time between 8 AM and 7 PM for a brief call.

### A1 | Tier 1: Priority Call | WhatsApp (English) — Gemini Variant (gemini-3.5-flash-lite)
- **Drivers:** Past 90+ days late history + High credit utilization
- **Code Check:** `PASS` (Passed automated tone, length, and no-amount checks)
- **Human Review:** `PENDING_EYE_REVIEW`
> Hi, we understand things can be challenging right now and we want to help you get back on track. Flexible repayment options are available. Please reach out to us any day between 8 AM and 7 PM so we can support you.

### A2 | Tier 1: Priority Call | WhatsApp (Hindi) — Handwritten Template
- **Drivers:** Past 90+ days late history + High credit utilization
- **Code Check:** `PASS` (Passed automated tone, length, and no-amount checks)
- **Human Review:** `APPROVED_BASELINE`
> नमस्ते, हमने आपके क्रेडिट खाते में हाल की भुगतान देरी देखी है। हम आपके लिए एक आसान भुगतान विकल्प ढूंढने में मदद करना चाहते हैं। कृपया सुबह 8 बजे से शाम 7 बजे के बीच बात करने का सुविधाजनक समय बताएं।

### A2 | Tier 1: Priority Call | WhatsApp (Hindi) — Gemini Variant (gemini-3.5-flash-lite)
- **Drivers:** Past 90+ days late history + High credit utilization
- **Code Check:** `PASS` (Passed automated tone, length, and no-amount checks)
- **Human Review:** `PENDING_EYE_REVIEW`
> नमस्ते, आपकी वर्तमान वित्तीय स्थिति को समझते हुए हम आपकी सहायता के लिए उपलब्ध हैं। आपके खाते के समाधान और आसान भुगतान विकल्पों पर चर्चा करने के लिए कृपया आज ही सुबह 8 से शाम 7 बजे के बीच हमसे संपर्क करें।

### A3 | Tier 1: Priority Call | Call (English) — Handwritten Template
- **Drivers:** Past 30-59 days late history + Past 60-89 days late history
- **Code Check:** `PASS` (Passed automated tone, length, and no-amount checks)
- **Human Review:** `APPROVED_BASELINE`
> Good day. I am calling from the customer support team regarding your credit account. We see some past overdue payments and want to check if a flexible payment plan would help make your upcoming payments easier to manage.

### A3 | Tier 1: Priority Call | Call (English) — Gemini Variant (gemini-3.5-flash-lite)
- **Drivers:** Past 30-59 days late history + Past 60-89 days late history
- **Code Check:** `PASS` (Passed automated tone, length, and no-amount checks)
- **Human Review:** `PENDING_EYE_REVIEW`
> Hello, this is a friendly call regarding your recent account activity. We understand life can present unexpected challenges, and we want to help you get back on track with flexible repayment options. Please reach out to us at your earliest convenience between 8 AM and 7 PM so we can support you through this process. We look forward to speaking with you.

### A4 | Tier 1: Priority Call | Call (Hindi) — Handwritten Template
- **Drivers:** Past 30-59 days late history + Past 60-89 days late history
- **Code Check:** `PASS` (Passed automated tone, length, and no-amount checks)
- **Human Review:** `APPROVED_BASELINE`
> नमस्ते। मैं आपके क्रेडिट खाते के संबंध में कस्टमर सपोर्ट टीम से बात कर रहा हूँ। हमने कुछ पिछले बकाया भुगतान देखे हैं और जानना चाहते हैं कि क्या एक लचीली भुगतान योजना आपके लिए मददगार होगी।

### A4 | Tier 1: Priority Call | Call (Hindi) — Gemini Variant (gemini-3.5-flash-lite)
- **Drivers:** Past 30-59 days late history + Past 60-89 days late history
- **Code Check:** `PASS` (Passed automated tone, length, and no-amount checks)
- **Human Review:** `PENDING_EYE_REVIEW`
> नमस्ते, मैं [Company] से बात कर रहा हूँ। हमने देखा कि आपके कुछ पिछले भुगतानों में थोड़ी देरी हुई है, और हम आपकी स्थिति को समझते हैं। हम इस स्थिति से उबरने में आपकी मदद करना चाहते हैं और आपके लिए कुछ आसान और लचीले भुगतान विकल्प उपलब्ध हैं। कृपया सुबह 8 से शाम 7 बजे के बीच कभी भी हमसे संपर्क करें ताकि हम मिलकर इसका कोई समाधान निकाल सकें। धन्यवाद।

### A5 | Tier 2: Proactive Outreach | SMS (English) — Handwritten Template
- **Drivers:** High credit utilization + Past 30-59 days late history
- **Code Check:** `PASS` (Passed automated tone, length, and no-amount checks)
- **Human Review:** `APPROVED_BASELINE`
> Reminder: Your credit utilization is currently high. If you would like to explore a flexible repayment schedule or due-date adjustment, reply HELP or reach us between 8 AM and 7 PM.

### A5 | Tier 2: Proactive Outreach | SMS (English) — Gemini Variant (gemini-3.5-flash-lite)
- **Drivers:** High credit utilization + Past 30-59 days late history
- **Code Check:** `PASS` (Passed automated tone, length, and no-amount checks)
- **Human Review:** `PENDING_EYE_REVIEW`
> We noticed your recent account update and want to help you get back on track. We offer flexible repayment options to support you. Please reach out between 8 AM and 7 PM so we can work together on a solution.

### A6 | Tier 2: Proactive Outreach | SMS (Hindi) — Handwritten Template
- **Drivers:** High credit utilization + Past 30-59 days late history
- **Code Check:** `PASS` (Passed automated tone, length, and no-amount checks)
- **Human Review:** `APPROVED_BASELINE`
> अनुस्मारक: आपके क्रेडिट कार्ड/खाते का उपयोग वर्तमान में अधिक है। यदि आप आसान किस्त या भुगतान तिथि में बदलाव के बारे में जानना चाहते हैं, तो सुबह 8 से शाम 7 बजे के बीच संपर्क करें।

### A6 | Tier 2: Proactive Outreach | SMS (Hindi) — Gemini Variant (gemini-3.5-flash-lite)
- **Drivers:** High credit utilization + Past 30-59 days late history
- **Code Check:** `PASS` (Passed automated tone, length, and no-amount checks)
- **Human Review:** `PENDING_EYE_REVIEW`
> नमस्ते, हमें ध्यान आया कि आपका हालिया भुगतान लंबित है। हम आपकी स्थिति समझते हैं और आपकी सुविधा के अनुसार रीपेमेंट में मदद करना चाहते हैं। कृपया आज ही सुबह 8 से शाम 7 बजे के बीच हमसे संपर्क करें।
