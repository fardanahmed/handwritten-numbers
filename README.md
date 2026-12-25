# Can free software read handwritten numbers?

On a paper form the numbers matter most: a phone number, a date, an amount. This repository takes 60 real forms filled in by hand by 60 people in the USA, cuts out the 28 number boxes of each, and lets three free programs read them on an ordinary computer without a graphics card. That makes 1,680 numbers: 1,500 with two to six digits, and 180 times the row 0123456789. A number counts as right only when every digit is.

| Reader | Right, of 1,680 | |
|---|---|---|
| PP-OCRv6 small, digits only | 1,580 | 94 % |
| PP-OCRv6 small, all signs allowed | 1,568 | 93 % |
| TrOCR small, made for handwriting, digits only | 1,344 | 80 % |
| TrOCR small, all signs allowed | 1,130 | 67 % |
| Tesseract, digits only | 307 | 18 % |
| Tesseract, all signs allowed | 252 | 15 % |

Where a reader wrote other signs, spaces above all, they are taken out before counting. A first version of this page did that for Tesseract only and gave TrOCR no digits-only run. It had TrOCR at 32 %, which was unfair to it.

**Tesseract is not made for handwriting, and it shows.** It ran as tesseract.js 7 with its English model. I gave it a second chance on 560 of the numbers with nine other settings of size and page mode. The best one got 24 % right. That try is not in the scripts here.

**Telling the reader "digits only" is free and helps.** The model gives every sign a score at each step. `answer()` in `read.py` drops all columns but the ten digits before it takes the best one. So `C529` becomes 6529. Taking the C out afterwards would leave 529. That repaired 12 numbers.

## Who has to look at what

94 % right means 100 wrong numbers, and nobody knows which. The reader also says how sure it is, so a person can check the doubtful ones:

| A person looks at | How many | Wrong ones that slip through |
|---|---|---|
| nothing | 0 | 100 |
| what is empty | 10 | 90 |
| less than 95 % sure | 102 | 47 |
| less than 98 % sure | 161 | 29 |
| less than 98 % sure, or the wrong number of digits | 167 | 23 |
| less than 99 % sure, or the wrong number of digits | 210 | 17 |

So a person looks at one number in ten and 23 of 1,680 are still wrong. Being sure is no proof: nine of the 100 mistakes came with more than 99.9 %. The limits were chosen on the same 1,680 numbers, so on other forms they may do worse. For an amount or a patient's number I would add a second check, a sum or a list to compare with.

**The mistakes come from few people.** 26 of the 60 forms were read without one. 23 of the 100 mistakes are on a single form, written with a pen that was running dry. I looked at all 100: in 6 the writer made the slip, in 5 the box is empty. The others are misread.

## Run it

```
python -m venv venv && . venv/bin/activate
pip install -r requirements.txt
npm ci
python get.py                            # fetches 60 forms from NIST, about 14 MB
python cut.py                            # cuts out the boxes
python read.py PP-OCRv6_rec_small tight
node tesseract.mjs
python trocr.py
python score.py                          # writes results.json
python test_read.py
```

## The readings, ready to load

`readings.json` has what each of the six runs read in each of the 1,680 boxes, whether it was right, and how sure it said it was. [`croissant.json`](croissant.json) describes it in [Croissant](https://docs.mlcommons.org/croissant/), a format that machine learning tools load data from:

```python
import mlcroissant  # 1.1.1
data = mlcroissant.Dataset('https://raw.githubusercontent.com/fardanahmed/handwritten-numbers/main/croissant.json')
for row in data.records('readings'):
    ...  # {'readings/box': b'f0068_00-03', 'readings/reader': b'PP-OCRv6_rec_small-tight-digits', 'readings/read': b'0123456789', 'readings/right': True, ...}
```

The same file passes the [Bioschemas Dataset profile](https://bioschemas.org/profiles/Dataset/1.0-RELEASE), which the life sciences use to make data findable. `test_describe.py` checks it against both on every change, and counts the scores above again from what was loaded. Three things in mlcroissant 1.1.1 got in the way:

- **Zeros at the front get lost in a CSV.** It reads `0123` as `123`, although the field says Text. That changed 1,832 of the 10,080 readings without a word. A JSON file keeps them, JSON Lines doesn't. ([Known for CSV](https://github.com/mlcommons/croissant/issues/1068).)
- **A keyword can't be a defined term.** Bioschemas would rather have one and Croissant 1.1 allows it, but mlcroissant refuses the file. The web address of the term passes both, so that is what stands there.
- **The address of a profile can't be a link.** `conformsTo` has to be plain text, or the file is refused. Tools that read the description as RDF see the address, but not a link. ([Reported](https://github.com/mlcommons/croissant/issues/1047) by somebody else.)

`python describe.py` writes both files again after the steps above.

## Limits

- The forms are clean scans in black and white, one number to a box. Photos, stamps and crossed-out digits are harder.
- All 60 writers are from the USA. A 1 or a 7 looks different elsewhere.
- Numbers only. Handwritten names and words are a different test.
- TrOCR learned on lines of text, not on single numbers.
- The Tesseract command line and other models for it were not tried.
- Paid services were not tested.

## Where the forms come from

Patricia A. Flanagan (2016), NIST Handprinted Forms and Characters, NIST Special Database 19, National Institute of Standards and Technology, [doi.org/10.18434/T4H01C](https://doi.org/10.18434/T4H01C). The forms belong to that database, so neither the pictures nor its files with the answers are in here. Where `readings.json` says a reading is right, that reading is the answer. `results.json` has the counts and the names of the fields that were read wrong. One of the 60 file names points to the wrong list of answers; `score.py` finds that by itself.

AI tools helped me write the code and this text. The code and the readings are under the MIT License.
