# How much is one day of activity data worth?

Studies that link movement and mortality ask people to wear a sensor for about a week. An insurer, a doctor or an app may have a day or two. This study measures how much of what the whole recording says about the risk of death is left in a few of its days, and what sitting says next to activity. It uses the U.S. health survey NHANES, which gave people a sensor for the hip in 2003 to 2006 and one for the wrist in 2011 to 2014. The people here were 50 to 84 years old, or up to 79 on the wrist, and their deaths are known up to the end of 2019.

![What is left of the whole recording in one to four of its days, as is and weighted](figures/days.png)

**One day keeps most of the signal, if it is weighted.** One day of total activity on the hip keeps 62% when it goes as is into a model made with whole recordings, and 73% when it is weighted. On the wrist, with other people and eight years later, it keeps 72% and 78%. With three days the weight hardly matters.

**What sitting says depends on what is held equal, and on how finely.** Among people with the same minutes of moderate to vigorous activity, the ones who sat more died more. Among people with the same total activity, they died less, because the same movement in fewer minutes is harder movement. For a prediction, sitting adds very little to total activity.

**Long sitting is the hardest to measure.** One day of the time in stretches of 30 minutes or more says almost nothing as is.

## The rule

Actuaries call it credibility. If the whole recording confirms a share Z of what a day says, the day should count for Z, and the usual for a person of that age and sex should count for the rest. That day then keeps Z of the signal. As is, it keeps 2 − 1/Z. **With Z under one half, a day used as is predicts worse than no day at all.**

| One day of | Z | As is, by the rule | As is, found | Weighted, found |
| --- | ---: | ---: | ---: | ---: |
| Total activity, hip | 0.71 | 60% | 62% [58, 65] | 73% [71, 74] |
| Total activity, wrist | 0.75 | 67% | 72% [64, 74] | 78% [76, 80] |
| Sitting | 0.66 | 49% | 50% [40, 53] | 67% [65, 68] |
| Sitting 30 minutes or more | 0.53 | 12% | 10% [−21, 18] | 54% [52, 57] |
| Chance of sitting down | 0.67 | 51% | 52% [46, 55] | 68% [66, 69] |

This is old arithmetic: reliability, regression dilution, Bühlmann's credibility. It holds when the odds of dying change in a straight line and a day says nothing beyond its part in the average. The second is true here by design, because every day of a person counts the same, so the deaths cannot test it. What these data add is Z. With two days it is 0.85 for activity and 0.81 for sitting, and with three, 0.91 and 0.88.

## What activity and sitting say

| Odds of dying in ten years, for one standard deviation more | Same age and sex | Same health too |
| --- | ---: | ---: |
| Total activity | 0.54 [0.49, 0.60] | 0.65 [0.59, 0.72] |
| Sitting | 1.64 [1.47, 1.85] | 1.42 [1.26, 1.61] |
| Sitting, with the same moderate to vigorous activity | 1.39 [1.21, 1.59] | 1.30 [1.13, 1.50] |
| Sitting, with the same total activity | 0.74 [0.58, 0.93] | 0.88 [0.67, 1.15] |

The last row is stronger with every death until the end of 2019: 0.65 [0.55, 0.76], and 0.76 [0.62, 0.92] with health.

How finely activity is held equal decides the sign. Ekelund and others (2020) cut it in thirds in nine studies, and found more risk with more sitting, with wide intervals. So does this sample in thirds: 1.26 [1.04, 1.54]. In fifths it is 1.06, in tenths 0.93, and along the whole range, the 0.74 of the table. A third is wide, and inside it the people who sit more still move less. Once health is known it goes the same way, from 1.30 to 0.88.

In an actuary's terms, the least active fifth for their age and sex had 1.71 times the deaths that age and sex would expect [1.59, 1.89], and 1.30 times once health is known [1.22, 1.39]. The most active fifth had 0.74 and 0.89. On the wrist, it was 2.02 and 1.33 for the least active, and 0.49 and 0.63 for the most.

For a prediction, sitting adds little. On people the model had not seen, activity takes 164 points off the deviance [106, 227], and sitting takes off 6 more [−4, 23]. The concordance goes from 0.762 to 0.799 with activity, and to 0.801 with both. With smoking, diagnoses and the other health questions already in, it goes from 0.829 to 0.837, and sitting adds nothing. Long sitting and the chance of sitting down add about as little.

## Does it hold?

| One day | Activity, as is | Weighted | Sitting, as is | Weighted |
| --- | ---: | ---: | ---: | ---: |
| As in the figure | 62% | 73% | 50% | 67% |
| Deaths in five years | 65% | 74% | 51% | 67% |
| Deaths until the end of 2019 | 59% | 71% | 49% | 66% |
| Without the deaths of the first two years | 60% | 72% | 49% | 66% |
| Days with 8 hours or more | 59% | 71% | 47% | 65% |
| Days with 12 hours or more | 64% | 74% | 54% | 69% |
| Only people with seven valid days | 59% | 71% | 45% | 66% |
| Ages 50 to 69 | 54% | 69% | 41% | 64% |
| Ages 70 to 84 | 67% | 75% | 55% | 70% |
| With the survey's weights | 60% | 71% | 46% | 65% |
| A risk that bends | 56% | 70% | 40% | 64% |
| With the health questions already in the model | 53% | 69% | 41% | 64% |
| Without correcting for the hours of use | 63% | 73% | 33% | 61% |
| Activity without the logarithm | 52% | 66% | | |
| Sitting under 22 counts a minute | | | 46% | 66% |

Three of them change the reading:

- **Health.** A model that already knows the person's health has less left to learn from a day, so the day counts less.
- **Hours of use.** Every day here is corrected for the hours that the sensor was on. Without that, a day of sitting as is keeps a third, and not half. Activity stays the same.
- **The logarithm.** Activity keeps more than sitting on the scale used here. In plain counts they are alike.

The wrist and the intervals are in [`results/`](results).

## What it can't say

- **A week is not a life.** The whole recording is the yardstick here, and it has noise too. Against what is still there three days later or more, Z is 0.60 for a day of activity and 0.54 for a day of sitting. By the rule, as is, they would keep 34% and 14%. Keadle and others repeated the week one and two years later with 209 older women, and found 0.82 for total activity and 0.75 for sitting.
- **Healthy people.** 1,172 had none of seven serious diagnoses, walked well and called their health good, and 121 of them died. Activity says less there, but not nothing: 0.77 times the odds of dying per standard deviation [0.62, 0.98], against 0.54 in everyone. Sitting says nothing on its own there, 1.00 [0.79, 1.25]. They are too few to measure what one day keeps, and people who pass an insurer's questions look more like them.
- **Who is not here.** Of the 4,104 people examined at those ages in 2003 to 2006, 73% have four valid days. The others died more: 34% in ten years, against 23%. People in wheelchairs were not given a sensor.
- **Days chosen on purpose.** If people send their most active day and the model takes it for any other, it keeps 57% weighted, and not 73%. A model that knows it is the best of the week keeps 98% [85, 110]: with that, one day says as much as all of them.
- **The ends.** Among the tenth of days with the least activity, 47% of the people died in ten years, and the weighted day expected 42%. Among the tenth with the most, 18% died, and it expected 14%. The risk bends at both ends, and a straight line falls short.
- **Sitting is a hip that barely moves**, under 100 counts per minute, and standing still counts too. Koster and others compared it with a posture sensor and found 22 to be the best line in older adults. With it, the odds of the table above go from 1.39 to 1.34, and from 0.74 to 0.88 [0.72, 1.08].
- **Predicting is not causing.** Sick people move less. Nothing here says what happens to a person who starts to move more.

## How it works

| File | What it does |
| --- | --- |
| `study/download.py` | Downloads 1 GB of public files from the CDC |
| `study/xpt.py` | Reads SAS transport files, whole or a few columns at a time |
| `study/people.py` | One row per person: age, sex, health, and the month of death |
| `study/days.py` | One row per person and day, from 147 million minutes of the hip sensor and the daily files of the wrist one |
| `study/methods.py` | What was expected of a day, the weights and the score |
| `study/measure.py` | What is left in a few days, what sitting says, and the same thing changing one detail at a time |
| `study/figure.py` | The figure |
| `tests/test_methods.py` | Tries the methods on made-up people, where the answer is known |

[A check](../../actions/workflows/check.yml) builds everything again from the files of the CDC and compares it with [`results/`](results).

**The people.** Four to seven valid days, 6.2 on average with the hip sensor and 6.6 with the wrist one. Hip: 2,980 people aged 50 to 84, and 699 deaths in ten years. Wrist: 3,611 aged 50 to 79, and 252 deaths in the 57 months that everyone was followed.

**A valid day.** On the hip, 10 hours of use, because it was taken off to sleep. On the wrist, which was worn day and night, a whole day with less than 72 minutes without it and less than 17 hours asleep. That limit is from Belcher and others: a sensor left on a table can look like someone asleep. With those days in, one day as is keeps 63%, and not 72%.

**The measures.** Every day is its distance from what was expected for the person's age and sex, the day of the week and the hours of use. Total activity is the logarithm of the day's counts, or of its MIMS units on the wrist. Moderate to vigorous activity is the square root of the minutes with 2,020 counts or more. The chance of sitting down is how often an active minute is followed by a still one.

**The score.** A logistic model learns from the whole recordings of nine tenths of the people and predicts the others, who come from other sampling areas. Zero is knowing only the age and the sex, and 100% is having the whole recording. Every run of days that a person has is tried, and each person counts once.

**The intervals.** Whole sampling areas are drawn again 1,000 times (300 in the table of doubts), and the models and the weights are learned again from each draw. What was expected of each day is learned once.

## Run it

```bash
pip install -r requirements.txt
python study/download.py
python study/people.py
python study/days.py
python study/measure.py      # four minutes with 16 cores
python study/figure.py
```

## Data

- National Center for Health Statistics. [National Health and Nutrition Examination Survey](https://wwwn.cdc.gov/nchs/nhanes/), 2003 to 2006 and 2011 to 2014. The sensors were an ActiGraph AM-7164 on the hip and an ActiGraph GT3X+ on the wrist.
- National Center for Health Statistics. [Linked mortality files](https://www.cdc.gov/nchs/data-linkage/mortality-public.htm), public-use version, with deaths up to December 31, 2019. To protect the people, the CDC replaced the date or the cause of death in some records with made-up values. Who died was not changed.

## Earlier work

- Troiano, R. P. and others (2008). [Physical activity in the United States measured by accelerometer](https://doi.org/10.1249/mss.0b013e31815a51b3). *Medicine & Science in Sports & Exercise* 40. The rule for the hours without the sensor and the line of moderate activity are theirs.
- Belcher, B. R. and others (2021). [U.S. population-referenced percentiles for wrist-worn accelerometer-derived activity](https://doi.org/10.1249/MSS.0000000000002726). *Medicine & Science in Sports & Exercise* 53. The rule for a valid day on the wrist is theirs.
- Koster, A. and others (2016). [Comparison of sedentary estimates between activPAL and hip- and wrist-worn ActiGraph](https://doi.org/10.1249/MSS.0000000000000924). *Medicine & Science in Sports & Exercise* 48. Where sitting starts, against a posture sensor.
- Ekelund, U. and others (2020). [Joint associations of accelerometer-measured physical activity and sedentary time with all-cause mortality](https://doi.org/10.1136/bjsports-2020-103270). *British Journal of Sports Medicine* 54. In 44,370 people, 30 to 40 minutes a day of moderate to vigorous activity weakened the link between sitting and death.
- Tabacu, L. and others (2020). [Quantifying the varying predictive value of physical activity measures obtained from wearable accelerometers on all-cause mortality over short to medium time horizons in NHANES 2003-2006](https://doi.org/10.3390/s21010004). *Sensors* 21. Total activity as the best predictor of the wearable measures, with these same sensors.
- Aadland, E. and Ylvisåker, E. (2015). [Reliability of objectively measured sedentary time and physical activity in adults](https://doi.org/10.1371/journal.pone.0133296). *PLOS ONE* 10. How much three weeks in a row of the same person look alike.
- Keadle, S. K. and others (2017). [Reproducibility of accelerometer-assessed physical activity and sedentary time](https://doi.org/10.1016/j.amepre.2016.11.010). *American Journal of Preventive Medicine* 52. The same, one and two years later. They explain that a noisy week makes the risk look smaller than it is.
