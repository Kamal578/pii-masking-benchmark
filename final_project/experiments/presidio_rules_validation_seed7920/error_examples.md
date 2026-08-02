# Interim Pilot Error Examples

## Example 0 - Presidio

- Score: TP=2 FP=2 FN=2 F1=0.500
- Gold: [{'start': 136, 'end': 146, 'label': 'DATE', 'text': '02/10/2027'}, {'start': 150, 'end': 155, 'label': 'DATE', 'text': '12 AM'}, {'start': 269, 'end': 286, 'label': 'ID', 'text': 'seideaslanyan1940'}, {'start': 366, 'end': 375, 'label': 'ID', 'text': 'XB34899VP'}]
- Predicted: [{'start': 48, 'end': 86, 'label': 'ORGANIZATION', 'text': 'the Pediatric Endocrinology Department'}, {'start': 136, 'end': 146, 'label': 'DATE', 'text': '02/10/2027'}, {'start': 150, 'end': 155, 'label': 'DATE', 'text': '12 AM'}, {'start': 335, 'end': 345, 'label': 'DATE', 'text': '22/02/1940'}]

```text
Dear Sir/Madam,

I am reaching out on behalf of the Pediatric Endocrinology Department regarding the upcoming appointment scheduled for 02/10/2027 at 12 AM.

Below please find the details of the patients and their respective information:

1. Patient under the username seideaslanyan1940 with the following details:
   - Date of Birth: 22/02/1940
   - Identity Card: XB34899VP
   - D
```

## Example 1 - Presidio

- Score: TP=2 FP=10 FN=10 F1=0.167
- Gold: [{'start': 14, 'end': 23, 'label': 'ADDRESS', 'text': 'Awre Road'}, {'start': 25, 'end': 31, 'label': 'LOCATION', 'text': 'Lydney'}, {'start': 33, 'end': 36, 'label': 'LOCATION', 'text': 'ENG'}, {'start': 38, 'end': 42, 'label': 'ADDRESS', 'text': 'GL15'}, {'start': 137, 'end': 157, 'label': 'ID', 'text': 'avnije.sampietro1973'}, {'start': 170, 'end': 202, 'label': 'EMAIL', 'text': 'avnije.sampietro1973@outlook.com'}, {'start': 232, 'end': 244, 'label': 'ID', 'text': '932-723-8206'}, {'start': 268, 'end': 286, 'label': 'ID', 'text': 'AVNIJ 752213 9 410'}, {'start': 309, 'end': 318, 'label': 'ID', 'text': '765940413'}, {'start': 335, 'end': 350, 'label': 'PHONE', 'text': '+47 09-473-7223'}, {'start': 365, 'end': 367, 'label': 'LOCATION', 'text': 'GB'}, {'start': 383, 'end': 386, 'label': 'ADDRESS', 'text': '652'}]
- Predicted: [{'start': 14, 'end': 23, 'label': 'NAME', 'text': 'Awre Road'}, {'start': 25, 'end': 31, 'label': 'NAME', 'text': 'Lydney'}, {'start': 33, 'end': 36, 'label': 'ORGANIZATION', 'text': 'ENG'}, {'start': 74, 'end': 90, 'label': 'NAME', 'text': 'Avnije Sampietro'}, {'start': 111, 'end': 121, 'label': 'DATE', 'text': '21/02/1973'}, {'start': 170, 'end': 202, 'label': 'EMAIL', 'text': 'avnije.sampietro1973@outlook.com'}, {'start': 232, 'end': 244, 'label': 'PHONE', 'text': '932-723-8206'}, {'start': 274, 'end': 280, 'label': 'ID', 'text': '752213'}, {'start': 274, 'end': 286, 'label': 'PHONE', 'text': '752213 9 410'}, {'start': 309, 'end': 318, 'label': 'DATE', 'text': '765940413'}, {'start': 309, 'end': 318, 'label': 'ID', 'text': '765940413'}, {'start': 339, 'end': 350, 'label': 'PHONE', 'text': '09-473-7223'}]

```text
5
- Location: Awre Road, Lydney, ENG, GL15

**Individuals Involved:**

1. Avnije Sampietro
   - Date of Birth: 21/02/1973
   - Username: avnije.sampietro1973
   - Email: avnije.sampietro1973@outlook.com
   - Social Security Number: 932-723-8206
   - Driver's License: AVNIJ 752213 9 410
   - Passport Number: 765940413
   - Telephone: +47 09-473-7223
   - Country: GB
   - Building: 652
   - Second Addre
```

## Example 2 - Presidio

- Score: TP=0 FP=0 FN=4 F1=0.000
- Gold: [{'start': 12, 'end': 18, 'label': 'DATE', 'text': '8:03am'}, {'start': 122, 'end': 125, 'label': 'ID', 'text': 'OBD'}, {'start': 228, 'end': 237, 'label': 'ID', 'text': 'OG39170WX'}, {'start': 340, 'end': 349, 'label': 'ID', 'text': 'FR21824HP'}]
- Predicted: []

```text
			"Time": "8:03am"
			},
			"Certification_Status": "Approved"
		},
		"Candidate_C": {
			"Researcher": {
				"IDCard": "OBD"
			},
			"Certification_Status": "Pending"
		},
		"Candidate_D": {
			"Researcher": {
				"IDCard": "OG39170WX"
			},
			"Certification_Status": "Pending"
		},
		"Candidate_E": {
			"Researcher": {
				"IDCard": "FR21824HP"
			},
			"Certification_Status": "Pending"
		},
		"Candidate_F": {
			"Researcher"
```

## Example 3 - Presidio

- Score: TP=0 FP=6 FN=10 F1=0.000
- Gold: [{'start': 25, 'end': 34, 'label': 'ID', 'text': 'HY08538ZW'}, {'start': 55, 'end': 73, 'label': 'ID', 'text': 'RUDRA 511281 9 092'}, {'start': 85, 'end': 87, 'label': 'LOCATION', 'text': 'GB'}, {'start': 107, 'end': 110, 'label': 'ADDRESS', 'text': '850'}, {'start': 121, 'end': 134, 'label': 'ADDRESS', 'text': 'Victoria Road'}, {'start': 143, 'end': 159, 'label': 'LOCATION', 'text': 'Cambridge Arbury'}, {'start': 169, 'end': 172, 'label': 'LOCATION', 'text': 'ENG'}, {'start': 185, 'end': 210, 'label': 'ADDRESS', 'text': 'CB4 3LF, CB4 3NL, CB4 3NT'}, {'start': 253, 'end': 257, 'label': 'ID', 'text': '9X.f'}, {'start': 274, 'end': 281, 'label': 'DATE', 'text': '9:21 PM'}]
- Predicted: [{'start': 36, 'end': 52, 'label': 'ORGANIZATION', 'text': "Driver's License"}, {'start': 61, 'end': 67, 'label': 'ID', 'text': '511281'}, {'start': 194, 'end': 197, 'label': 'ORGANIZATION', 'text': 'CB4'}, {'start': 203, 'end': 206, 'label': 'ORGANIZATION', 'text': 'CB4'}, {'start': 253, 'end': 257, 'label': 'DATE', 'text': '9X.f'}, {'start': 274, 'end': 284, 'label': 'DATE', 'text': '9:21 PM"\n\n'}]

```text
t Details:

Student ID: "HY08538ZW"
Driver's License: "RUDRA 511281 9 092"
Country: "GB"
Building Number: "850"
Street: "Victoria Road"
City: "Cambridge Arbury"
State: "ENG"
Postcode: "CB4 3LF, CB4 3NL, CB4 3NT"
Secondary Address: "Flat 359"
Passcode: "9X.f"
Arrival Time: "9:21 PM"

Orientation Session Schedule:

Day 1:
- 9:00 AM - Registration 
```

## Example 4 - Presidio

- Score: TP=1 FP=3 FN=5 F1=0.200
- Gold: [{'start': 28, 'end': 31, 'label': 'ADDRESS', 'text': '486'}, {'start': 66, 'end': 79, 'label': 'ADDRESS', 'text': 'Sefton Avenue'}, {'start': 112, 'end': 116, 'label': 'LOCATION', 'text': 'York'}, {'start': 150, 'end': 153, 'label': 'LOCATION', 'text': 'ENG'}, {'start': 190, 'end': 194, 'label': 'ADDRESS', 'text': 'YO31'}, {'start': 382, 'end': 386, 'label': 'DATE', 'text': '3 PM'}]
- Predicted: [{'start': 242, 'end': 281, 'label': 'ID', 'text': '9dc3:b676:8c19:f52c:d94a:af64:4e00:b560'}, {'start': 247, 'end': 251, 'label': 'ID', 'text': 'b676'}, {'start': 277, 'end': 281, 'label': 'ID', 'text': 'b560'}, {'start': 382, 'end': 386, 'label': 'DATE', 'text': '3 PM'}]

```text
               "Building": "486",
                     "Street": "Sefton Avenue",
                     "City": "York",
                     "State": "ENG",
                     "Postcode": "YO31"
                  },
                  "IP": "9dc3:b676:8c19:f52c:d94a:af64:4e00:b560"
               }
            }
         }
      ]
   },
   "Background": {
      "ScheduledTime": "3 PM"
   }
}
```
