# Interim Pilot Error Examples

## Example 0 - Presidio

- Score: TP=0 FP=1 FN=2 F1=0.000
- Gold: [{'start': 63, 'end': 78, 'label': 'ID', 'text': '49thanat.misdea'}, {'start': 356, 'end': 365, 'label': 'ID', 'text': 'antinisca'}]
- Predicted: [{'start': 0, 'end': 2, 'label': 'NAME', 'text': 'ed'}]

```text
ed significantly to the educational value of the discussions.

49thanat.misdea, your collaborative spirit and enthusiasm for sharing knowledge were inspiring. Your contributions encouraged active participation and fostered a sense of community within the group, creating a dynamic learning environment that enhanced the overall educational experience.

To antinisca, we commend your interactive approach to science education. Your incorporation of interactive elements a
```

## Example 1 - Presidio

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

## Example 2 - Presidio

- Score: TP=2 FP=5 FN=7 F1=0.250
- Gold: [{'start': 76, 'end': 86, 'label': 'ID', 'text': 'scagliotti'}, {'start': 117, 'end': 133, 'label': 'ID', 'text': '756.4461.5705.24'}, {'start': 164, 'end': 174, 'label': 'ID', 'text': '5339886227'}, {'start': 203, 'end': 210, 'label': 'LOCATION', 'text': 'Schweiz'}, {'start': 226, 'end': 229, 'label': 'ADDRESS', 'text': '453'}, {'start': 231, 'end': 249, 'label': 'ADDRESS', 'text': 'Obermettmenstetten'}, {'start': 251, 'end': 262, 'label': 'LOCATION', 'text': 'Oberembrach'}, {'start': 264, 'end': 270, 'label': 'LOCATION', 'text': 'Zürich'}, {'start': 272, 'end': 276, 'label': 'ADDRESS', 'text': '8425'}]
- Predicted: [{'start': 164, 'end': 174, 'label': 'ID', 'text': '5339886227'}, {'start': 164, 'end': 174, 'label': 'PHONE', 'text': '5339886227'}, {'start': 231, 'end': 249, 'label': 'NAME', 'text': 'Obermettmenstetten'}, {'start': 251, 'end': 262, 'label': 'LOCATION', 'text': 'Oberembrach'}, {'start': 264, 'end': 270, 'label': 'NAME', 'text': 'Zürich'}, {'start': 272, 'end': 276, 'label': 'DATE', 'text': '8425'}, {'start': 328, 'end': 367, 'label': 'ID', 'text': 'fc81:569e:ae8b:fd8b:41d4:422e:5fc5:9e01'}]

```text
**Student Behavior Waiver Form**

**Student Information:**
- **Full Name:** scagliotti
- **Social Security Number:** 756.4461.5705.24
- **Driving License Number:** 5339886227
- **Country of Residence:** Schweiz
- **Address:** 453, Obermettmenstetten, Oberembrach, Zürich, 8425
- **Secondary Address:** Pod 393
- **IP Address:** fc81:569e:ae8b:fd8b:41d4:422e:5fc5:9e01

**Teacher Notes:**
- **Social Security
```

## Example 3 - Presidio

- Score: TP=3 FP=6 FN=3 F1=0.400
- Gold: [{'start': 111, 'end': 121, 'label': 'ID', 'text': 'nelma.omic'}, {'start': 137, 'end': 150, 'label': 'EMAIL', 'text': 'O13@yahoo.com'}, {'start': 205, 'end': 223, 'label': 'ID', 'text': 'NELMA.957130.9.657'}, {'start': 246, 'end': 255, 'label': 'ID', 'text': '636562198'}, {'start': 280, 'end': 295, 'label': 'PHONE', 'text': '+23-43.035 4048'}, {'start': 451, 'end': 461, 'label': 'DATE', 'text': '17/12/2035'}]
- Predicted: [{'start': 137, 'end': 140, 'label': 'ID', 'text': 'O13'}, {'start': 137, 'end': 150, 'label': 'EMAIL', 'text': 'O13@yahoo.com'}, {'start': 211, 'end': 217, 'label': 'ID', 'text': '957130'}, {'start': 211, 'end': 223, 'label': 'PHONE', 'text': '957130.9.657'}, {'start': 246, 'end': 255, 'label': 'DATE', 'text': '636562198'}, {'start': 246, 'end': 255, 'label': 'ID', 'text': '636562198'}, {'start': 287, 'end': 295, 'label': 'PHONE', 'text': '035 4048'}, {'start': 451, 'end': 461, 'label': 'DATE', 'text': '17/12/2035'}, {'start': 480, 'end': 488, 'label': 'DATE', 'text': '6 months'}]

```text
```yaml
educational_plan:
  title: "Academic Integrity Education Program"
  target_audience: 
    - username: "nelma.omic"
      email: "O13@yahoo.com"
      identity_documents:
        - driver_license: "NELMA.957130.9.657"
        - passport: "636562198"
      contact_number: "+23-43.035 4048"
      given_name: "Nelma"
  delivery_method: 
    - online: true
    - in_person: false
    - interactive_platforms: true
  schedule: 
    - start_date: "17/12/2035"
    - duration: "6 months"
 
```

## Example 4 - Presidio

- Score: TP=1 FP=1 FN=2 F1=0.400
- Gold: [{'start': 131, 'end': 141, 'label': 'DATE', 'text': '28/03/2022'}, {'start': 162, 'end': 164, 'label': 'DATE', 'text': '17'}, {'start': 178, 'end': 187, 'label': 'ID', 'text': 'GU06749JY'}]
- Predicted: [{'start': 131, 'end': 141, 'label': 'DATE', 'text': '28/03/2022'}, {'start': 194, 'end': 224, 'label': 'NAME', 'text': 'Prerna Sidrah\nAssessment Score'}]

```text
core: 6.2
Recommendation: Referral to alcohol treatment facility.

---

Assessment Form
Alcohol Screening Results
Evaluation Date: 28/03/2022
Time of Evaluation: 17

Individual: GU06749JY
Name: Prerna Sidrah
Assessment Score: 8.0
Recommendation: Additional counseling sessions recommended.

---

Assessment Form
Alcohol Screening Results
Evaluation Date: 28/03/
```
