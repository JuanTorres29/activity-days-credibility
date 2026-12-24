# How much is one day of activity data worth?

Studies that link movement and mortality ask people to wear a sensor for about a week. An insurer, a doctor or an app may have a day or two. This study measures how much of what the whole recording says about the risk of death is left in a few of its days, and what sitting says next to activity. It uses the U.S. health survey NHANES, which gave people a sensor for the hip in 2003 to 2006 and one for the wrist in 2011 to 2014. The people here were 50 to 84 years old, or up to 79 on the wrist, and their deaths are known up to the end of 2019.

![What is left of the whole recording in one to four of its days, as is and weighted, on the hip and on the wrist](figures/days.png)

**One day keeps most of the signal, if it is weighted.** One day of total activity on the hip keeps 62% when it goes as is into a model made with whole recordings, and 73% when it is weighted. On the wrist, with other people and eight years later, it keeps 63% and 74%. With three days about nine tenths are left, and the weight hardly matters.

**What sitting says depends on what is held equal, and on how finely.** People who sit more die more, and part of that stays among people with the same moderate to vigorous activity. Among people with the same total activity it turns around, and they die less, because the same movement in fewer minutes is harder movement. For a prediction, sitting adds little to total activity.

**Long sitting is the hardest to measure.** One day of the time in stretches of 30 minutes or more says almost nothing as is. On the wrist those stretches are too rare to use.

## The rule

Actuaries call it credibility. If the whole recording confirms a share Z of what a day says, the day should count for Z, and the usual for a person of that age and sex should count for the rest. That day then keeps Z of the signal. As is, it keeps 2 − 1/Z. **With Z under one half, a day used as is predicts worse than no day at all.**

| One day of | Z | As is, by the rule | As is, found | Weighted, found |
| --- | ---: | ---: | ---: | ---: |
| Total activity, hip | 0.71 | 60% | 62% [58, 65] | 73% [71, 74] |
| Total activity, wrist | 0.72 | 60% | 63% [54, 67] | 74% [72, 76] |
| Sitting, hip | 0.66 | 49% | 50% [40, 53] | 67% [65, 68] |
| Sitting, wrist | 0.67 | 51% | 47% [11, 53] | 68% [63, 70] |
| Chance of sitting down, hip | 0.67 | 51% | 52% [46, 55] | 68% [66, 69] |
| Chance of sitting down, wrist | 0.68 | 54% | 61% [51, 66] | 73% [70, 76] |
| Sitting 30 minutes or more, hip | 0.53 | 12% | 10% [−21, 18] | 54% [52, 57] |

This is old arithmetic: reliability, regression dilution, Bühlmann's credibility. It holds when the odds of dying change in a straight line and a day says nothing beyond its part in the average. The second is true here by design, because every day of a person counts the same, so the deaths cannot test it.

Z is not new either. With this hip sensor, Kocherginsky and others (2017) found that two days predict the week with a slope of 0.89, and three with 0.92. Here, two days of activity get 0.85 on both sensors and three get 0.91, and sitting gets 0.81 and 0.88 on the hip. What this study adds is how much of the prediction of death is left.

## What sitting says

| Risk of dying up to 2019, with 30 more minutes of sitting a day | Hip, same age and sex | Same health too | Wrist, same age and sex | Same health too |
| --- | ---: | ---: | ---: | ---: |
| Nothing else held equal | 1.11 [1.09, 1.14] | 1.07 [1.06, 1.10] | 1.13 [1.09, 1.16] | 1.07 [1.04, 1.11] |
| Same moderate to vigorous activity | 1.07 [1.05, 1.09] | 1.05 [1.03, 1.07] | 0.90 [0.83, 0.98] | 0.92 [0.86, 1.00] |
| Same minutes over 40 MIMS | | | 1.05 [1.01, 1.10] | 1.03 [0.99, 1.08] |
| Same total activity, in thirds | 1.03 [1.00, 1.07] | 1.04 [1.01, 1.08] | 1.02 [0.95, 1.09] | 1.01 [0.95, 1.08] |
| Same total activity, in tenths | 0.95 [0.92, 0.99] | 0.98 [0.94, 1.03] | 0.86 [0.78, 0.95] | 0.90 [0.82, 0.98] |
| Same total activity, along its whole range | 0.92 [0.89, 0.96] | 0.95 [0.91, 1.00] | 0.81 [0.73, 0.88] | 0.87 [0.79, 0.96] |

**How finely.** Ekelund and others (2020) cut total activity in thirds in nine studies, this hip sample among them, and found more risk with more sitting, with wide intervals. So does this study in thirds, and even less clearly on the wrist. A third is wide, and inside it the people who sit more still move less. The finer the cut, the lower the risk that is left to sitting.

**What counts as moderate.** An average day has 14 minutes over the line of the hip, 2,020 counts, and 252 over the published line of the wrist, 19.6 MIMS. They share a name and not a meaning. With the line of the wrist, holding those minutes equal comes close to holding all movement equal, and sitting goes with fewer deaths. With a stricter line, 40 MIMS and 16 minutes a day, it goes with more, as on the hip.

**What sitting takes the place of.** Everything here is for the same waking hours. The wrist sensor was also worn in bed, so it can show the other case: corrected for all the hours of use, asleep or awake, sitting with the same total activity changes nothing, 1.01 [0.98, 1.04]. Part of that sitting comes out of sleep.

**Next to activity.** One standard deviation more of total activity goes with 0.66 times the risk on the hip [0.62, 0.70] and 0.62 on the wrist [0.57, 0.68]. Once health is known it is 0.75 on both. In an actuary's terms, the least active fifth for their age and sex had 1.71 times the deaths that age and sex would expect on the hip [1.59, 1.89] and 1.91 on the wrist [1.60, 2.23]. Once health is known, 1.30 and 1.31.

**For a prediction, sitting adds little.** On people the model had not seen, activity takes 164 points off the deviance on the hip [106, 227], and sitting takes off 6 more [−4, 23]. The concordance goes from 0.762 to 0.799 with activity, and to 0.801 with both. On the wrist it goes from 0.656 to 0.713, and to 0.723. With smoking, diagnoses and the other health questions already in, activity takes it from 0.829 to 0.837 on the hip, and sitting adds nothing.

## Does it hold?

| What one day keeps when it is weighted | Activity, hip | Activity, wrist | Sitting, hip | Sitting, wrist |
| --- | ---: | ---: | ---: | ---: |
| As in the figure | 73% | 74% | 67% | 68% |
| Deaths in five years | 74% | | 67% | |
| Deaths until the end of 2019 | 71% | | 66% | |
| Without the deaths of the first two years | 72% | 73% | 66% | 67% |
| Days with 8 hours or more | 71% | | 65% | |
| Days with 12 hours or more | 74% | | 69% | |
| Days with 16 hours or more | | 74% | | 68% |
| Only people with seven valid days | 71% | 73% | 66% | 67% |
| Ages 50 to 69 | 69% | 71% | 64% | 66% |
| Ages 70 or older | 75% | 78% | 70% | 72% |
| With the survey's weights | 71% | 72% | 65% | 66% |
| A risk that bends | 70% | 71% | 64% | 62% |
| With the health questions already in the model | 69% | | 64% | |
| Without correcting for the hours | 73% | 78% | 61% | 65% |
| Activity without the logarithm | 66% | 70% | | |
| Sitting under 22 counts a minute | | | 66% | |

Three of them change the reading:

- **Health.** A model that already knows the person's health has less left to learn from a day, so the day counts less: on the hip, 0.67 for activity and 0.63 for sitting. The 252 deaths of the wrist are too few to tell what is left there.
- **Hours.** Every day here is corrected for the hours that the person was awake with the sensor on. Without that, a day of sitting as is keeps 33% on the hip, and not 50%, and 29% on the wrist, and not 47%. A day of activity on the wrist goes the other way, from 63% to 72%, because how long a person is awake is a habit too, and it also says something about the risk.
- **The logarithm.** Activity keeps more than sitting on the scale used here. In plain counts they are almost alike.

The same table with the days as is, and all the intervals, are in [`results/`](results).

## What it can't say

- **A week is not a life.** The whole recording is the yardstick here, and it has noise too. Against what is still there three days later or more, Z is 0.60 for a day of activity on the hip and 0.54 for a day of sitting. By the rule, as is, they would keep 34% and 14%. Keadle and others repeated the week one and two years later with 209 older women, and found 0.82 for total activity and 0.75 for sitting.
- **Healthy people.** On the hip, 1,172 had none of seven serious diagnoses, walked well and called their health good, and 254 of them died up to 2019. Activity says less there, but not nothing: 0.85 times the risk per standard deviation [0.75, 0.95], against 0.66 in everyone. Sitting says nothing on its own, 0.99 [0.95, 1.02], and with the same moderate to vigorous activity it goes with fewer deaths, 0.94 [0.91, 0.98]. In the rest of the people it goes with more, 1.09 [1.07, 1.12]. The healthy ones are too few to measure what one day keeps, and people who pass an insurer's questions look more like them.
- **Who is not here.** Of the 4,104 people examined at those ages in 2003 to 2006, 73% have four valid days. The others died more: 34% in ten years, against 23%. People in wheelchairs were not given a sensor.
- **Days chosen on purpose.** If people send their most active day and the model takes it for any other, it keeps 57% weighted on the hip, and not 73%. A model that knows it is the best of the whole recording keeps 98% [85, 110]: with that, one day says as much as all of them.
- **The ends.** Among the tenth of days with the least activity, 47% of the people died in ten years, and the weighted day expected 42%. Among the tenth with the most, 18% died, and it expected 14%. The risk bends at both ends, and a straight line falls short.
- **Neither sensor sees posture.** Sitting is a hip that barely moves, under 100 counts per minute, or a hand that barely moves, under 10.6 MIMS, and standing still counts too. Koster and others compared the hip with a posture sensor and found 22 counts to be the best line in older adults. With it, the 1.07 of the table above becomes 1.05, and the 0.92 becomes 0.95 [0.92, 0.98].
- **Predicting is not causing.** Sick people move less. Nothing here says what happens to a person who starts to move more, or to sit less.

## How it works

| File | What it does |
| --- | --- |
| `study/download.py` | Gets the public files from the CDC. The minutes of the wrist take 17 GB, so they are read on the way and only 0.3 GB is kept |
| `study/xpt.py` | Reads SAS transport files, whole or a few columns at a time |
| `study/people.py` | One row per person: age, sex, health, and the month of death |
| `study/days.py` | One row per person and day, from 147 million minutes of the hip sensor and 166 million of the wrist one |
| `study/methods.py` | What was expected of a day, the weights, the models and the score |
| `study/measure.py` | What is left in a few days, what sitting says, and the same thing changing one detail at a time |
| `study/figure.py` | The figure |
| `tests/test_methods.py` | Tries the methods on made-up people, where the answer is known |

[A check](../../actions/workflows/check.yml) builds everything again from the files of the CDC and compares it with [`results/`](results).

**The people.** Four to seven valid days, 6.2 on average with the hip sensor and 6.6 with the wrist one. Hip: 2,980 people aged 50 to 84, 699 deaths in ten years and 1,173 up to the end of 2019. Wrist: 3,611 aged 50 to 79, 252 deaths in the 57 months that everyone was followed and 433 up to the end of 2019.

**A valid day.** On the hip, 10 hours of use, because it was taken off to sleep. On the wrist, which was worn day and night, a whole day with less than 72 minutes without it and less than 17 hours asleep. That limit is from Belcher and others: a sensor left on a table can look like someone asleep.

**The measures.** Every day is its distance from what was expected for the person's age and sex, the day of the week and the hours awake with the sensor on. On the hip those are the hours of use. On the wrist the CDC marks each minute as awake, asleep or not worn. Total activity is the logarithm of the day's counts, or of its MIMS units on the wrist. Sitting is the waking minutes under 100 counts, or under 10.558 MIMS. Moderate to vigorous activity is the square root of the minutes with 2,020 counts or more, or 19.614 MIMS or more. The chance of sitting down is how often an active minute is followed by a still one.

**The score.** A logistic model learns from the whole recordings of nine tenths of the people and predicts the others, who come from other sampling areas. Zero is knowing only the age and the sex, and 100% is having the whole recording. Every run of days that a person has is tried, and each person counts once.

**The risk.** What sitting and activity say comes from Cox's model with every death up to the end of 2019. "Along its whole range" is a curve that can bend at four points.

**The intervals.** Whole sampling areas are drawn again 1,000 times (300 in the doubts, the fifths and the chosen days), and the models and the weights are learned again from each draw. What was expected of each day is learned once.

## Run it

```bash
pip install -r requirements.txt
python study/download.py     # reads 18.5 GB and keeps 1.3
python study/people.py
python study/days.py
python study/measure.py      # six minutes with 16 cores
python study/figure.py
```

## Data

- National Center for Health Statistics. [National Health and Nutrition Examination Survey](https://wwwn.cdc.gov/nchs/nhanes/), 2003 to 2006 and 2011 to 2014. The sensors were an ActiGraph AM-7164 on the hip and an ActiGraph GT3X+ on the wrist.
- National Center for Health Statistics. [Linked mortality files](https://www.cdc.gov/nchs/data-linkage/mortality-public.htm), public-use version, with deaths up to December 31, 2019. To protect the people, the CDC replaced the date or the cause of death in some records with made-up values. Who died was not changed.

## Earlier work

- Kocherginsky, M. and others (2017). [Measuring physical activity with hip accelerometry among U.S. older adults: how many days are enough?](https://doi.org/10.1371/journal.pone.0170082) *PLOS ONE* 12. Two or three days against seven, with this same hip sample.
- Koster, A. and others (2012). [Association of sedentary time with mortality independent of moderate to vigorous physical activity](https://doi.org/10.1371/journal.pone.0037696). *PLOS ONE* 7. The first look at sitting and death with this hip sample, after 145 deaths.
- Matthews, C. E. and others (2016). [Accelerometer-measured dose-response for physical activity, sedentary time, and mortality in US adults](https://doi.org/10.3945/ajcn.116.135129). *American Journal of Clinical Nutrition* 104. The same sample after 700 deaths. Sitting went with more deaths, but not among the most active.
- Ekelund, U. and others (2020). [Joint associations of accelerometer-measured physical activity and sedentary time with all-cause mortality](https://doi.org/10.1136/bjsports-2020-103270). *British Journal of Sports Medicine* 54. In 44,370 people, 30 to 40 minutes a day of moderate to vigorous activity weakened the link between sitting and death.
- Tabacu, L. and others (2020). [Quantifying the varying predictive value of physical activity measures obtained from wearable accelerometers on all-cause mortality over short to medium time horizons in NHANES 2003-2006](https://doi.org/10.3390/s21010004). *Sensors* 21. Total activity as the best predictor of the wearable measures, with these same sensors.
- Leroux, A. and others (2024). [NHANES 2011–2014: objective physical activity is the strongest predictor of all-cause mortality](https://doi.org/10.1249/MSS.0000000000003497). *Medicine & Science in Sports & Exercise* 56. The wrist sample.
- Keadle, S. K. and others (2017). [Reproducibility of accelerometer-assessed physical activity and sedentary time](https://doi.org/10.1016/j.amepre.2016.11.010). *American Journal of Preventive Medicine* 52. The same people one and two years later. They explain that a noisy week makes the risk look smaller than it is.
- Troiano, R. P. and others (2008). [Physical activity in the United States measured by accelerometer](https://doi.org/10.1249/mss.0b013e31815a51b3). *Medicine & Science in Sports & Exercise* 40. The rule for the hours without the hip sensor and its line of moderate activity.
- Belcher, B. R. and others (2021). [U.S. population-referenced percentiles for wrist-worn accelerometer-derived activity](https://doi.org/10.1249/MSS.0000000000002726). *Medicine & Science in Sports & Exercise* 53. The rule for a valid day on the wrist.
- Koster, A. and others (2016). [Comparison of sedentary estimates between activPAL and hip- and wrist-worn ActiGraph](https://doi.org/10.1249/MSS.0000000000000924). *Medicine & Science in Sports & Exercise* 48. Where sitting starts, against a posture sensor.
- Karas, M. and others (2022). [Comparison of accelerometry-based measures of physical activity](https://doi.org/10.2196/38077). *JMIR mHealth and uHealth* 10. The lines of the wrist, in MIMS units.
