# Interim Pilot Error Examples

## Example 0 - Presidio

- Score: TP=2 FP=5 FN=5 F1=0.286
- Gold: [{'start': 1, 'end': 7, 'label': 'NAME', 'text': 'Prosic'}, {'start': 48, 'end': 64, 'label': 'EMAIL', 'text': '30P@tutanota.com'}, {'start': 82, 'end': 94, 'label': 'ID', 'text': '281-448-5190'}, {'start': 115, 'end': 133, 'label': 'ID', 'text': 'BETIN.503305.9.704'}, {'start': 153, 'end': 162, 'label': 'ID', 'text': '793171133'}, {'start': 179, 'end': 192, 'label': 'PHONE', 'text': '+8366456.8988'}, {'start': 212, 'end': 214, 'label': 'DATE', 'text': '18'}]
- Predicted: [{'start': 48, 'end': 64, 'label': 'EMAIL', 'text': '30P@tutanota.com'}, {'start': 82, 'end': 94, 'label': 'PHONE', 'text': '281-448-5190'}, {'start': 121, 'end': 127, 'label': 'ID', 'text': '503305'}, {'start': 121, 'end': 133, 'label': 'PHONE', 'text': '503305.9.704'}, {'start': 153, 'end': 162, 'label': 'DATE', 'text': '793171133'}, {'start': 153, 'end': 162, 'label': 'ID', 'text': '793171133'}, {'start': 180, 'end': 187, 'label': 'ID', 'text': '8366456'}]

```text
 Prosic
- Sex: O
- Title: Selectperson
- Email: 30P@tutanota.com
- Social Number: 281-448-5190
- Driver's License: BETIN.503305.9.704
- Passport Number: 793171133
- Phone Number: +8366456.8988
- Evaluation Time: 18

Location: [53.4, -2.393]

Please find attached the comprehensive emotional assessment report for the child."
```

## Example 1 - Presidio

- Score: TP=0 FP=1 FN=2 F1=0.000
- Gold: [{'start': 213, 'end': 216, 'label': 'ADDRESS', 'text': '640'}, {'start': 490, 'end': 505, 'label': 'PHONE', 'text': '0004-06631.5069'}]
- Predicted: [{'start': 24, 'end': 30, 'label': 'LOCATION', 'text': 'London'}]

```text
In the bustling city of London, a temporary photo and video exchange service is being launched to facilitate communication and support among individuals accessing community health services. The service, housed in 640, aims to provide a safe and secure platform for users to share visual information concerning their health and well-being.

Here are the individuals who can benefit from this new initiative:

1. User with the identification details:
   - Gender: Female
   - Contact Number: 0004-06631.5069

2. U
```

## Example 2 - Presidio

- Score: TP=0 FP=0 FN=5 F1=0.000
- Gold: [{'start': 146, 'end': 151, 'label': 'DATE', 'text': '09:51'}, {'start': 209, 'end': 212, 'label': 'ADDRESS', 'text': '702'}, {'start': 242, 'end': 258, 'label': 'ADDRESS', 'text': 'Boltslaw Incline'}, {'start': 286, 'end': 304, 'label': 'LOCATION', 'text': 'Consett Blanchland'}, {'start': 333, 'end': 336, 'label': 'LOCATION', 'text': 'ENG'}]
- Predicted: []

```text
{
    "Contractual_Agreement": {
        "Agreement_Details": {
            "Instrument_Type": "King",
            "Rental_Period": "August/61 to 09:51",
            "Location": {
                "Building": "702",
                "Street": "Boltslaw Incline",
                "City": "Consett Blanchland",
                "State": "ENG",
                "Postcode":
```

## Example 3 - Presidio

- Score: TP=2 FP=12 FN=0 F1=0.250
- Gold: [{'start': 104, 'end': 113, 'label': 'ID', 'text': '471670219'}, {'start': 237, 'end': 246, 'label': 'ID', 'text': '919053807'}]
- Predicted: [{'start': 0, 'end': 5, 'label': 'DATE', 'text': '19858'}, {'start': 13, 'end': 15, 'label': 'ID', 'text': 'h2'}, {'start': 27, 'end': 29, 'label': 'ID', 'text': 'h2'}, {'start': 50, 'end': 63, 'label': 'ID', 'text': '52.66.110.206'}, {'start': 50, 'end': 63, 'label': 'PHONE', 'text': '52.66.110.206'}, {'start': 104, 'end': 113, 'label': 'ID', 'text': '471670219'}, {'start': 121, 'end': 123, 'label': 'ID', 'text': 'h2'}, {'start': 135, 'end': 137, 'label': 'ID', 'text': 'h2'}, {'start': 158, 'end': 196, 'label': 'ID', 'text': '44c5:579b:9c6b:e3d:fc45:2c91:d398:e04d'}, {'start': 187, 'end': 191, 'label': 'ID', 'text': 'd398'}, {'start': 237, 'end': 246, 'label': 'ID', 'text': '919053807'}, {'start': 254, 'end': 256, 'label': 'ID', 'text': 'h2'}, {'start': 268, 'end': 270, 'label': 'ID', 'text': 'h2'}, {'start': 291, 'end': 306, 'label': 'ID', 'text': '218.246.181.123'}]

```text
19858">
    <h2>Student A</h2>
    <p>IP Address: 52.66.110.206</p>
  </div>
  <div class="student" id="471670219">
    <h2>Student B</h2>
    <p>IP Address: 44c5:579b:9c6b:e3d:fc45:2c91:d398:e04d</p>
  </div>
  <div class="student" id="919053807">
    <h2>Student C</h2>
    <p>IP Address: 218.246.181.123</p>
  </div>
  <div class="student" 
```

## Example 4 - Presidio

- Score: TP=0 FP=3 FN=2 F1=0.000
- Gold: [{'start': 340, 'end': 349, 'label': 'ID', 'text': 'FO14798EC'}, {'start': 355, 'end': 364, 'label': 'ID', 'text': 'FO14798EC'}]
- Predicted: [{'start': 16, 'end': 40, 'label': 'NAME', 'text': 'Chat Transcript - Health'}, {'start': 73, 'end': 80, 'label': 'DATE', 'text': 'evening'}, {'start': 96, 'end': 101, 'label': 'DATE', 'text': 'today'}]

```text
Virtual Meeting Chat Transcript - Health Literacy Program
---
HOST: Good evening and welcome to today's online health literacy session! We're thrilled to have participants from across the country join us in this important discussion. Let's kick things off with a quick introduction. 
---
HOST: To start, let's hear from the individual with FO14798EC.
---
FO14798EC: Hello everyone, I'm pleased to 
```
