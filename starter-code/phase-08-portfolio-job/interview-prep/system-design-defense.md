# Interview prep — defend your harness

The system-design round for an eval role is usually: *"walk me through a harness you built,
then defend the numbers."* Prepare crisp answers to these. Fill in your specifics.

## Walk-through (2 min)
[TODO: the 6 layers, top to bottom, one sentence each. Practice until it's smooth.]

## The tough questions (have an answer for each)
1. **"Did the model change between runs?"** → [TODO: pinned model version + date; temp=0.]
2. **"Did the test set leak into training / fixtures?"** → [TODO: held-out, pinned fixtures.]
3. **"Is your judge biased?"** → [TODO: different model family than the agent; position-swap;
   calibrated to human grades at Spearman ≥ 0.7.]
4. **"Is the difference real or noise?"** → [TODO: paired design, McNemar p, Wilson CIs,
   N and replicates.]
5. **"Why a control arm, not just before/after?"** → [TODO: isolates *this* prompt from
   *any* prompt; matched token length.]
6. **"What did you NOT measure?"** → [TODO: name the limitation before they do.]

## Trap to avoid
Never present a single headline number without its uncertainty. "58% cheaper" alone is a
demo; "58% cheaper (paired, n=15, McNemar p=1.0 on correctness → no regression)" is
engineering. Always pair the effect with the test that backs it.

## Behavioral
- [TODO: a story where your eval caught a regression others missed.]
- [TODO: a time you were wrong and the data corrected you.]
