# Review of the prototype

## Issues

### 1. Should fix: The slider of a wrong field jumps to the middle and shows a value nobody entered
- About: REQ-1, REQ-5, REQ-6, REQ-7, REQ-8
- Screen: home-wrong, home-empty, home-decimals, home-nofile, car-wrong, personal-wrong, afford-wrong
- Problem: The sliders of wrong fields stand in the middle: an empty loan amount shows a slider near ₹1,00,00,000, an instalment of 500 one near ₹2,50,000, and 8 years on a car loan one at 4 years. The page redraws after a refused download, so a slider also jumps there when "Download PDF" is pressed.
- Fix: Keep each slider at its last valid value while its field is wrong, also after the page redraws.

### 2. Should fix: The PDF contents are cut off on a phone
- About: REQ-9, REQ-13
- Screen: home-pdf
- Problem: On a phone, the column "Balance left" of the yearly table is cut off, its heading and amounts included. A client would think that the PDF itself loses figures.
- Fix: Make the table in the PDF panel fit the phone's width, for example with smaller text and less padding, so that all four columns show in full.

## Screens

| Screen | Scope | Why |
| --- | --- | --- |
| home | in | REQ-1 to REQ-4, REQ-12 |
| home-large | in | REQ-1, REQ-2, REQ-4 at the limits |
| home-wrong | in | REQ-5.a |
| home-empty | in | REQ-5.b |
| home-decimals | in | REQ-5.c |
| home-pdf | in | REQ-9, REQ-12.b |
| home-excel | in | REQ-10, REQ-12.b |
| home-nofile | in | REQ-9.b |
| car | in | REQ-6 |
| car-wrong | in | REQ-6.b |
| personal | in | REQ-7 |
| personal-wrong | in | REQ-7.b |
| afford | in | REQ-8 |
| afford-large | in | REQ-8, shows an amount above the home loan limit |
| afford-wrong | in | REQ-8.b |
