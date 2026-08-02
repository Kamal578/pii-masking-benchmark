# Interim Pilot Error Examples

## Example 0 - Presidio

- Score: TP=1 FP=12 FN=5 F1=0.105
- Gold: [{'start': 10, 'end': 26, 'label': 'PHONE', 'text': '006 471-566-7674'}, {'start': 124, 'end': 135, 'label': 'NAME', 'text': 'Travelletti'}, {'start': 136, 'end': 143, 'label': 'NAME', 'text': 'Nizzola'}, {'start': 174, 'end': 183, 'label': 'ID', 'text': 'FU43158JT'}, {'start': 195, 'end': 204, 'label': 'ID', 'text': '031882163'}, {'start': 223, 'end': 238, 'label': 'PHONE', 'text': '+0-133.655.5057'}]
- Predicted: [{'start': 5, 'end': 8, 'label': 'NAME', 'text': 'Tel'}, {'start': 14, 'end': 26, 'label': 'PHONE', 'text': '471-566-7674'}, {'start': 28, 'end': 30, 'label': 'ORGANIZATION', 'text': 'IP'}, {'start': 32, 'end': 36, 'label': 'ID', 'text': 'a306'}, {'start': 32, 'end': 70, 'label': 'ID', 'text': 'a306:6a2f:c03c:b18e:b423:200:79d5:b88c'}, {'start': 52, 'end': 56, 'label': 'ID', 'text': 'b423'}, {'start': 124, 'end': 153, 'label': 'NAME', 'text': 'Travelletti Nizzola Beereuter'}, {'start': 185, 'end': 193, 'label': 'NAME', 'text': 'Passport'}, {'start': 195, 'end': 204, 'label': 'DATE', 'text': '031882163'}, {'start': 195, 'end': 204, 'label': 'ID', 'text': '031882163'}, {'start': 195, 'end': 204, 'label': 'PHONE', 'text': '031882163'}, {'start': 240, 'end': 242, 'label': 'ORGANIZATION', 'text': 'IP'}, {'start': 244, 'end': 256, 'label': 'ID', 'text': '74.33.108.67'}]

```text
act: Tel: 006 471-566-7674, IP: a306:6a2f:c03c:b18e:b423:200:79d5:b88c</p>
<p>and</p>
<p>Student:<br>
Sex: M<br>
Last Name: Travelletti Nizzola Beereuter<br>
Identification: FU43158JT, Passport: 031882163<br>
Contact: Tel: +0-133.655.5057, IP: 74.33.108.67</p>
<p>The parties agree as follows:</p>
<ol>
<li>Music Therapy Sessions:</li>
<ul>
<li>Music the
```

## Example 1 - Presidio

- Score: TP=5 FP=6 FN=5 F1=0.476
- Gold: [{'start': 4, 'end': 12, 'label': 'ID', 'text': 'loesch10'}, {'start': 34, 'end': 42, 'label': 'NAME', 'text': 'Oeschger'}, {'start': 75, 'end': 93, 'label': 'EMAIL', 'text': 'loesch10@gmail.com'}, {'start': 118, 'end': 128, 'label': 'ID', 'text': '9385086470'}, {'start': 156, 'end': 174, 'label': 'ID', 'text': 'LEISA 611108 9 158'}, {'start': 194, 'end': 203, 'label': 'ID', 'text': '435970709'}, {'start': 220, 'end': 235, 'label': 'PHONE', 'text': '+63.83 181 0147'}, {'start': 315, 'end': 331, 'label': 'ID', 'text': 'jaber.uebersax10'}, {'start': 353, 'end': 361, 'label': 'NAME', 'text': 'Uebersax'}, {'start': 397, 'end': 418, 'label': 'EMAIL', 'text': 'bmbdcfbk233@yahoo.com'}]
- Predicted: [{'start': 28, 'end': 42, 'label': 'NAME', 'text': 'Leisa Oeschger'}, {'start': 75, 'end': 93, 'label': 'EMAIL', 'text': 'loesch10@gmail.com'}, {'start': 118, 'end': 128, 'label': 'ID', 'text': '9385086470'}, {'start': 118, 'end': 128, 'label': 'PHONE', 'text': '9385086470'}, {'start': 145, 'end': 155, 'label': 'ORGANIZATION', 'text': 'License:**'}, {'start': 162, 'end': 168, 'label': 'ID', 'text': '611108'}, {'start': 162, 'end': 174, 'label': 'PHONE', 'text': '611108 9 158'}, {'start': 194, 'end': 203, 'label': 'ID', 'text': '435970709'}, {'start': 220, 'end': 235, 'label': 'PHONE', 'text': '+63.83 181 0147'}, {'start': 257, 'end': 296, 'label': 'ID', 'text': '662b:3bdd:4113:cb69:578c:2a1d:94f2:e0bf'}, {'start': 397, 'end': 418, 'label': 'EMAIL', 'text': 'bmbdcfbk233@yahoo.com'}]

```text
:** loesch10
   - **Name:** Leisa Oeschger
   - **Sex:** O
   - **Email:** loesch10@gmail.com
   - **Social Number:** 9385086470
   - **Driver's License:** LEISA 611108 9 158
   - **Passport:** 435970709
   - **Phone:** +63.83 181 0147
   - **IP Address:** 662b:3bdd:4113:cb69:578c:2a1d:94f2:e0bf

3. **Username:** jaber.uebersax10
   - **Name:** Jaber Uebersax
   - **Sex:** Male
   - **Email:** bmbdcfbk233@yahoo.com
 
```

## Example 2 - Presidio

- Score: TP=0 FP=8 FN=2 F1=0.000
- Gold: [{'start': 150, 'end': 159, 'label': 'ID', 'text': 'RN74471HD'}, {'start': 305, 'end': 314, 'label': 'ID', 'text': 'LW20748GI'}]
- Predicted: [{'start': 167, 'end': 180, 'label': 'ID', 'text': '148.16.70.161'}, {'start': 167, 'end': 180, 'label': 'PHONE', 'text': '148.16.70.161'}, {'start': 211, 'end': 219, 'label': 'LOCATION', 'text': 'midfield'}, {'start': 319, 'end': 321, 'label': 'ORGANIZATION', 'text': 'IP'}, {'start': 322, 'end': 360, 'label': 'ID', 'text': '7d80:4ef4:c165:27dd:e45:2247:e485:65b3'}, {'start': 332, 'end': 336, 'label': 'ID', 'text': 'c165'}, {'start': 342, 'end': 345, 'label': 'ID', 'text': 'e45'}, {'start': 351, 'end': 355, 'label': 'ID', 'text': 'e485'}]

```text
hlighted exceptional speed and agility on the field, with a focus on offensive tactics and goal-scoring abilities.

3. The analysis of player with ID RN74471HD and IP 148.16.70.161 revealed a strong presence in midfield play, showcasing excellent passing accuracy and game vision.

4. Participant with ID LW20748GI and IP 7d80:4ef4:c165:27dd:e45:2247:e485:65b3 displayed exceptional teamwork and leadership skills, contributing significantly to the team's overall performan
```

## Example 3 - Presidio

- Score: TP=0 FP=1 FN=3 F1=0.000
- Gold: [{'start': 189, 'end': 200, 'label': 'DATE', 'text': 'February/20'}, {'start': 204, 'end': 209, 'label': 'DATE', 'text': '04:24'}, {'start': 213, 'end': 216, 'label': 'LOCATION', 'text': 'ENG'}]
- Predicted: [{'start': 213, 'end': 216, 'label': 'ORGANIZATION', 'text': 'ENG'}]

```text
rings to foster a sense of community amongst graduates.

Implementation Plan:

1. **Launch Event**: The new Alumni Benefits Package will be officially launched during Homecoming Weekend on February/20 at 04:24 in ENG.
2. **Communications**: An email campaign and social media announcements will be used to inform alumni about the new benefits package.
3. **Feedback Mechanism**: A feedback survey will be sent to alumni to gather input and suggestions for f
```

## Example 4 - Presidio

- Score: TP=2 FP=1 FN=0 F1=0.800
- Gold: [{'start': 358, 'end': 369, 'label': 'ID', 'text': '495-91-8899'}, {'start': 416, 'end': 421, 'label': 'DATE', 'text': '11 AM'}]
- Predicted: [{'start': 344, 'end': 369, 'label': 'ORGANIZATION', 'text': 'Social Number 495-91-8899'}, {'start': 358, 'end': 369, 'label': 'ID', 'text': '495-91-8899'}, {'start': 416, 'end': 421, 'label': 'DATE', 'text': '11 AM'}]

```text
Subject: Automated Response: Student Mobility Application 

Dear Applicants,

We are pleased to inform you that we have received your requests for student mobility and wish to provide you with some important details regarding the process.

Please find below the status of your applications based on the provided information:

1) Applicant with Social Number 495-91-8899: 
   - Application Status: Pending
   - Time: 11 AM
   - Location: [52.96466,
```
