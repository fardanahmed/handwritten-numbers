# Can free software read handwritten numbers?

**[Try it with your own handwriting](https://fardanahmed.github.io/handwritten-numbers/)**, in the browser, with the mouse or a finger.

![A page with the question: Write a number. Can a program read it? Somebody has written 9491. The program read 9591, is only 87 % sure, and says that a person should look.](page/og.png)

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

So a person looks at one number in ten and 23 of the 100 wrong ones still slip through. Being sure is no proof: nine of the 100 mistakes came with more than 99.9 %. The limits were chosen on the same 1,680 numbers, so on other forms they may do worse. For an amount or a patient's number I would add a second check, a sum or a list to compare with.

**The mistakes come from few people.** 26 of the 60 forms were read without one. 23 of the 100 mistakes are on a single form, written with a pen that was running dry. I looked at all 100: in 6 the writer made the slip, in 5 the box is empty. The others are misread.

## The page

[page/](page) runs the best of the three readers in the browser. Nothing you write leaves it. The first stroke loads about 10 MB: the model and [ONNX Runtime](https://onnxruntime.ai).

- **The model is cut down to what a number needs.** It knows 18,710 signs, the page needs ten digits and "nothing here". With only those and 16-bit weights it has 6 MB instead of 21 and gave the same answer for all 1,680 numbers. At 8 bits it would have 3 MB and gave 182 other answers, so I left that. [digits_model.py](digits_model.py) does it.
- **Your strokes are drawn again before they are read**, at the size and thickness the model reads best. I chose both with numbers of 30 people who wrote with a pen on a tablet.
- **On 14 other people it read 789 of 868 numbers right, 91 %.** Under 98 % sure were 119 of the 868. With a person looking at those, 14 wrong ones would be left. Those people wrote single digits, and `tablet.py` puts them side by side as numbers. [tablet-results.json](tablet-results.json) lists every mistake.

```
npm ci && npm run build
node serve.mjs                           # http://127.0.0.1:4400
npx playwright install
node check.mjs                           # uses the page like a visitor, in three browsers
python tablet.py && node tablet.mjs      # fetches the tablet numbers and counts
```

## Run the test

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

## Limits

- The forms are clean scans in black and white, one number to a box. Photos, stamps and crossed-out digits are harder.
- All 60 writers are from the USA. A 1 or a 7 looks different elsewhere.
- Numbers only. Handwritten names and words are a different test.
- TrOCR learned on lines of text, not on single numbers.
- The Tesseract command line and other models for it were not tried.
- Paid services were not tested.

## Where the forms come from

Patricia A. Flanagan (2016), NIST Handprinted Forms and Characters, NIST Special Database 19, National Institute of Standards and Technology, [doi.org/10.18434/T4H01C](https://doi.org/10.18434/T4H01C). The forms belong to that database, so they are not in here, except for the three boxes that the page shows. [NIST allows that](https://www.nist.gov/open/license). `results.json` has the counts and the names of the fields that were read wrong. One of the 60 file names points to the wrong list of answers; `score.py` finds that by itself.

The numbers from the tablet: E. Alpaydin and F. Alimoglu, Pen-Based Recognition of Handwritten Digits, [UCI Machine Learning Repository](https://archive.ics.uci.edu/dataset/81/pen+based+recognition+of+handwritten+digits), CC BY 4.0. `page/examples.json` has eight of them. The model comes from [PaddleOCR](https://github.com/PaddlePaddle/PaddleOCR), Apache License 2.0, the typeface is Archivo, SIL Open Font License.

AI tools helped me write the code and this text. My code is under the MIT License.
